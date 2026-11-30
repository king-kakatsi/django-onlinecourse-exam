# OnlineCourse - Django exam project

Final project for the Django course: an online course catalogue where enrolled learners can take a multiple-choice exam and see a detailed result page.

## Stack

- Python 3.14
- Django 6.1.3
- SQLite
- Bootstrap 5 (CDN)

## Features

- Course catalogue and course detail pages
- Registration, login and logout
- Enrollment per course
- Exam built with `Question`, `Choice` and `Submission`
- Admin inlines for lessons, questions and choices
- Server-side score calculation with a percentage result
- Per-question result page with correct answers and selected answers
- Access control: only enrolled learners can submit; a learner cannot read another learner's result

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

### Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `AdminPass123!` |
| Learner | `learner` | `LearnerPass123!` |

`seed_demo` reads `DEMO_ADMIN_PASSWORD` and `DEMO_LEARNER_PASSWORD` from the environment. Override them before running the command if needed, and change the passwords before any non-local use.

## Routes

| URL | View |
|---|---|
| `/` | Course list |
| `/1/` | Course detail and exam |
| `/registration/` | Registration |
| `/login/` | Login |
| `/logout/` | Logout |
| `/1/enroll/` | Enroll in a course |
| `/1/submit/` | Submit the exam |
| `/1/submission/1/result/` | Exam result |
| `/admin/` | Django admin |

## Grading deliverables

| Deliverable | File |
|---|---|
| Models | [models.py](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/onlinecourse/models.py) |
| Admin | [admin.py](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/onlinecourse/admin.py) |
| Course detail template | [course_details_bootstrap.html](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/onlinecourse/templates/onlinecourse/course_details_bootstrap.html) |
| Views | [views.py](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/onlinecourse/views.py) |
| URLs | [urls.py](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/onlinecourse/urls.py) |
| Admin site screenshot | [screenshots/03-admin-site.png](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/screenshots/03-admin-site.png) |
| Successful exam screenshot | [screenshots/07-final.png](https://github.com/king-kakatsi/django-onlinecourse-exam/blob/main/screenshots/07-final.png) |

### Screenshots

![Admin site](screenshots/03-admin-site.png)

![Successful exam result](screenshots/07-final.png)

## Tests

```bash
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
```

The test suite covers exact answer selection, submission creation, score calculation, access control between learners and the non-enrolled redirect.

## Project structure

```text
.
├── manage.py
├── requirements.txt
├── myproject/                  # Django project settings and root URLs
├── onlinecourse/
│   ├── admin.py                # Admin inlines and registrations
│   ├── forms.py                # Registration form
│   ├── management/commands/    # seed_demo command
│   ├── migrations/
│   ├── models.py               # Course, Lesson, Enrollment, Question, Choice, Submission
│   ├── templates/onlinecourse/ # Bootstrap templates
│   ├── tests.py
│   ├── urls.py
│   └── views.py
└── screenshots/
```

## Notes

- The passing threshold is strictly greater than 80%, matching the course template.
- `DEBUG` is enabled by default for the screenshots. Set `DJANGO_DEBUG=0` and a real `DJANGO_SECRET_KEY` before deploying.
- `.hidden/` contains private course material and is ignored by Git.
