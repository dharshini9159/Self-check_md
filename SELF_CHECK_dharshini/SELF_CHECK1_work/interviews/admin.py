from django.contrib import admin
from .models import JobRole, Question, InterviewSession, SessionQuestion, Answer, MCQQuestion, MCQSession, MCQResponse


@admin.register(JobRole)
class JobRoleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "order")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("is_active", "order")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text_short", "job_role", "question_type", "difficulty", "is_active")
    list_filter = ("job_role", "question_type", "difficulty", "is_active")
    search_fields = ("text",)

    def text_short(self, obj):
        return obj.text[:80]
    text_short.short_description = "Question"


class SessionQuestionInline(admin.TabularInline):
    model = SessionQuestion
    extra = 0


@admin.register(InterviewSession)
class InterviewSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "candidate", "job_role", "status", "overall_score", "created_at")
    list_filter = ("status", "job_role", "difficulty")
    inlines = [SessionQuestionInline]


admin.site.register(Answer)


@admin.register(MCQQuestion)
class MCQQuestionAdmin(admin.ModelAdmin):
    list_display = ("text_short", "job_role", "difficulty", "correct_option", "is_active")
    list_filter = ("job_role", "difficulty", "question_type", "is_active")
    search_fields = ("text", "option_a", "option_b", "option_c", "option_d")

    def text_short(self, obj):
        return obj.text[:80]
    text_short.short_description = "MCQ question"


class MCQResponseInline(admin.TabularInline):
    model = MCQResponse
    extra = 0
    readonly_fields = ("selected_option", "is_correct", "time_taken_seconds", "answered_at")


@admin.register(MCQSession)
class MCQSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "candidate", "job_role", "status", "score", "total_questions", "started_at")
    list_filter = ("status", "job_role", "difficulty")
    inlines = [MCQResponseInline]
