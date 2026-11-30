from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Choice, Course, Enrollment, Lesson, Question, Submission


class ExamTestCase(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="learner",
            password="test-password",
        )
        self.other_user = user_model.objects.create_user(
            username="other",
            password="test-password",
        )
        self.course = Course.objects.create(
            name="Test course",
            description="A course used by the test suite.",
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Test lesson",
            order=1,
            content="Lesson content.",
        )
        self.question = Question.objects.create(
            lesson=self.lesson,
            question_text="Pick the correct answer.",
            grade=100,
        )
        self.correct_choice = Choice.objects.create(
            question=self.question,
            choice_text="Correct",
            is_correct=True,
        )
        self.wrong_choice = Choice.objects.create(
            question=self.question,
            choice_text="Wrong",
            is_correct=False,
        )
        self.enrollment = Enrollment.objects.create(
            user=self.user,
            course=self.course,
        )

    def test_is_get_score_requires_exact_selection(self):
        self.assertTrue(self.question.is_get_score({self.correct_choice.id}))
        self.assertFalse(self.question.is_get_score(set()))
        self.assertFalse(
            self.question.is_get_score(
                {self.correct_choice.id, self.wrong_choice.id}
            )
        )

    def test_submit_creates_submission_with_selected_choices(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("onlinecourse:submit", args=[self.course.id]),
            {f"choice_{self.correct_choice.id}": self.correct_choice.id},
        )

        submission = Submission.objects.get()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(submission.enrollment, self.enrollment)
        self.assertQuerySetEqual(
            submission.choices.all(),
            [self.correct_choice],
        )

    def test_show_exam_result_displays_a_perfect_score(self):
        self.client.force_login(self.user)
        submission = Submission.objects.create(enrollment=self.enrollment)
        submission.choices.add(self.correct_choice)

        response = self.client.get(
            reverse(
                "onlinecourse:show_exam_result",
                args=[self.course.id, submission.id],
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["grade"], 100)
        self.assertContains(response, "Congratulations")

    def test_other_user_cannot_view_a_submission(self):
        self.client.force_login(self.other_user)
        submission = Submission.objects.create(enrollment=self.enrollment)
        submission.choices.add(self.correct_choice)

        response = self.client.get(
            reverse(
                "onlinecourse:show_exam_result",
                args=[self.course.id, submission.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_non_enrolled_user_is_redirected_to_course_details(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse("onlinecourse:submit", args=[self.course.id]),
            {f"choice_{self.correct_choice.id}": self.correct_choice.id},
        )

        self.assertRedirects(
            response,
            reverse("onlinecourse:course_details", args=[self.course.id]),
        )

    def test_registration_creates_an_account(self):
        response = self.client.post(
            reverse("onlinecourse:registration"),
            {
                "username": "new-learner",
                "first_name": "New",
                "last_name": "Learner",
                "email": "new@example.com",
                "password1": "strong-test-password-42",
                "password2": "strong-test-password-42",
            },
        )

        self.assertRedirects(response, reverse("onlinecourse:index"))
        self.assertTrue(
            get_user_model().objects.filter(username="new-learner").exists()
        )
