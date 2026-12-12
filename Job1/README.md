# Green Life Clinic — Django Job 01

A beginner-friendly Django implementation of the Clinic Doctor Directory Website assignment.

## 1. Requirements
- Python 3.10+
- pip

## 2. Open the project folder
Extract the ZIP, open `GreenLifeClinic_Django_Project` in VS Code, then open its terminal.

## 3. Create and activate a virtual environment (Windows)

```bat
py -m venv venv
venv\Scripts\activate
```

If PowerShell blocks activation, select **Command Prompt** in the VS Code terminal and run the commands above. You can also run `venv\Scripts\python.exe` directly without activation.

## 4. Install Django

```bat
python -m pip install -r requirements.txt
```

## 5. Create database tables for Django's built-in apps

The doctor list itself is a Python list, as required. No Doctor model or doctor migration is used.

```bat
python manage.py migrate
```

## 6. Run the development server

```bat
python manage.py runserver
```

Open http://127.0.0.1:8000/

## URLs
- `/` — Home
- `/doctors/` — All doctors; search with `?q=Rafiq` or `?specialization=Skin`
- `/department/Medicine-Department/` — Department doctors
- `/doctors/1/` — Doctor details
- `/about/` — About the clinic
- `/enquiry/` — Enquiry form

## Search examples
- `http://127.0.0.1:8000/doctors/?q=Salma`
- `http://127.0.0.1:8000/doctors/?specialization=Eye`
- `http://127.0.0.1:8000/doctors/?q=Dr&specialization=Medicine`

## Production settings
For deployment, set environment variables:
- `DJANGO_SECRET_KEY`: long, random secret
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS=example.com,www.example.com`

Do not use the development fallback secret key in production. Configure HTTPS and secure cookies at the hosting/platform level as appropriate.

## Static files
During development, Django serves files from `clinic/static/`. For production:

```bat
python manage.py collectstatic
```

Set `STATIC_ROOT` is already configured to `staticfiles/`. Configure your production web server or hosting platform to serve that directory.

## Notes
- All four doctors are stored in `clinic/doctors.py`, not in the database.
- The enquiry form validates required fields and email format. This demo displays a success response; it does not send email or save enquiries.
- The assignment only asks for a suitable GET/POST response, so no enquiry model was added.
