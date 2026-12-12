# Green Life Clinic – Job 02 (Django)

This is a complete starter project for the uploaded Job 02 specification. It replaces the hard-coded doctor list from Job 01 with database records and adds patient registration, login, profile editing, appointment requests, and staff approval/rejection.

## 1. Install the tools

1. Install Python 3.11 or newer from https://www.python.org/downloads/ . On Windows, tick **Add Python to PATH** during installation.
2. Install Visual Studio Code from https://code.visualstudio.com/ .
3. Extract this ZIP file. In VS Code choose **File → Open Folder** and select the `green_life_clinic` folder (the folder containing `manage.py`).
4. Open **Terminal → New Terminal**.

Check Python:

```powershell
py --version
```

If `py` does not work, try `python --version`.

## 2. Create and activate a virtual environment (Windows PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

A virtual environment keeps this project's Python packages separate from other projects. If PowerShell blocks activation, run this once in that terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 3. Install Django

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` contains the Django version range used by this project.

## 4. Create database tables

```powershell
python manage.py makemigrations clinic
python manage.py migrate
```

- `makemigrations` creates a migration file describing the models.
- `migrate` applies those changes and creates the tables in SQLite (`db.sqlite3`).

## 5. Create the staff/admin account

```powershell
python manage.py createsuperuser
```

Enter a username, email and a strong password when prompted. This user can access `/admin/` and the staff-only doctor/appointment management pages. To allow another user into staff pages, open that user's account in Django admin and enable **Staff status**.

## 6. Run the website

```powershell
python manage.py runserver
```

Open these addresses in your browser:

- Website: http://127.0.0.1:8000/
- Django admin: http://127.0.0.1:8000/admin/

Stop the server with `Ctrl + C` in the terminal.

## 7. Recommended first-time test

1. Log in to `/admin/` using the superuser.
2. Add departments: Medicine (floor 2), Child Care (floor 3), Skin Care (floor 4), Eye Care (floor 5).
3. Add doctors. Choose one of the four specialization options and select a department. Set **is available** to yes.
4. Log out of admin, open the website and register as a patient.
5. Request an appointment with an available doctor for a future date.
6. Log back in as staff and open **Manage Requests**. Approve or reject the request.
7. Log in as the patient and open **My Appointments** to see the decision.

You can also add/edit/delete doctors from the staff website pages. The doctor delete operation may be blocked if appointment records refer to that doctor; this is intentional protection against deleting data needed by appointment history. In that case, edit the doctor and turn off availability.

## 8. What each important file does

| File | Purpose |
|---|---|
| `manage.py` | Runs Django commands such as migrate and runserver. |
| `green_life_clinic/settings.py` | Project configuration, installed apps, database, templates, timezone and login settings. |
| `green_life_clinic/urls.py` | Main URL router; sends clinic URLs to the clinic app. |
| `clinic/models.py` | Database structure: Department, Doctor, PatientProfile and AppointmentRequest. |
| `clinic/managers.py` | (The available-doctor manager is defined alongside Doctor in `models.py`.) |
| `clinic/fields.py` | Custom phone number form field and validation. |
| `clinic/widgets.py` | Configurable custom text input widget. |
| `clinic/forms.py` | Registration, profile, doctor and appointment forms; validation and CSS setup. |
| `clinic/dao.py` | Appointment Data Access Object (DAO), which centralizes create/read/update/delete operations. |
| `clinic/views.py` | Website request handling, class-based views and staff/patient access restrictions. |
| `clinic/urls.py` | URL patterns for registration, doctors, appointments and staff pages. |
| `clinic/admin.py` | Makes the four models manageable in Django admin. |
| `clinic/templates/clinic/` | HTML pages displayed in the browser. |
| `clinic/static/clinic/style.css` | Small set of project-specific CSS styles. |
| `shell_commands.txt` | Sample shell commands for creating, reading, updating, deleting and querying records. |

## 9. How the database relationships work

- **Department → Doctor:** one department can have many doctors. Each doctor belongs to one department (`ForeignKey`).
- **User → PatientProfile:** one user has one patient profile (`OneToOneField`). Django's built-in User stores username, name, email and password; the profile stores phone and address.
- **User → AppointmentRequest:** one patient can submit many appointment requests (`ForeignKey`).
- **Doctor → AppointmentRequest:** one doctor can receive many appointment requests (`ForeignKey`).

`on_delete=PROTECT` on Doctor's department and appointment's doctor prevents removal of a department/doctor while dependent records still use it. `on_delete=CASCADE` on a patient's profile/requests removes those related records when the user is deleted.

## 10. How the nine job requirements are implemented

1. **Models and migration:** `Department`, `Doctor`, `PatientProfile`, and `AppointmentRequest` are in `clinic/models.py`. Run `makemigrations` and `migrate`.
2. **Sample data and shell:** use Django admin or the examples in `shell_commands.txt`. Uncomment the optional appointment/delete examples only when you want to execute them.
3. **Queries and manager:** `Department.doctors` retrieves related doctors; `Doctor.objects.count()` counts all doctors; `order_by()` sorts; `Doctor.available_doctors` filters `is_available=True`.
4. **Staff-only doctor CRUD:** `StaffRequiredMixin` checks `request.user.is_staff`. List, create, update and delete use Django class-based generic views.
5. **Registration form:** `PatientRegistrationForm.__init__()` sets labels, help text, initial widget attributes/CSS classes and placeholders. `register.html` renders each field individually.
6. **POST registration and partial profile update:** registration checks the built-in password confirmation and unique username, and `clean_email()` checks email uniqueness. The save method creates the related profile. `PatientProfileUpdateForm` exposes only phone and address.
7. **Model forms:** `DoctorForm` adds/edits doctors. `AppointmentRequestForm` validates the future date and prevents a duplicate patient + doctor + date request. A database unique constraint provides a second layer of protection.
8. **Custom field and widgets:** `PhoneNumberField` validates phone number characters and digit count. `ConfigurableTextInput` accepts placeholder, CSS class and maxlength options. Doctor form widgets customize date, select, number and checkbox inputs.
9. **Authentication, authorization and DAO:** Django built-in login/logout and User model are used. Only logged-in users with a PatientProfile can request appointments. Only staff can manage doctors or approve/reject appointment requests. `AppointmentRequestDAO` contains create, read, update and delete methods.

## 11. Beginner explanation of the core code

### `models.py`

- `class Department(models.Model):` tells Django to create a database model/table named Department.
- `name = models.CharField(...)` stores short text; `unique=True` prevents duplicate department names.
- `floor = models.PositiveSmallIntegerField()` stores a non-negative whole number.
- `class Doctor(models.Model):` defines doctor records.
- `TextChoices` defines the only four allowed specialization values, so users choose Medicine, Child, Skin or Eye rather than typing arbitrary text.
- `ForeignKey(Department, ...)` creates the many-doctors-to-one-department relationship.
- `DateField()` stores a date; `DecimalField()` stores money accurately; `BooleanField()` stores true/false availability.
- `objects` is the normal manager. `available_doctors` is the custom manager that filters available doctors.
- `OneToOneField(User, ...)` means each patient profile is connected to exactly one login account.
- `AppointmentRequest` connects a patient account to a doctor and records the date, problem and status.
- `UniqueConstraint` prevents the same patient from making two requests for the same doctor on the same date, even if two requests arrive close together.

### `forms.py`

- A Django form translates submitted browser values into Python values and validates them.
- `UserCreationForm` already checks that the two password fields match and validates the password.
- `__init__()` runs when the form object is created. We use it to customize labels, help text, placeholders and CSS classes.
- `clean_email()` is a field-specific validation method. Django calls it during `form.is_valid()`.
- `save()` stores the built-in User and creates the related PatientProfile.
- `ModelForm` builds fields from a model. `DoctorForm` and `AppointmentRequestForm` therefore save model records after validation.
- `clean_appointment_date()` rejects dates in the past.
- `clean()` checks the combination of patient, doctor and appointment date for duplicates.

### `views.py`

- A view receives an HTTP request and returns an HTTP response.
- `get()` displays a form when the browser opens the page.
- `post()` receives submitted form values.
- `form.is_valid()` runs validation. Only after it returns true should the program save data.
- `redirect()` sends the browser to another URL after a successful operation.
- `LoginRequiredMixin` requires a signed-in user.
- `UserPassesTestMixin` calls `test_func()`. Here it allows only `is_staff=True` users.
- `ListView`, `CreateView`, `UpdateView` and `DeleteView` are Django generic class-based views that handle common CRUD patterns.

### `dao.py`

DAO means Data Access Object. It separates database operations from the view. For example, the view calls `AppointmentRequestDAO.create(...)` instead of writing the database query directly in the view. `list_for_patient()` reads only the logged-in patient's requests. `update()` changes approved fields and saves. `delete()` removes the supplied request.

## 12. Important notes

- The uploaded Job 02 image does not specify exact sample doctor names, fees, clinic branding, or appointment opening hours. The shell file uses clearly labelled example records; replace them with the actual Job 01 data if you have it.
- The uploaded specification says the doctor directory from Job 01 must be replaced. This project provides the database-backed directory, but it cannot automatically import your original Job 01 Python list because that source file was not attached with this image.
- This is a learning/development configuration (`DEBUG=True`, local SQLite and a development secret key). Before public deployment, set `DEBUG=False`, configure `ALLOWED_HOSTS`, use a private environment-based secret key, HTTPS and a production database.
