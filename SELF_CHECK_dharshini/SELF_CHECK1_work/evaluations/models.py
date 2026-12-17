from django.db import models
from django.conf import settings


class Evaluation(models.Model):
    """
    AI (and optional human) evaluation for a single answer.
    Scores are 0-5 per criterion; final score calculated with fixed weights.
    """
    WEIGHTS = {
        "technical_accuracy": 0.30,
        "relevance": 0.20,
        "problem_solving": 0.15,
        "clarity": 0.10,
        "practical_application": 0.10,
        "depth": 0.10,
        "completeness": 0.05,
    }

    answer = models.OneToOneField(
        "interviews.Answer", on_delete=models.CASCADE, related_name="evaluation"
    )

    technical_accuracy = models.FloatField(null=True, blank=True)
    relevance = models.FloatField(null=True, blank=True)
    problem_solving = models.FloatField(null=True, blank=True)
    clarity = models.FloatField(null=True, blank=True)
    practical_application = models.FloatField(null=True, blank=True)
    depth = models.FloatField(null=True, blank=True)
    completeness = models.FloatField(null=True, blank=True)

    ai_total_score = models.FloatField(null=True, blank=True)

    what_was_correct = models.TextField(blank=True)
    missing_concepts = models.TextField(blank=True)
    incorrect_information = models.TextField(blank=True)
    improvement_suggestions = models.TextField(blank=True)
    stronger_answer_example = models.TextField(blank=True)
    raw_ai_response = models.JSONField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("completed", "Completed"),
            ("unavailable", "AI Unavailable"),
            ("error", "Error"),
        ],
        default="pending",
    )
    error_message = models.TextField(blank=True)

    human_override = models.BooleanField(default=False)
    human_total_score = models.FloatField(null=True, blank=True)
    human_feedback = models.TextField(blank=True)
    human_override_reason = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_evaluations",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_ai_total(self):
        total = 0.0
        for field, weight in self.WEIGHTS.items():
            value = getattr(self, field)
            if value is not None:
                total += (value / 5.0) * weight * 100
        self.ai_total_score = round(total, 1)
        return self.ai_total_score

    @property
    def display_score(self):
        if self.human_override and self.human_total_score is not None:
            return self.human_total_score
        return self.ai_total_score

    def __str__(self):
        score = self.display_score
        return f"Eval for Answer {self.answer_id} – {score if score is not None else 'N/A'}"
