import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from onlinecourse.models import (
    Choice,
    Course,
    Enrollment,
    Instructor,
    Learner,
    Lesson,
    Question,
)


class Command(BaseCommand):
    help = "Create a demo course, exam and accounts for local testing."

    @transaction.atomic
    def handle(self, *args, **options):
        user_model = get_user_model()

        admin_password = os.environ.get("DEMO_ADMIN_PASSWORD", "AdminPass123!")
        learner_password = os.environ.get("DEMO_LEARNER_PASSWORD", "LearnerPass123!")

        admin, admin_created = user_model.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@example.com",
                "first_name": "Course",
                "last_name": "Admin",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if admin_created:
            admin.set_password(admin_password)
            admin.save()

        learner, learner_created = user_model.objects.get_or_create(
            username="learner",
            defaults={
                "email": "learner@example.com",
                "first_name": "Demo",
                "last_name": "Learner",
            },
        )
        if learner_created:
            learner.set_password(learner_password)
            learner.save()

        instructor_profile, _ = Instructor.objects.get_or_create(
            user=admin,
            defaults={"full_time": True, "total_learners": 0},
        )
        Learner.objects.get_or_create(
            user=learner,
            defaults={"occupation": Learner.Occupation.STUDENT},
        )

        course, _ = Course.objects.get_or_create(
            name="Django Web Framework",
            defaults={
                "description": (
                    "Learn how to build web applications with Django, "
                    "from models and views to templates and forms."
                ),
                "pub_date": timezone.localdate(),
            },
        )
        course.instructors.add(instructor_profile)

        lessons = [
            {
                "title": "Django fundamentals",
                "order": 1,
                "content": (
                    "Django follows the model-template-view pattern. "
                    "Models describe the data, views handle requests and templates render HTML."
                ),
                "questions": [
                    {
                        "question_text": "Which file stores the database models in a Django app?",
                        "grade": 10,
                        "choices": [
                            ("models.py", True),
                            ("views.py", False),
                            ("urls.py", False),
                        ],
                    },
                    {
                        "question_text": "What does a Django view return?",
                        "grade": 10,
                        "choices": [
                            ("An HTTP response", True),
                            ("A database table", False),
                            ("A Python virtual environment", False),
                        ],
                    },
                ],
            },
            {
                "title": "Models and the admin site",
                "order": 2,
                "content": (
                    "Django models are Python classes that map to database tables. "
                    "The admin site gives you a ready-made interface to manage that data."
                ),
                "questions": [
                    {
                        "question_text": "Which command applies model changes to the database?",
                        "grade": 10,
                        "choices": [
                            ("python manage.py migrate", True),
                            ("python manage.py runserver", False),
                            ("python manage.py startapp", False),
                        ],
                    },
                ],
            },
        ]

        for lesson_data in lessons:
            lesson, _ = Lesson.objects.get_or_create(
                course=course,
                title=lesson_data["title"],
                defaults={
                    "order": lesson_data["order"],
                    "content": lesson_data["content"],
                },
            )

            for question_data in lesson_data["questions"]:
                question, _ = Question.objects.get_or_create(
                    lesson=lesson,
                    question_text=question_data["question_text"],
                    defaults={"grade": question_data["grade"]},
                )

                for choice_text, is_correct in question_data["choices"]:
                    Choice.objects.get_or_create(
                        question=question,
                        choice_text=choice_text,
                        defaults={"is_correct": is_correct},
                    )

        Enrollment.objects.get_or_create(
            user=learner,
            course=course,
            defaults={"mode": Enrollment.Mode.HONOR},
        )
        course.total_enrollment = course.enrollment_set.count()
        course.save(update_fields=["total_enrollment"])

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))
        self.stdout.write(f"Admin: admin / {admin_password}")
        self.stdout.write(f"Learner: learner / {learner_password}")
        self.stdout.write(f"Course: {course.name} (id={course.id})")
