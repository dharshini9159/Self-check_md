"""
AI Evaluation Service for SELF CHECK.

Uses an OpenAI-compatible API (OpenAI, xAI/Grok, Groq, etc.).
Credentials and model come from environment / Django settings.
Never invents scores when the service is unavailable.
"""
import json
import logging
from typing import Any, Dict, Optional

from django.conf import settings

logger = logging.getLogger(__name__)

EVALUATION_SYSTEM_PROMPT = """You are an expert technical interviewer and evaluator for IT job roles.
Evaluate the candidate's answer objectively and fairly using only the provided question, expected points, job role, experience level, and difficulty.

Scoring rubric (each criterion 0–5):
- technical_accuracy (30%): Correctness of facts, concepts, and terminology.
- relevance (20%): How directly the answer addresses the question asked.
- problem_solving (15%): Logical approach, reasoning, and structured thinking.
- clarity (10%): Clarity of explanation and communication.
- practical_application (10%): Real-world examples, applicability, or code quality.
- depth (10%): Depth of understanding beyond surface level.
- completeness (5%): Coverage of key aspects expected.

For programming questions also consider logic, correctness, efficiency, edge cases, and complexity.
For HR/behavioral questions consider STAR method (Situation, Task, Action, Result) where appropriate.

Do NOT evaluate based on accent, gender, appearance, speaking speed, or any protected characteristic.
Return ONLY valid JSON with this exact structure (no markdown, no extra text):
{
  "technical_accuracy": <0-5 float>,
  "relevance": <0-5 float>,
  "problem_solving": <0-5 float>,
  "clarity": <0-5 float>,
  "practical_application": <0-5 float>,
  "depth": <0-5 float>,
  "completeness": <0-5 float>,
  "what_was_correct": "<string>",
  "missing_concepts": "<string>",
  "incorrect_information": "<string>",
  "improvement_suggestions": "<string>",
  "stronger_answer_example": "<string>"
}
"""


def _get_client():
    """Return an OpenAI-compatible client or None if no key configured."""
    api_key = getattr(settings, "AI_API_KEY", "") or ""
    if not api_key.strip():
        return None
    try:
        from openai import OpenAI
        return OpenAI(
            api_key=api_key,
            base_url=getattr(settings, "AI_BASE_URL", "https://api.openai.com/v1"),
        )
    except Exception as e:
        logger.exception("Failed to create AI client: %s", e)
        return None


def evaluate_answer(
    *,
    question_text: str,
    expected_points: str,
    candidate_answer: str,
    job_role: str,
    experience_level: str,
    difficulty: str,
    question_type: str = "technical",
) -> Dict[str, Any]:
    """
    Call the AI model and return a structured evaluation dict.
    On any failure returns status="unavailable" or "error" – never fake scores.
    """
    client = _get_client()
    if client is None:
        return {
            "status": "unavailable",
            "error_message": "AI evaluation service is not configured (missing API key).",
        }

    user_prompt = f"""Job Role: {job_role}
Experience Level: {experience_level}
Difficulty: {difficulty}
Question Type: {question_type}

Question:
{question_text}

Expected key points / ideal answer guidance:
{expected_points or "Not provided – judge based on general best practices for the role and question."}

Candidate's Answer:
{candidate_answer or "(empty answer)"}
"""

    try:
        response = client.chat.completions.create(
            model=getattr(settings, "AI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": EVALUATION_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=1500,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        data = json.loads(content)

        # Validate & clamp scores
        result = {"status": "completed", "raw_ai_response": data}
        for key in [
            "technical_accuracy", "relevance", "problem_solving", "clarity",
            "practical_application", "depth", "completeness",
        ]:
            val = float(data.get(key, 0))
            result[key] = max(0.0, min(5.0, val))

        for text_key in [
            "what_was_correct", "missing_concepts", "incorrect_information",
            "improvement_suggestions", "stronger_answer_example",
        ]:
            result[text_key] = str(data.get(text_key, "") or "")

        return result

    except Exception as e:
        logger.exception("AI evaluation failed: %s", e)
        return {
            "status": "error",
            "error_message": f"AI evaluation failed: {str(e)[:300]}",
        }


def generate_session_report(session) -> Dict[str, Any]:
    """
    Generate overall strengths, weaknesses, assessments and learning recommendations
    for a completed InterviewSession using the AI (or a transparent unavailable status).
    """
    client = _get_client()
    if client is None:
        return {
            "status": "unavailable",
            "strengths": "",
            "weaknesses": "",
            "technical_assessment": "AI report unavailable – API key not configured.",
            "communication_assessment": "",
            "learning_recommendations": "",
        }

    answers_summary = []
    for ans in session.answers.select_related("session_question__question", "evaluation").all():
        q = ans.session_question.question
        ev = getattr(ans, "evaluation", None)
        score = ev.display_score if ev else "N/A"
        answers_summary.append(
            f"Q: {q.text[:120]}...\nType: {q.question_type}\nScore: {score}\nAnswer snippet: {ans.answer_text[:200]}"
        )

    prompt = f"""You are generating a final performance report for a mock interview.
Job Role: {session.job_role.name}
Experience Level: {session.experience_level}
Difficulty: {session.difficulty}
Overall Score so far: {session.overall_score or 'calculating'}

Answers summary:
{chr(10).join(answers_summary) or 'No answers recorded.'}

Return ONLY valid JSON:
{{
  "strengths": "<bullet points or short paragraph>",
  "weaknesses": "<bullet points or short paragraph>",
  "technical_assessment": "<short paragraph>",
  "communication_assessment": "<short paragraph>",
  "learning_recommendations": "<specific topics, resources or practice areas>"
}}
"""

    try:
        response = client.chat.completions.create(
            model=getattr(settings, "AI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You are an expert career coach and technical interviewer. Be constructive, specific and encouraging."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1200,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        return {
            "status": "completed",
            "strengths": data.get("strengths", ""),
            "weaknesses": data.get("weaknesses", ""),
            "technical_assessment": data.get("technical_assessment", ""),
            "communication_assessment": data.get("communication_assessment", ""),
            "learning_recommendations": data.get("learning_recommendations", ""),
        }
    except Exception as e:
        logger.exception("Session report generation failed: %s", e)
        return {
            "status": "error",
            "strengths": "",
            "weaknesses": "",
            "technical_assessment": f"Report generation failed: {str(e)[:200]}",
            "communication_assessment": "",
            "learning_recommendations": "",
        }
