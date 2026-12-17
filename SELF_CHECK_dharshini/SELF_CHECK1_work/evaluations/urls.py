from django.urls import path
from . import views

app_name = "evaluations"

urlpatterns = [
    # Placeholder for future interviewer review endpoints
    path("", views.index, name="index"),
]
