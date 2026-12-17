import hmac
import json

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt


def _authorized(request):
    expected = getattr(settings, "CF_DEPLOY_TOKEN", "")
    supplied = request.headers.get("X-Deploy-Token", "")
    return bool(expected) and hmac.compare_digest(str(expected), str(supplied))


@csrf_exempt
def migrate_database(request):
    if request.method != "POST":
        return HttpResponse("POST required", status=405)
    if not _authorized(request):
        return HttpResponse("Forbidden", status=403)
    try:
        call_command("migrate", interactive=False, verbosity=1)
        return HttpResponse("Django migrations completed.")
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=500)


@csrf_exempt
def create_initial_admin(request):
    if request.method != "POST":
        return HttpResponse("POST required", status=405)
    if not _authorized(request):
        return HttpResponse("Forbidden", status=403)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        username = str(payload.get("username", "")).strip()
        email = str(payload.get("email", "")).strip()
        password = str(payload.get("password", ""))
        if not username or not email or len(password) < 12:
            return JsonResponse({"error": "Provide username, email and a password of at least 12 characters."}, status=400)
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            return JsonResponse({"error": "That username already exists."}, status=409)
        User.objects.create_superuser(username=username, email=email, password=password)
        return HttpResponse("Initial admin created. Remove the deployment token after setup.")
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=500)
