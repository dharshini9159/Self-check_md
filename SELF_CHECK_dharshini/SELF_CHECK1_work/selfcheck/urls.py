from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from interviews import views as interview_views
from selfcheck.cloudflare_ops import migrate_database, create_initial_admin

urlpatterns = [
    path("__cloudflare__/migrate/", migrate_database),
    path("__cloudflare__/create-admin/", create_initial_admin),
    path("admin/", admin.site.urls),
    path("", interview_views.home, name="home"),
    path("accounts/", include("accounts.urls")),
    path("interviews/", include("interviews.urls")),
    path("evaluations/", include("evaluations.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    if settings.STATICFILES_DIRS:
        urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
