from .models import AppointmentRequest


class AppointmentRequestDAO:
    """Data Access Object: keeps appointment database operations in one class."""
    @staticmethod
    def create(*, patient, doctor, appointment_date, problem):
        return AppointmentRequest.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=appointment_date,
            problem=problem,
        )

    @staticmethod
    def get_by_id(appointment_id):
        return AppointmentRequest.objects.select_related("patient", "doctor", "doctor__department").get(pk=appointment_id)

    @staticmethod
    def list_for_patient(patient):
        return AppointmentRequest.objects.filter(patient=patient).select_related("doctor", "doctor__department")

    @staticmethod
    def list_all():
        return AppointmentRequest.objects.select_related("patient", "doctor", "doctor__department")

    @staticmethod
    def update(appointment, **changes):
        allowed = {"doctor", "appointment_date", "problem", "status"}
        for key, value in changes.items():
            if key in allowed:
                setattr(appointment, key, value)
        appointment.save()
        return appointment

    @staticmethod
    def delete(appointment):
        appointment.delete()
