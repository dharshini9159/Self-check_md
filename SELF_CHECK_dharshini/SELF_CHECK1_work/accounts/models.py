from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CANDIDATE = "candidate", "Candidate"
        INTERVIEWER = "interviewer", "Interviewer"
        AI_ASSISTANT = "ai_assistant", "AI Assistant"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CANDIDATE)
    phone = models.CharField(max_length=20, blank=True)
    profile_image = models.ImageField(upload_to="profiles/", blank=True, null=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_candidate(self):
        return self.role == self.Role.CANDIDATE

    @property
    def is_interviewer(self):
        return self.role == self.Role.INTERVIEWER

    @property
    def is_ai_assistant(self):
        return self.role == self.Role.AI_ASSISTANT


class CandidateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="candidate_profile")
    preferred_roles = models.ManyToManyField("interviews.JobRole", blank=True, related_name="interested_candidates")
    experience_level = models.CharField(
        max_length=20,
        choices=[
            ("fresher", "Fresher / Entry Level"),
            ("junior", "Junior (1-3 years)"),
            ("mid", "Mid-Level (3-5 years)"),
            ("senior", "Senior (5+ years)"),
        ],
        default="fresher",
    )
    total_interviews = models.PositiveIntegerField(default=0)
    average_score = models.FloatField(default=0.0)
    skills = models.TextField(blank=True, help_text="Comma-separated skills")

    def __str__(self):
        return f"Profile: {self.user.username}"


class InterviewerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="interviewer_profile")
    specialization = models.CharField(max_length=200, blank=True)
    years_experience = models.PositiveIntegerField(default=0)
    company = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Interviewer: {self.user.username}"
