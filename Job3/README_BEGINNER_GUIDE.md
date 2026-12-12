# Green Life Clinic REST API — Beginner Installation and Explanation

This project implements the requirements visible in the supplied NSDA Level-4 Job 03 image.

## A. Install and run locally (Windows)

1. Install Python 3.10+ from https://www.python.org/downloads/.
2. Extract this ZIP archive.
3. Open Command Prompt in the extracted `GreenLifeClinic_REST_API` folder (the folder containing `manage.py`).
4. Run each command in order:

```bash
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py makemigrations clinic
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open:
- Website: http://127.0.0.1:8000/
- API overview: http://127.0.0.1:8000/api/
- Departments: http://127.0.0.1:8000/api/departments/
- Doctors: http://127.0.0.1:8000/api/doctors/
- Admin: http://127.0.0.1:8000/admin/

## B. Add sample records using Django Admin

1. Visit `/admin/` and log in using the superuser created above.
2. Add Departments first (e.g. Medicine, 2nd Floor; Child, 3rd Floor; Skin, 4th Floor; Eye, 1st Floor).
3. Add Doctors and select an existing department.
4. Select one of Medicine, Child, Skin or Eye for specialization.
5. Enter joining date, consultation fee, and availability.

The Doctor foreign key requires a Department to exist first.

## C. API access and token authentication

### Public read
A browser or API client can GET:
- `GET /api/departments/`
- `GET /api/doctors/`

### Doctor search, filters and pagination
- `GET /api/doctors/?search=amina` searches doctor name.
- `GET /api/doctors/?search=Medicine` searches department name too.
- `GET /api/doctors/?specialization=Skin`
- `GET /api/doctors/?is_available=true`
- `GET /api/doctors/?search=Eye&specialization=Eye&is_available=true`
- `GET /api/doctors/?page=2`

The response has `count`, `next`, `previous`, and `results`. The page size is 5.

### Get a token
Send POST `/api/token/` with JSON:
```json
{"username":"your_username","password":"your_password"}
```
The response contains a token:
```json
{"token":"your-token-value"}
```

For protected write requests, include this HTTP header:
```text
Authorization: Token your-token-value
```

Anyone can read department and doctor lists. A valid token user can create/update. Only a staff/admin account can delete a doctor. Django's `is_staff` flag is used for the admin-delete rule.

## D. Patient registration and email activation

Send POST `/api/register/` with JSON:
```json
{
  "username": "patient01",
  "email": "patient@example.com",
  "password": "StrongPassword123!",
  "first_name": "Asha",
  "last_name": "Rahman",
  "phone": "01700000000",
  "address": "Dhaka, Bangladesh"
}
```

The account is created with `is_active=False`. An activation link is emailed. The patient must open that link before Django will issue a token for the account.

By default, local email uses Django's console backend. This means the activation email appears in the terminal window where `runserver` is running. Open the printed activation URL in your browser.

For actual email delivery, configure SMTP environment variables (see `.env.example`). Do not commit email passwords to GitHub. Gmail generally requires an App Password when two-step verification is enabled; never use your normal Gmail password in source code.

## E. Appointment requests and notifications

A patient with an active account obtains a token from `/api/token/`.

Create an appointment:
`POST /api/appointments/`

Header:
`Authorization: Token your-token-value`

JSON:
```json
{
  "doctor": 1,
  "appointment_date": "2026-12-20T10:30:00+06:00",
  "problem": "Fever and headache"
}
```

The API sets the patient from the authenticated account and status to Pending; clients cannot choose another patient or set the initial status.

Patients can list their own appointments with `GET /api/appointments/`. Staff can see all appointments. Only staff can update an appointment status. When staff changes it to Approved or Rejected, the patient receives an email. For example, send PATCH `/api/appointments/1/` with:
```json
{"status":"Approved"}
```
Use a staff token.

## F. Run tests

```bash
python manage.py test clinic
```

The test suite checks public doctor reads, anonymous write denial, token user write access, admin-only doctor deletion, search/filter behavior and five-item pagination. There are more than the three tests required by the assignment.

## G. Understand the important Python files

### `manage.py`
- `import os` loads Python tools for environment variables.
- `import sys` reads terminal command arguments.
- `main()` is the function Django starts when you run this file.
- `DJANGO_SETTINGS_MODULE` tells Django which settings configuration to load.
- `execute_from_command_line(sys.argv)` passes commands such as `runserver`, `migrate` and `test` to Django.
- `if __name__ == "__main__"` ensures `main()` runs when this file is executed directly.

### `greenlife_clinic/settings.py`
- `BASE_DIR` calculates the project folder.
- `SECRET_KEY`, `DEBUG` and `ALLOWED_HOSTS` control security and development/hosting configuration.
- `INSTALLED_APPS` enables Django admin, authentication, REST Framework, token authentication, filtering and the clinic app.
- `MIDDLEWARE` processes incoming requests and outgoing responses.
- `ROOT_URLCONF` identifies the main URL configuration.
- `TEMPLATES` tells Django where HTML templates are stored.
- `DATABASES` chooses PostgreSQL when a `DATABASE_URL` exists; otherwise it uses local SQLite.
- `REST_FRAMEWORK` sets token authentication, permissions, filtering and five-item pagination.
- `EMAIL_*` settings configure outgoing email.
- `SITE_BASE_URL` is the public base URL used in activation links.

### `clinic/models.py`
A model is a Python class that Django converts into a database table.
- `Department` stores department name and floor.
- `Doctor` stores doctor details. `ForeignKey` connects each doctor to one department. `PROTECT` prevents deleting a department while doctors still refer to it.
- `PatientProfile` uses `OneToOneField` so one Django user has one profile.
- `AppointmentRequest` links a built-in user to a doctor. A patient may make many requests; a doctor may receive many requests.
- `choices` restricts specialization and appointment status to the values in the assignment.
- `__str__` provides readable labels in Django Admin.

### `clinic/serializers.py`
A serializer converts model objects to JSON and validates incoming JSON.
- `DepartmentSerializer` exposes department fields.
- `DoctorSerializer` exposes doctor fields and a read-only department name.
- `PatientRegistrationSerializer` validates new patient details, hashes the password with `set_password`, creates an inactive user and creates the patient profile.
- `AppointmentRequestSerializer` prevents the client from choosing the patient or initial status. It sends an email when staff changes status to Approved or Rejected.

### `clinic/permissions.py`
`SAFE_METHODS` means GET, HEAD and OPTIONS. Those requests are public. Other write methods need a signed-in user; DELETE needs `is_staff=True`.

### `clinic/views.py`
- `DepartmentViewSet` provides list, detail, create, update and delete API actions.
- `DoctorViewSet` provides doctor CRUD, search, filters and pagination.
- `PatientRegistrationView` creates an inactive patient and emails a signed activation URL.
- `AppointmentViewSet` lets patients access their own appointment requests and staff access all requests. Only staff can update or delete.
- `api_root` gives a directory of API endpoints.

### `clinic/web_views.py`
The activation view decodes the user ID from the link and validates the time-limited token. A valid token changes `is_active` to `True`.

### `clinic/urls.py` and `greenlife_clinic/urls.py`
URL patterns connect browser/API paths to views. The router automatically creates standard REST endpoints for the viewsets.

### `clinic/admin.py`
Registers the four clinic models in Django Admin, so sample departments, doctors, profiles and appointments can be managed.

### `clinic/tests.py`
Automated tests send simulated HTTP requests to the API and check expected status codes and response data.

## H. GitHub workflow

Create an empty GitHub repository, then from the project folder run:

```bash
git init
git add .
git commit -m "Create Green Life Clinic Django REST API"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/greenlife-clinic-api.git
git push -u origin main
```

After each major milestone:
```bash
git add .
git commit -m "Describe the completed feature"
git push
```

`.gitignore` excludes the virtual environment, SQLite database, environment secrets, generated static files and Python cache files. Never push `.env` or real email credentials.

## I. Online deployment outline (Render example)

1. Push the project to GitHub.
2. Create a Render account and connect GitHub.
3. Create a PostgreSQL database in Render and copy its internal connection URL.
4. Create a Web Service from the repository.
5. Build command:
   `pip install -r requirements.txt`
6. Start command:
   `python manage.py migrate && python manage.py collectstatic --noinput && gunicorn greenlife_clinic.wsgi:application`
7. Add environment variables:
   - `SECRET_KEY`: a long random secret
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: your Render hostname
   - `DATABASE_URL`: Render PostgreSQL internal URL
   - `SITE_BASE_URL`: your full HTTPS Render website URL
   - SMTP email variables for real email delivery
8. Deploy. Create a production superuser using the hosting provider's shell:
   `python manage.py createsuperuser`
9. Test the live `/`, `/api/`, `/api/doctors/` and `/admin/` URLs.

Hosting providers change their dashboards and plan rules. Confirm current pricing and deployment instructions in the provider's official documentation. Do not claim the project is live until you have deployed it and tested its public URL.

## J. Before production

This is an educational starter project. Before real clinic use, add HTTPS enforcement, secure cookie settings, rate limiting, audit logs, backup/restore, stronger appointment validation, privacy review, and a proper SMTP provider. Review who is allowed to create/update doctor records: this assignment explicitly says a token user can add/update, so the current API follows that requirement. In a real clinic, you may want to limit doctor editing to staff.
