# SELF CHECK — Cloudflare Workers deployment

This archive is configured for **Cloudflare Workers with Python Workers + D1**, not for the Cloudflare Pages static-upload screen. A Pages-only static upload will not run Django, authentication, interview views, or AI evaluation.

## Important limitations

- D1 via `django-cf` is an integration with documented limitations: transactions are not supported, and some Django ORM date/time expressions and admin features are limited. Review the official Cloudflare Django guide before production use.
- Profile image uploads need persistent object storage (for example, R2). The included setup does not configure R2, so do not rely on local Worker disk for uploaded media.
- The Django app was packaged from the supplied source, but a live Cloudflare deployment has not been run from this archive. You must create a D1 database and supply your own secrets.
- `django-cf` currently notes that production use requires a Workers Paid plan.

## 1. Install tools (Windows PowerShell)

Install Node.js and `uv` first. Then open PowerShell in the folder containing `wrangler.jsonc` and run:

```powershell
uv --version
node --version
uv sync
```

## 2. Create the Cloudflare D1 database

```powershell
uv run pywrangler d1 create self-check-db
```

Cloudflare prints a `database_id`. Open `wrangler.jsonc` and replace `REPLACE_WITH_YOUR_D1_DATABASE_ID` with that exact ID. Keep the binding name `DB` unchanged.

## 3. Configure secrets

Create a long random Django secret and a separate long random deployment token. Do not put either value in `wrangler.jsonc` or commit it to Git. Run:

```powershell
uv run pywrangler secret put DJANGO_SECRET_KEY
uv run pywrangler secret put AI_API_KEY
uv run pywrangler secret put CF_DEPLOY_TOKEN
```

Paste each value when prompted. `AI_API_KEY` is your AI provider key. The deployment token is used only for the initial database setup.

## 4. Collect static files

The static assets must exist before the Worker is started/deployed:

```powershell
python manage.py collectstatic --noinput
```

This creates `public/static/`, which is the directory configured as the Worker assets directory.

## 5. Test locally

```powershell
uv run pywrangler dev
```

## 6. Deploy

```powershell
uv run pywrangler deploy
```

## 7. Initialize the database and admin account

After deployment, use the `workers.dev` URL printed by Cloudflare. In PowerShell, replace the URL and token with your values:

```powershell
$base = "https://YOUR-WORKER.YOUR-SUBDOMAIN.workers.dev"
$token = "YOUR_CF_DEPLOY_TOKEN"
Invoke-WebRequest -Method Post -Uri "$base/__cloudflare__/migrate/" -Headers @{"X-Deploy-Token"=$token}
```

Then create the first admin (choose a strong password):

```powershell
$body = @{username="admin"; email="YOUR_EMAIL"; password="USE_A_LONG_UNIQUE_PASSWORD"} | ConvertTo-Json
Invoke-WebRequest -Method Post -Uri "$base/__cloudflare__/create-admin/" -Headers @{"X-Deploy-Token"=$token} -ContentType "application/json" -Body $body
```

After both operations succeed, remove the deployment token from Worker secrets in Cloudflare (or rotate it) and remove the two temporary operational routes from `selfcheck/urls.py` before normal public use. Keep the Django secret and AI key as Worker secrets.

## 8. Local development remains available

Without `CLOUDFLARE_WORKER=1`, the project continues to use the local SQLite database configured in `settings.py`. Use the original `requirements.txt` and `python manage.py runserver` for local development.
