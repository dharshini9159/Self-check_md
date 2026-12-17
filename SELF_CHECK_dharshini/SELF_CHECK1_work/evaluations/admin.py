from django.contrib import admin
from .models import Evaluation


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ("id", "answer", "status", "ai_total_score", "human_override", "created_at")
    list_filter = ("status", "human_override")
    readonly_fields = ("raw_ai_response",)
