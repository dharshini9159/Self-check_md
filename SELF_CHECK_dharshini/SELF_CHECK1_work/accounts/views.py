from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib import messages

from .forms import RegisterForm, LoginForm
from .models import User


class RegisterView(CreateView):
    model = User
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Welcome to SELF CHECK! Your account has been created.")
        return response

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("accounts:dashboard")
        return super().dispatch(request, *args, **kwargs)


class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember = form.cleaned_data.get("remember_me")
        if not remember:
            self.request.session.set_expiry(0)
        return super().form_valid(form)


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


@login_required
def dashboard(request):
    user = request.user
    if user.is_candidate:
        profile = getattr(user, "candidate_profile", None)
        recent_sessions = user.interview_sessions.select_related("job_role").all()[:5]
        from interviews.models import MCQSession
        recent_mcq_sessions = MCQSession.objects.filter(candidate=user).select_related("job_role")[:5]
        return render(request, "accounts/candidate_dashboard.html", {
            "profile": profile,
            "recent_sessions": recent_sessions,
            "recent_mcq_sessions": recent_mcq_sessions,
        })
    elif user.is_interviewer:
        profile = getattr(user, "interviewer_profile", None)
        return render(request, "accounts/interviewer_dashboard.html", {
            "profile": profile,
        })
    else:
        return render(request, "accounts/admin_dashboard.html")


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html")
