from django.db import models
from django.conf import settings


class JobRole(models.Model):
    """IT job roles available for mock interviews."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="CSS class or emoji icon")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Question(models.Model):
    class QuestionType(models.TextChoices):
        TECHNICAL = "technical", "Technical Knowledge"
        PROGRAMMING = "programming", "Programming / Coding"
        PROBLEM_SOLVING = "problem_solving", "Problem Solving"
        APTITUDE = "aptitude", "Aptitude"
        DATA_ANALYSIS = "data_analysis", "Data Analysis"
        SQL = "sql", "SQL and Database"
        PROJECT = "project", "Projects / Experience"
        HR = "hr", "HR / Behavioral"
        SCENARIO = "scenario", "Real-world Scenario"

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    job_role = models.ForeignKey(JobRole, on_delete=models.CASCADE, related_name="questions")
    question_type = models.CharField(max_length=30, choices=QuestionType.choices)
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, default=Difficulty.INTERMEDIATE)
    text = models.TextField()
    expected_answer_points = models.TextField(
        blank=True,
        help_text="Key points / concepts the ideal answer should cover (used by AI evaluator)",
    )
    sample_strong_answer = models.TextField(blank=True)
    time_limit_seconds = models.PositiveIntegerField(default=180)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_questions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["job_role", "difficulty", "question_type"]

    def __str__(self):
        return f"[{self.job_role.name}] {self.text[:60]}..."


class InterviewSession(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        ABANDONED = "abandoned", "Abandoned"

    class InterviewType(models.TextChoices):
        TECHNICAL = "technical", "Technical"
        HR = "hr", "HR / Behavioral"
        MIXED = "mixed", "Mixed (Technical + HR)"
        CODING = "coding", "Coding Focused"

    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="interview_sessions",
    )
    job_role = models.ForeignKey(JobRole, on_delete=models.PROTECT, related_name="sessions")
    experience_level = models.CharField(max_length=20, default="fresher")
    difficulty = models.CharField(
        max_length=20,
        choices=Question.Difficulty.choices,
        default=Question.Difficulty.INTERMEDIATE,
    )
    interview_type = models.CharField(
        max_length=20,
        choices=InterviewType.choices,
        default=InterviewType.MIXED,
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    total_questions = models.PositiveIntegerField(default=8)
    current_question_index = models.PositiveIntegerField(default=0)
    overall_score = models.FloatField(null=True, blank=True)
    overall_percentage = models.FloatField(null=True, blank=True)
    strengths = models.TextField(blank=True)
    weaknesses = models.TextField(blank=True)
    technical_assessment = models.TextField(blank=True)
    communication_assessment = models.TextField(blank=True)
    learning_recommendations = models.TextField(blank=True)
    ai_report_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Session #{self.pk} – {self.candidate.username} – {self.job_role.name}"

    @property
    def progress_percent(self):
        if self.total_questions == 0:
            return 0
        return min(100, int((self.current_question_index / self.total_questions) * 100))


class SessionQuestion(models.Model):
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name="session_questions")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    asked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["order"]
        unique_together = [("session", "question")]

    def __str__(self):
        return f"Q{self.order + 1} of Session {self.session_id}"


class Answer(models.Model):
    class AnswerMode(models.TextChoices):
        TEXT = "text", "Text"
        VOICE = "voice", "Voice (transcribed)"

    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name="answers")
    session_question = models.OneToOneField(
        SessionQuestion, on_delete=models.CASCADE, related_name="answer"
    )
    answer_text = models.TextField()
    answer_mode = models.CharField(max_length=10, choices=AnswerMode.choices, default=AnswerMode.TEXT)
    time_taken_seconds = models.PositiveIntegerField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Answer to Q{self.session_question.order + 1} – Session {self.session_id}"


class MCQQuestion(models.Model):
    """Multiple-choice question maintained by staff in Django admin."""
    OPTION_CHOICES = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]

    job_role = models.ForeignKey(JobRole, on_delete=models.CASCADE, related_name="mcq_questions")
    difficulty = models.CharField(max_length=20, choices=Question.Difficulty.choices, default=Question.Difficulty.INTERMEDIATE)
    question_type = models.CharField(max_length=30, choices=Question.QuestionType.choices, default=Question.QuestionType.TECHNICAL)
    text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES)
    explanation = models.TextField(blank=True)
    time_limit_seconds = models.PositiveIntegerField(default=60)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["job_role", "difficulty", "id"]

    def __str__(self):
        return f"[{self.job_role.name}] {self.text[:60]}"

    @property
    def options(self):
        return {"A": self.option_a, "B": self.option_b, "C": self.option_c, "D": self.option_d}


class MCQSession(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mcq_sessions")
    job_role = models.ForeignKey(JobRole, on_delete=models.PROTECT, related_name="mcq_sessions")
    difficulty = models.CharField(max_length=20, choices=Question.Difficulty.choices, default=Question.Difficulty.INTERMEDIATE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)
    total_questions = models.PositiveIntegerField(default=0)
    current_question_index = models.PositiveIntegerField(default=0)
    score = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"MCQ #{self.pk} - {self.candidate}"


class MCQResponse(models.Model):
    session = models.ForeignKey(MCQSession, on_delete=models.CASCADE, related_name="responses")
    question = models.ForeignKey(MCQQuestion, on_delete=models.PROTECT)
    order = models.PositiveIntegerField(default=0)
    selected_option = models.CharField(max_length=1, choices=MCQQuestion.OPTION_CHOICES, blank=True)
    is_correct = models.BooleanField(default=False)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["order"]
        unique_together = [("session", "question")]

    def __str__(self):
        return f"MCQ response {self.session_id}/{self.order + 1}"
