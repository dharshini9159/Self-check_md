# SELF CHECK – AI-Powered Mock Interview Platform

Professional full-stack mock interview website built with **Django**, **HTML/CSS/JS**, and **PostgreSQL** (SQLite for local demo).

**Theme:** Emerald Green + White + Dark Slate

## Features

### Core (preserved)
- Role-based users: **Candidate**, **Interviewer**, Admin
- 18+ IT job roles with role-based questions
- Text + **voice** answers (Web Speech API – browser support required)
- Optional webcam preview (local only – no recording or emotion analysis)
- **Genuine AI evaluation** (OpenAI-compatible API) with fixed weighted rubric:
  - Technical Accuracy 30%, Relevance 20%, Problem-Solving 15%, Clarity 10%, Practical 10%, Depth 10%, Completeness 5%
- Detailed performance reports stored in the database
- Interviewer can review via Django Admin (human override fields on Evaluation model)
- Responsive UI matching the provided design

### New modules (integrated, separate from AI interview)
1. **MCQ Interview**
   - Job role, difficulty, category (Technical, Programming, Problem Solving, Aptitude, Data Analysis, SQL, HR, Scenarios), number of questions
   - Timed questions with A/B/C/D options
   - Automatic scoring, correct/incorrect/unanswered tracking
   - Question-wise explanations and performance summary
   - Separate MCQ history and reports (does not overwrite AI interview data)
   - Admin can add/edit/activate/deactivate MCQ questions

2. **AI Video Interview** (extension of existing AI interview flow)
   - Role / experience / difficulty / interview type selection
   - Browser TTS for questions (“AI interviewer voice”)
   - Speech-to-text + typed answer alternative
   - Optional webcam preview
   - Question timer, navigation, AI evaluation, detailed criterion-wise report
   - Separate history from MCQ

## Quick Start (Windows PowerShell)

### 1. Prerequisites
- Python 3.10+
- (Optional) PostgreSQL if you set `USE_SQLITE=False`

### 2. Setup

```powershell
cd path\to\SELF_CHECK1_work   # folder containing manage.py
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env – set SECRET_KEY; add AI_API_KEY for real evaluations
```

### 3. Database & seed

```powershell
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
```

### 4. Run

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/

- Register as **Candidate** → Dashboard shows both **Start MCQ Interview** and **Start AI Video Interview**
- Log in as superuser → `/admin/` to manage questions, MCQs, sessions

## AI API Configuration

In `.env`:

```
AI_PROVIDER=openai
AI_API_KEY=sk-...
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
```

Works with any OpenAI-compatible endpoint (xAI/Grok, Groq, etc.).  
If the key is missing or the API fails, the system shows **“AI Unavailable”** – it never invents scores.

## Adding Job Roles and MCQ Questions

1. `python manage.py createsuperuser` (if not done)
2. Open http://127.0.0.1:8000/admin/
3. **Job roles** – add or edit roles (slug auto-populates)
4. **MCQ questions** – for each question fill:
   - Job role, Difficulty, Category (question type)
   - Question text
   - Options A–D
   - Correct option
   - Detailed explanation
   - Time limit (seconds)
   - Active status
5. **Questions** (for AI interviews) – same admin section for open-ended questions

Or re-run `python manage.py seed_data` to load sample AI questions + sample MCQs.

## Safe Migrations

```powershell
python manage.py migrate
```

Existing SQLite/Postgres data is preserved. New MCQ tables and extended category choices are additive.

## Project Structure

```
manage.py
requirements.txt
.env.example
README.md
selfcheck/          # project settings, urls, asgi
accounts/           # custom User, auth, dashboards
interviews/         # roles, questions, AI sessions, MCQ sessions, room, results
evaluations/        # Evaluation model + AI service
templates/          # HTML (emerald design)
static/css/main.css
```

## Security notes

- Passwords hashed by Django
- CSRF protection on forms
- API keys only in environment variables
- AI scores are practice feedback only
- Webcam is client-side preview only – never uploaded

## License

Educational / portfolio use. Customize freely.
