# Green Life Clinic — Model Class Diagram

```mermaid
classDiagram
    class User {
        +username
        +email
        +password
        +is_active
        +is_staff
    }
    class Department {
        +name
        +floor
    }
    class Doctor {
        +name
        +department
        +specialization
        +joining_date
        +consultation_fee
        +is_available
    }
    class PatientProfile {
        +user
        +phone
        +address
    }
    class AppointmentRequest {
        +patient
        +doctor
        +appointment_date
        +problem
        +status
    }
    Department "1" --> "many" Doctor : department
    User "1" --> "0..1" PatientProfile : profile
    User "1" --> "many" AppointmentRequest : patient
    Doctor "1" --> "many" AppointmentRequest : doctor
```

The `User` class is Django's built-in user model; it is not recreated by this project.
