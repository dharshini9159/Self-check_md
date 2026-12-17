from django.core.management.base import BaseCommand
from interviews.models import JobRole, MCQQuestion


ROLES = [
    "Python Developer",
    "Java Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Software Engineer",
    "Data Analyst",
    "Data Scientist",
    "AI/ML Engineer",
    "Data Engineer",
    "Cloud Engineer",
    "DevOps Engineer",
    "Cybersecurity Analyst",
    "UI/UX Designer",
    "Database Administrator",
    "React Developer",
    "Android Developer",
    "Software Tester/QA Engineer",
]


MCQS = [
    ("What is the main purpose of understanding project requirements?",
     "Increase complexity", "Understand expected outcomes", "Avoid communication", "Skip testing",
     "B", "Requirements explain what a project must achieve."),
    ("Which practice improves software quality?",
     "Skip testing", "Ignore errors", "Code reviews and testing", "Avoid documentation",
     "C", "Reviews and testing help identify defects."),
    ("What is debugging?",
     "Finding and fixing errors", "Creating errors", "Deleting documentation", "Changing project names",
     "A", "Debugging identifies and fixes defects."),
    ("Why is version control important?",
     "Delete history", "Prevent teamwork", "Replace testing", "Track project changes",
     "D", "Version control tracks and manages changes."),
    ("What is the purpose of documentation?",
     "Increase errors", "Explain systems and processes", "Replace development", "Hide project details",
     "B", "Documentation helps understand and maintain systems."),
    ("What should you do when a technical issue occurs?",
     "Ignore it", "Make random changes", "Investigate the root cause", "Delete the project",
     "C", "Root-cause analysis helps solve the actual problem."),
    ("What is the purpose of software testing?",
     "Verify expected behavior", "Increase defects", "Avoid requirements", "Remove feedback",
     "A", "Testing verifies that software works as expected."),
    ("Which is a good security practice?",
     "Share passwords", "Use weak passwords", "Disable authentication", "Follow least privilege",
     "D", "Least privilege gives users only necessary access."),
    ("What does scalability mean?",
     "Cannot be changed", "Can handle increased workload", "Works only once", "Must be deleted",
     "B", "Scalability means handling growth in workload."),
    ("Why is performance optimization important?",
     "Increase complexity", "Remove security", "Improve speed and resource usage", "Replace documentation",
     "C", "Optimization improves responsiveness and efficiency."),
    ("What should you do when requirements change?",
     "Assess impact and update the plan", "Ignore changes", "Delete existing work", "Avoid discussion",
     "A", "Impact analysis helps manage scope and priorities."),
    ("Why are backups important?",
     "Increase downtime", "Remove authentication", "Replace development", "Recover lost data",
     "D", "Backups help restore information after data loss."),
    ("What is collaboration?",
     "Work without communication", "Work together toward a shared goal", "Hide information", "Avoid teammates",
     "B", "Collaboration combines team knowledge and effort."),
    ("What is the purpose of a code review?",
     "Increase mistakes", "Remove requirements", "Identify issues and improve code quality", "Avoid teamwork",
     "C", "Code reviews improve quality and maintainability."),
    ("What is an API generally used for?",
     "Allow software systems to communicate", "Delete databases", "Replace operating systems", "Format documents",
     "A", "APIs allow software components to communicate."),
    ("What does database normalization help reduce?",
     "Network speed", "User permissions", "Application screens", "Data redundancy",
     "D", "Normalization reduces unnecessary data duplication."),
    ("What is authentication?",
     "Improve screen design", "Verify a user's identity", "Delete records", "Increase file size",
     "B", "Authentication verifies the identity of a user."),
    ("What should be done before deploying a change?",
     "Skip checks", "Delete source code", "Test and review the change", "Ignore dependencies",
     "C", "Testing before deployment reduces failure risks."),
    ("Why is continuous learning important?",
     "Avoid new tools", "Stop improving", "Ignore industry changes", "Adapt to new technologies",
     "D", "Continuous learning keeps professional skills current."),
    ("How should a critical project issue be handled?",
     "Assess impact, communicate, and resolve it", "Hide the issue", "Ignore users", "Make untested changes",
     "A", "A structured response helps reduce the impact of issues."),
]


class Command(BaseCommand):
    help = "Seed 20 MCQs for every active job role"

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0
        missing_roles = []

        for role_name in ROLES:
            role = JobRole.objects.filter(name=role_name, is_active=True).first()

            if not role:
                missing_roles.append(role_name)
                self.stdout.write(self.style.WARNING(f"Role not found: {role_name}"))
                continue

            for index, item in enumerate(MCQS, start=1):
                question, a, b, c, d, correct, explanation = item
                question_text = f"{role_name}: {question}"

                _, created = MCQQuestion.objects.get_or_create(
                    job_role=role,
                    text=question_text,
                    defaults={
                        "question_type": "technical",
                        "difficulty": "beginner" if index <= 10 else "intermediate",
                        "option_a": a,
                        "option_b": b,
                        "option_c": c,
                        "option_d": d,
                        "correct_option": correct,
                        "explanation": explanation,
                        "time_limit_seconds": 60,
                        "is_active": True,
                    },
                )

                if created:
                    created_count += 1
                else:
                    existing_count += 1

        self.stdout.write(self.style.SUCCESS(f"New MCQs created: {created_count}"))
        self.stdout.write(f"Already existing MCQs: {existing_count}")

        if missing_roles:
            self.stdout.write(self.style.WARNING(f"Missing or inactive roles: {missing_roles}"))

        self.stdout.write(self.style.SUCCESS("MCQ seeding completed!"))
