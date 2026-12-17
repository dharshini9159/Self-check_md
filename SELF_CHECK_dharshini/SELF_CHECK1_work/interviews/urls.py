from django.urls import path
from . import views

app_name = "interviews"

urlpatterns = [
    path("roles/", views.role_selection, name="role_selection"),
    path("mcq/", views.mcq_setup, name="mcq_setup"),
    path("mcq/start/", views.start_mcq, name="start_mcq"),
    path("mcq/<int:session_id>/room/", views.mcq_room, name="mcq_room"),
    path("mcq/<int:session_id>/submit/", views.submit_mcq_answer, name="submit_mcq_answer"),
    path("mcq/<int:session_id>/finish/", views.finish_mcq, name="finish_mcq"),
    path("mcq/<int:session_id>/report/", views.mcq_report, name="mcq_report"),
    path("start/", views.start_interview, name="start_interview"),
    path("session/<int:session_id>/room/", views.interview_room, name="interview_room"),
    path("session/<int:session_id>/submit/", views.submit_answer, name="submit_answer"),
    path("session/<int:session_id>/finish/", views.finish_interview, name="finish_interview"),
    path("session/<int:session_id>/results/", views.results, name="results"),
    path("history/", views.history, name="history"),
]
