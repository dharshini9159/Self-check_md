from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db.models import Avg
from django.http import JsonResponse
from django.db import transaction
from django.views.decorators.http import require_POST

from .models import JobRole, Question, InterviewSession, SessionQuestion, Answer, MCQQuestion, MCQSession, MCQResponse
from evaluations.models import Evaluation
from evaluations.services import evaluate_answer, generate_session_report


def home(request):
    roles = JobRole.objects.filter(is_active=True)[:8]
    return render(request, "home.html", {"featured_roles": roles})


@login_required
def role_selection(request):
    if not request.user.is_candidate:
        messages.warning(request, "Only candidates can start mock interviews.")
        return redirect("accounts:dashboard")
    roles = JobRole.objects.filter(is_active=True)
    return render(request, "interviews/role_selection.html", {"roles": roles})


@login_required
def start_interview(request):
    if request.method != "POST":
        return redirect("interviews:role_selection")
    if not request.user.is_candidate:
        messages.error(request, "Only candidates can start interviews.")
        return redirect("accounts:dashboard")

    role_id = request.POST.get("job_role")
    difficulty = request.POST.get("difficulty", "intermediate")
    experience = request.POST.get("experience_level", "fresher")
    interview_type = request.POST.get("interview_type", "mixed")
    num_questions = int(request.POST.get("num_questions", 6))

    role = get_object_or_404(JobRole, pk=role_id, is_active=True)

    qs = Question.objects.filter(job_role=role, is_active=True, difficulty=difficulty)
    if interview_type == "technical":
        qs = qs.exclude(question_type="hr")
    elif interview_type == "hr":
        qs = qs.filter(question_type="hr")
    elif interview_type == "coding":
        qs = qs.filter(question_type="programming")

    selected = list(qs.order_by("?")[:num_questions])
    if not selected:
        selected = list(Question.objects.filter(job_role=role, is_active=True).order_by("?")[:num_questions])
    if not selected:
        messages.error(request, "No questions available for this role yet. Please try another role.")
        return redirect("interviews:role_selection")

    session = InterviewSession.objects.create(
        candidate=request.user,
        job_role=role,
        experience_level=experience,
        difficulty=difficulty,
        interview_type=interview_type,
        status=InterviewSession.Status.IN_PROGRESS,
        started_at=timezone.now(),
        total_questions=len(selected),
        current_question_index=0,
    )
    for i, q in enumerate(selected):
        SessionQuestion.objects.create(
            session=session, question=q, order=i,
            asked_at=timezone.now() if i == 0 else None,
        )

    return redirect("interviews:interview_room", session_id=session.pk)


@login_required
def interview_room(request, session_id):
    session = get_object_or_404(
        InterviewSession.objects.select_related("job_role", "candidate"),
        pk=session_id, candidate=request.user,
    )
    if session.status == InterviewSession.Status.COMPLETED:
        return redirect("interviews:results", session_id=session.pk)

    sqs = list(session.session_questions.select_related("question").order_by("order"))
    current_idx = session.current_question_index
    if current_idx >= len(sqs):
        return redirect("interviews:finish_interview", session_id=session.pk)

    current_sq = sqs[current_idx]
    return render(request, "interviews/interview_room.html", {
        "session": session,
        "current_sq": current_sq,
        "question": current_sq.question,
        "question_number": current_idx + 1,
        "total": session.total_questions,
        "progress": session.progress_percent,
    })


@login_required
@require_POST
def submit_answer(request, session_id):
    session = get_object_or_404(InterviewSession, pk=session_id, candidate=request.user)
    if session.status != InterviewSession.Status.IN_PROGRESS:
        return JsonResponse({"error": "Session is not active"}, status=400)

    answer_text = (request.POST.get("answer_text") or "").strip()
    answer_mode = request.POST.get("answer_mode", "text")
    time_taken = request.POST.get("time_taken")

    sqs = list(session.session_questions.order_by("order"))
    idx = session.current_question_index
    if idx >= len(sqs):
        return JsonResponse({"error": "No more questions"}, status=400)

    current_sq = sqs[idx]
    answer = Answer.objects.create(
        session=session,
        session_question=current_sq,
        answer_text=answer_text or "(No answer provided)",
        answer_mode=answer_mode if answer_mode in ("text", "voice") else "text",
        time_taken_seconds=int(time_taken) if time_taken and str(time_taken).isdigit() else None,
    )

    q = current_sq.question
    result = evaluate_answer(
        question_text=q.text,
        expected_points=q.expected_answer_points,
        candidate_answer=answer.answer_text,
        job_role=session.job_role.name,
        experience_level=session.experience_level,
        difficulty=session.difficulty,
        question_type=q.question_type,
    )

    evaluation = Evaluation(answer=answer, status=result.get("status", "error"))
    if result.get("status") == "completed":
        for field in Evaluation.WEIGHTS.keys():
            setattr(evaluation, field, result.get(field))
        evaluation.what_was_correct = result.get("what_was_correct", "")
        evaluation.missing_concepts = result.get("missing_concepts", "")
        evaluation.incorrect_information = result.get("incorrect_information", "")
        evaluation.improvement_suggestions = result.get("improvement_suggestions", "")
        evaluation.stronger_answer_example = result.get("stronger_answer_example", "")
        evaluation.raw_ai_response = result.get("raw_ai_response")
        evaluation.calculate_ai_total()
    else:
        evaluation.error_message = result.get("error_message", "Unknown error")
    evaluation.save()

    session.current_question_index = idx + 1
    session.save(update_fields=["current_question_index", "updated_at"])

    if session.current_question_index >= session.total_questions:
        next_url = f"/interviews/session/{session.pk}/finish/"
    else:
        next_url = f"/interviews/session/{session.pk}/room/"

    return JsonResponse({
        "success": True,
        "evaluation_status": evaluation.status,
        "score": evaluation.ai_total_score,
        "next_url": next_url,
    })


@login_required
def finish_interview(request, session_id):
    session = get_object_or_404(InterviewSession, pk=session_id, candidate=request.user)
    if session.status == InterviewSession.Status.COMPLETED:
        return redirect("interviews:results", session_id=session.pk)

    scores = []
    for ans in session.answers.select_related("evaluation"):
        ev = getattr(ans, "evaluation", None)
        if ev and ev.display_score is not None:
            scores.append(ev.display_score)
    overall = round(sum(scores) / len(scores), 1) if scores else None

    session.overall_score = overall
    session.overall_percentage = overall
    session.status = InterviewSession.Status.COMPLETED
    session.completed_at = timezone.now()

    report = generate_session_report(session)
    session.strengths = report.get("strengths", "")
    session.weaknesses = report.get("weaknesses", "")
    session.technical_assessment = report.get("technical_assessment", "")
    session.communication_assessment = report.get("communication_assessment", "")
    session.learning_recommendations = report.get("learning_recommendations", "")
    session.ai_report_generated = report.get("status") == "completed"
    session.save()

    profile = getattr(request.user, "candidate_profile", None)
    if profile:
        profile.total_interviews = request.user.interview_sessions.filter(
            status=InterviewSession.Status.COMPLETED
        ).count()
        avg = request.user.interview_sessions.filter(
            status=InterviewSession.Status.COMPLETED,
            overall_score__isnull=False,
        ).aggregate(Avg("overall_score"))["overall_score__avg"]
        profile.average_score = round(avg or 0, 1)
        profile.save()

    return redirect("interviews:results", session_id=session.pk)


@login_required
def results(request, session_id):
    session = get_object_or_404(
        InterviewSession.objects.select_related("job_role", "candidate"),
        pk=session_id, candidate=request.user,
    )
    answers = (
        session.answers.select_related("session_question__question", "evaluation")
        .order_by("session_question__order")
    )
    return render(request, "interviews/results.html", {
        "session": session,
        "answers": answers,
    })


@login_required
def history(request):
    sessions = request.user.interview_sessions.select_related("job_role").all()
    return render(request, "interviews/history.html", {"sessions": sessions})


@login_required
def mcq_setup(request):
    if not request.user.is_candidate:
        messages.warning(request, "Only candidates can start MCQ interviews.")
        return redirect("accounts:dashboard")
    roles = JobRole.objects.filter(is_active=True)
    return render(request, "interviews/mcq_setup.html", {"roles": roles})


@login_required
@require_POST
def start_mcq(request):
    if not request.user.is_candidate:
        return redirect("accounts:dashboard")
    role = get_object_or_404(JobRole, pk=request.POST.get("job_role"), is_active=True)
    difficulty = request.POST.get("difficulty", "intermediate")
    question_type = (request.POST.get("question_type") or "").strip()
    try:
        num_questions = max(1, min(30, int(request.POST.get("num_questions", 10))))
    except (TypeError, ValueError):
        num_questions = 10
    available = MCQQuestion.objects.filter(job_role=role, difficulty=difficulty, is_active=True)
    if question_type:
        available = available.filter(question_type=question_type)
    selected = list(available.order_by("?")[:num_questions])
    if not selected:
        # Fallback: same role, any difficulty/category
        selected = list(MCQQuestion.objects.filter(job_role=role, is_active=True).order_by("?")[:num_questions])
    if not selected:
        messages.error(request, "MCQ questions are not available for this role yet. Please contact the administrator or run seed_data.")
        return redirect("interviews:mcq_setup")
    session = MCQSession.objects.create(
        candidate=request.user, job_role=role, difficulty=difficulty, total_questions=len(selected)
    )
    MCQResponse.objects.bulk_create(
        [MCQResponse(session=session, question=q, order=i) for i, q in enumerate(selected)]
    )
    return redirect("interviews:mcq_room", session_id=session.pk)


@login_required
def mcq_room(request, session_id):
    session = get_object_or_404(MCQSession, pk=session_id, candidate=request.user)
    if session.status == MCQSession.Status.COMPLETED:
        return redirect("interviews:mcq_report", session_id=session.pk)
    responses = list(session.responses.select_related("question").all())
    idx = session.current_question_index
    if idx >= len(responses):
        return redirect("interviews:finish_mcq", session_id=session.pk)
    response = responses[idx]
    return render(request, "interviews/mcq_room.html", {
        "session": session, "response": response, "question": response.question,
        "question_number": idx + 1, "total": session.total_questions,
        "time_limit": response.question.time_limit_seconds,
    })


@login_required
@require_POST
def submit_mcq_answer(request, session_id):
    session = get_object_or_404(MCQSession, pk=session_id, candidate=request.user)
    if session.status != MCQSession.Status.IN_PROGRESS:
        return JsonResponse({"error": "This MCQ interview is not active."}, status=400)
    idx = session.current_question_index
    response = session.responses.select_related("question").filter(order=idx).first()
    if response is None:
        return JsonResponse({"error": "No question is available."}, status=400)
    if response.answered_at:
        return JsonResponse({"error": "This question has already been submitted."}, status=400)
    selected = request.POST.get("selected_option", "").upper()
    if selected not in {"A", "B", "C", "D"}:
        selected = ""
    try:
        elapsed = max(0, int(request.POST.get("time_taken", 0)))
    except (TypeError, ValueError):
        elapsed = 0
    response.selected_option = selected
    response.is_correct = bool(selected and selected == response.question.correct_option)
    response.time_taken_seconds = elapsed
    response.answered_at = timezone.now()
    response.save()
    if response.is_correct:
        session.score += 1
    session.current_question_index += 1
    session.save(update_fields=["score", "current_question_index"])
    if session.current_question_index >= session.total_questions:
        next_url = f"/interviews/mcq/{session.pk}/finish/"
    else:
        next_url = f"/interviews/mcq/{session.pk}/room/"
    return JsonResponse({"success": True, "is_correct": response.is_correct, "next_url": next_url})


@login_required
def finish_mcq(request, session_id):
    session = get_object_or_404(MCQSession, pk=session_id, candidate=request.user)
    if session.status != MCQSession.Status.COMPLETED:
        session.status = MCQSession.Status.COMPLETED
        session.completed_at = timezone.now()
        session.save(update_fields=["status", "completed_at"])
    return redirect("interviews:mcq_report", session_id=session.pk)


@login_required
def mcq_report(request, session_id):
    session = get_object_or_404(MCQSession.objects.select_related("job_role"), pk=session_id, candidate=request.user)
    responses = list(session.responses.select_related("question").all())
    total = session.total_questions or 0
    correct = session.score
    unanswered = sum(1 for r in responses if not r.selected_option)
    incorrect = total - correct - unanswered
    percentage = round((correct / total) * 100, 1) if total else 0
    return render(request, "interviews/mcq_report.html", {
        "session": session,
        "responses": responses,
        "percentage": percentage,
        "correct_count": correct,
        "incorrect_count": incorrect,
        "unanswered_count": unanswered,
    })
