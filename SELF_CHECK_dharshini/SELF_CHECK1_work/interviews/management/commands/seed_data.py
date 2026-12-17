"""
Seed JobRoles and sample Questions for SELF CHECK.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from interviews.models import JobRole, Question, MCQQuestion


ROLES = [
    ("Python Developer", "🐍", 1),
    ("Java Developer", "☕", 2),
    ("Frontend Developer", "🎨", 3),
    ("Backend Developer", "⚙️", 4),
    ("Full Stack Developer", "🔗", 5),
    ("Software Engineer", "💻", 6),
    ("Data Analyst", "📊", 7),
    ("Data Scientist", "📈", 8),
    ("AI/ML Engineer", "🤖", 9),
    ("Data Engineer", "🗄️", 10),
    ("Cloud Engineer", "☁️", 11),
    ("DevOps Engineer", "🔄", 12),
    ("Cybersecurity Analyst", "🔒", 13),
    ("UI/UX Designer", "✨", 14),
    ("Database Administrator", "🗃️", 15),
    ("React Developer", "⚛️", 16),
    ("Android Developer", "📱", 17),
    ("Software Tester/QA Engineer", "🧪", 18),
]

# Sample questions (role name, type, difficulty, text, expected points)
SAMPLE_QUESTIONS = [
    ("Python Developer", "technical", "beginner",
     "What are the differences between a list and a tuple in Python?",
     "Mutability, syntax, performance, use cases for each."),
    ("Python Developer", "programming", "intermediate",
     "Write a function to reverse a linked list. Explain your approach and time complexity.",
     "Iterative or recursive approach, O(n) time, O(1) or O(n) space, edge cases (empty, single node)."),
    ("Python Developer", "hr", "beginner",
     "Tell me about a challenging project you worked on and how you handled it.",
     "STAR method: Situation, Task, Action, Result. Specific example, ownership, outcome."),
    ("Python Developer", "scenario", "intermediate",
     "How would you debug a production issue where an API suddenly starts returning 500 errors for some users?",
     "Logs, monitoring, reproduce, isolate, rollback strategy, root cause analysis."),
    ("Java Developer", "technical", "beginner",
     "Explain the difference between JDK, JRE and JVM.",
     "JDK includes tools + JRE; JRE runs apps; JVM executes bytecode. Platform independence."),
    ("Java Developer", "programming", "intermediate",
     "How does HashMap work internally in Java? What happens on hash collisions?",
     "Array of buckets, hash function, chaining or treeify, load factor, resize."),
    ("Frontend Developer", "technical", "beginner",
     "What is the difference between CSS Grid and Flexbox? When would you use each?",
     "1D vs 2D layout, use cases, alignment properties."),
    ("Frontend Developer", "programming", "intermediate",
     "Explain how the virtual DOM works in React and why it improves performance.",
     "Diffing, reconciliation, batching updates, avoid direct DOM manipulation."),
    ("Backend Developer", "technical", "intermediate",
     "What is the difference between authentication and authorization? Give examples.",
     "AuthN = who you are; AuthZ = what you can do. JWT, sessions, RBAC examples."),
    ("Backend Developer", "scenario", "advanced",
     "Design a rate-limiting system for a public API. Discuss approaches and trade-offs.",
     "Token bucket, sliding window, Redis, distributed concerns, fairness."),
    ("Full Stack Developer", "technical", "intermediate",
     "How would you structure a REST API for a blog platform? Outline main resources and endpoints.",
     "Resources: posts, users, comments. CRUD verbs, status codes, pagination, auth."),
    ("Software Engineer", "problem_solving", "intermediate",
     "How would you find the first non-repeating character in a string? Discuss complexity.",
     "Hash map of counts + order, or two passes. O(n) time."),
    ("Data Analyst", "technical", "beginner",
     "What is the difference between INNER JOIN and LEFT JOIN in SQL?",
     "Matching rows only vs all left + matching right. Nulls on non-match."),
    ("Data Scientist", "technical", "intermediate",
     "Explain bias-variance tradeoff. How does it relate to overfitting?",
     "High bias underfit; high variance overfit. Regularization, cross-validation."),
    ("AI/ML Engineer", "technical", "intermediate",
     "What is the difference between supervised, unsupervised and reinforcement learning?",
     "Labeled data vs patterns vs reward signal. Examples of each."),
    ("Cloud Engineer", "technical", "intermediate",
     "Explain the shared responsibility model in cloud computing (AWS/Azure/GCP).",
     "Provider vs customer: physical, network, OS, data, identity."),
    ("DevOps Engineer", "technical", "intermediate",
     "What is CI/CD? Describe a simple pipeline for a web application.",
     "Continuous integration/delivery. Build, test, deploy stages. Tools."),
    ("Cybersecurity Analyst", "technical", "beginner",
     "What is the CIA triad in information security?",
     "Confidentiality, Integrity, Availability. Examples and threats."),
    ("UI/UX Designer", "hr", "beginner",
     "Walk me through your design process from research to final UI.",
     "Research, personas, wireframes, prototypes, testing, iteration."),
    ("Database Administrator", "technical", "intermediate",
     "What is database normalization? Explain 1NF, 2NF and 3NF briefly.",
     "Reduce redundancy. Atomic values, full dependency, no transitive deps."),
    ("React Developer", "programming", "intermediate",
     "Explain React hooks: useState and useEffect. When do you need a cleanup function?",
     "State updates, side effects, dependency array, subscriptions cleanup."),
    ("Android Developer", "technical", "beginner",
     "What is the Android activity lifecycle? Name the main callbacks.",
     "onCreate, onStart, onResume, onPause, onStop, onDestroy."),
    ("Software Tester/QA Engineer", "technical", "beginner",
     "What is the difference between functional and non-functional testing?",
     "What system does vs how well (performance, security, usability)."),
    ("Software Engineer", "hr", "intermediate",
     "Describe a time you disagreed with a teammate. How did you resolve it?",
     "STAR: professional disagreement, communication, data-driven outcome."),
]


# Sample MCQ questions: (role, type, difficulty, text, A, B, C, D, correct, explanation)
SAMPLE_MCQS = [
    ("Python Developer", "technical", "beginner",
     "Which of the following is mutable in Python?",
     "tuple", "list", "str", "frozenset", "B",
     "Lists are mutable; tuples, strings and frozensets are immutable."),
    ("Python Developer", "programming", "intermediate",
     "What is the time complexity of list.append() in Python (amortized)?",
     "O(1)", "O(n)", "O(log n)", "O(n log n)", "A",
     "append is amortized O(1) because of overallocation."),
    ("Python Developer", "aptitude", "beginner",
     "If x = [1, 2, 3] and y = x, then y.append(4). What is x?",
     "[1, 2, 3]", "[1, 2, 3, 4]", "Error", "[4]", "B",
     "y and x reference the same list object."),
    ("Java Developer", "technical", "beginner",
     "Which keyword is used to inherit a class in Java?",
     "implements", "extends", "inherits", "super", "B",
     "extends is used for class inheritance; implements is for interfaces."),
    ("Frontend Developer", "technical", "beginner",
     "Which CSS property is used to change the text color of an element?",
     "font-color", "text-color", "color", "foreground", "C",
     "The correct property is 'color'."),
    ("Data Analyst", "sql", "beginner",
     "Which SQL clause is used to filter rows after aggregation?",
     "WHERE", "HAVING", "GROUP BY", "ORDER BY", "B",
     "HAVING filters groups; WHERE filters rows before grouping."),
    ("Data Analyst", "data_analysis", "intermediate",
     "Which measure of central tendency is most affected by outliers?",
     "Median", "Mode", "Mean", "Range", "C",
     "The mean is sensitive to extreme values."),
    ("Backend Developer", "technical", "intermediate",
     "What does REST stand for?",
     "Remote Execution State Transfer", "Representational State Transfer",
     "Resource Endpoint Standard Type", "Reliable Event Stream Transfer", "B",
     "REST = Representational State Transfer."),
    ("Software Engineer", "problem_solving", "intermediate",
     "What is the space complexity of merge sort?",
     "O(1)", "O(log n)", "O(n)", "O(n log n)", "C",
     "Merge sort typically needs O(n) auxiliary space."),
    ("Software Engineer", "hr", "beginner",
     "In the STAR method, what does the 'A' stand for?",
     "Analysis", "Action", "Achievement", "Approach", "B",
     "STAR: Situation, Task, Action, Result."),
    ("Database Administrator", "sql", "intermediate",
     "Which isolation level prevents dirty reads but allows non-repeatable reads?",
     "READ UNCOMMITTED", "READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE", "B",
     "READ COMMITTED is the common default that blocks dirty reads."),
    ("AI/ML Engineer", "technical", "intermediate",
     "Which of the following is a supervised learning algorithm?",
     "K-Means", "DBSCAN", "Linear Regression", "PCA", "C",
     "Linear Regression uses labeled data; the others are unsupervised."),
    ("DevOps Engineer", "scenario", "intermediate",
     "What is the primary purpose of a blue-green deployment?",
     "Reduce database size", "Zero-downtime releases with easy rollback",
     "Encrypt traffic", "Load balance CPU", "B",
     "Blue-green keeps two environments so traffic can switch instantly."),
    ("Cybersecurity Analyst", "technical", "beginner",
     "What does the 'I' in the CIA triad stand for?",
     "Identity", "Integrity", "Infrastructure", "Inspection", "B",
     "CIA: Confidentiality, Integrity, Availability."),
    ("Full Stack Developer", "programming", "beginner",
     "In HTTP, which status code means 'Created'?",
     "200", "201", "204", "301", "B",
     "201 Created is returned after successful resource creation."),
]


class Command(BaseCommand):
    help = "Seed job roles, sample AI interview questions, and sample MCQ questions"

    def handle(self, *args, **options):
        role_map = {}
        for name, icon, order in ROLES:
            role, created = JobRole.objects.update_or_create(
                slug=slugify(name),
                defaults={"name": name, "icon": icon, "order": order, "is_active": True},
            )
            role_map[name] = role
            self.stdout.write(f"{'Created' if created else 'Updated'} role: {name}")

        created_q = 0
        for role_name, qtype, diff, text, points in SAMPLE_QUESTIONS:
            role = role_map.get(role_name)
            if not role:
                continue
            _, was_created = Question.objects.get_or_create(
                job_role=role,
                text=text,
                defaults={
                    "question_type": qtype,
                    "difficulty": diff,
                    "expected_answer_points": points,
                    "is_active": True,
                    "time_limit_seconds": 180,
                },
            )
            if was_created:
                created_q += 1

        created_mcq = 0
        for role_name, qtype, diff, text, a, b, c, d, correct, explanation in SAMPLE_MCQS:
            role = role_map.get(role_name)
            if not role:
                continue
            _, was_created = MCQQuestion.objects.get_or_create(
                job_role=role,
                text=text,
                defaults={
                    "question_type": qtype,
                    "difficulty": diff,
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
            if was_created:
                created_mcq += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete. New AI questions: {created_q}, New MCQ questions: {created_mcq}"
        ))
