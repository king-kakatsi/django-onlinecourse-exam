from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Instructor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_time = models.BooleanField(default=True)
    total_learners = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Learner(models.Model):
    class Occupation(models.TextChoices):
        STUDENT = "student", "Student"
        DEVELOPER = "developer", "Developer"
        DATA_SCIENTIST = "data_scientist", "Data Scientist"
        DATABASE_ADMIN = "dba", "Database Admin"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    occupation = models.CharField(
        max_length=20,
        choices=Occupation.choices,
        default=Occupation.STUDENT,
    )
    social_link = models.URLField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_occupation_display()})"


class Course(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to="course_images/", blank=True)
    description = models.CharField(max_length=1000)
    pub_date = models.DateField(default=timezone.localdate)
    instructors = models.ManyToManyField(Instructor, blank=True)
    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Enrollment",
        blank=True,
    )
    total_enrollment = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-pub_date", "name"]

    def __str__(self):
        return self.name


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=1)
    content = models.TextField()

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    class Mode(models.TextChoices):
        AUDIT = "audit", "Audit"
        HONOR = "honor", "Honor"
        BETA = "beta", "Beta"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date_enrolled = models.DateTimeField(auto_now_add=True)
    mode = models.CharField(
        max_length=5,
        choices=Mode.choices,
        default=Mode.AUDIT,
    )
    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "course"],
                name="unique_user_course_enrollment",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.course.name}"


class Question(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    question_text = models.CharField(max_length=255)
    grade = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["pk"]

    def is_get_score(self, selected_ids):
        """Return True only when every correct choice and no wrong choice was selected."""
        correct_ids = set(
            self.choice_set.filter(is_correct=True).values_list("id", flat=True)
        )
        question_choice_ids = set(
            self.choice_set.values_list("id", flat=True)
        )
        selected_for_question = set(selected_ids) & question_choice_ids

        return bool(correct_ids) and selected_for_question == correct_ids

    def __str__(self):
        return self.question_text


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice_text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.choice_text


class Submission(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE)
    choices = models.ManyToManyField(Choice)

    def __str__(self):
        return f"Submission {self.pk} - {self.enrollment}"
