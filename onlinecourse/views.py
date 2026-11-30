from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RegistrationForm
from .models import Choice, Course, Enrollment, Question, Submission


def course_list(request):
    courses = Course.objects.prefetch_related("lesson_set").all()
    enrolled_course_ids = set()

    if request.user.is_authenticated:
        enrolled_course_ids = set(
            Enrollment.objects.filter(user=request.user).values_list("course_id", flat=True)
        )

    for course in courses:
        course.is_enrolled = course.id in enrolled_course_ids

    return render(
        request,
        "onlinecourse/course_list_bootstrap.html",
        {"course_list": courses},
    )


def course_details(request, course_id):
    course = get_object_or_404(
        Course.objects.prefetch_related("lesson_set__question_set__choice_set"),
        pk=course_id,
    )
    is_enrolled = False

    if request.user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(
            user=request.user,
            course=course,
        ).exists()

    return render(
        request,
        "onlinecourse/course_details_bootstrap.html",
        {"course": course, "is_enrolled": is_enrolled},
    )


@login_required
@require_POST
def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    with transaction.atomic():
        _, created = Enrollment.objects.get_or_create(
            user=request.user,
            course=course,
            defaults={"mode": Enrollment.Mode.HONOR},
        )

        if created:
            Course.objects.filter(pk=course.pk).update(
                total_enrollment=F("total_enrollment") + 1
            )

    return redirect("onlinecourse:course_details", course_id=course.id)


def extract_answers(request):
    """Return the choice ids selected in the exam form."""
    selected_ids = set()

    for key, values in request.POST.lists():
        if not key.startswith("choice_"):
            continue

        for value in values:
            try:
                selected_ids.add(int(value))
            except (TypeError, ValueError) as error:
                raise ValueError("Choice ids must be integers.") from error

    return selected_ids


@login_required
@require_POST
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.filter(
        user=request.user,
        course=course,
    ).first()

    if enrollment is None:
        return redirect("onlinecourse:course_details", course_id=course.id)

    try:
        selected_ids = extract_answers(request)
    except ValueError:
        return HttpResponseBadRequest("Invalid choice selection.")

    selected_choices = list(
        Choice.objects.filter(
            question__lesson__course=course,
            id__in=selected_ids,
        )
    )

    if len(selected_choices) != len(selected_ids):
        return HttpResponseBadRequest("All choices must belong to this course.")

    with transaction.atomic():
        submission = Submission.objects.create(enrollment=enrollment)
        submission.choices.set(selected_choices)

    return redirect(
        "onlinecourse:show_exam_result",
        course_id=course.id,
        submission_id=submission.id,
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(
        Submission.objects.select_related("enrollment"),
        pk=submission_id,
        enrollment__course=course,
        enrollment__user=request.user,
    )

    selected_ids = set(submission.choices.values_list("id", flat=True))
    questions = Question.objects.filter(
        lesson__course=course
    ).prefetch_related("choice_set")

    earned_points = 0
    total_points = 0
    results = []

    for question in questions:
        is_correct = question.is_get_score(selected_ids)
        total_points += question.grade

        if is_correct:
            earned_points += question.grade

        results.append(
            {
                "question": question,
                "is_correct": is_correct,
                "earned": question.grade if is_correct else 0,
                "choices": [
                    {
                        "choice": choice,
                        "selected": choice.id in selected_ids,
                    }
                    for choice in question.choice_set.all()
                ],
            }
        )

    grade = round(100 * earned_points / total_points, 2) if total_points else 0

    return render(
        request,
        "onlinecourse/exam_result_bootstrap.html",
        {
            "course": course,
            "submission": submission,
            "grade": grade,
            "earned_points": earned_points,
            "total_points": total_points,
            "results": results,
        },
    )


def registration_request(request):
    form = RegistrationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("onlinecourse:index")

    return render(
        request,
        "onlinecourse/user_registration_bootstrap.html",
        {"form": form},
    )


def login_request(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )

        if user is not None:
            login(request, user)
            return redirect("onlinecourse:index")

        return render(
            request,
            "onlinecourse/user_login_bootstrap.html",
            {"message": "Invalid username or password."},
        )

    return render(request, "onlinecourse/user_login_bootstrap.html")


@require_POST
def logout_request(request):
    logout(request)
    return redirect("onlinecourse:index")
