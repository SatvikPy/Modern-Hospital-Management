from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import User


class IsAdmin(BasePermission):
    """Allow access only to authenticated ADMIN users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsDoctor(BasePermission):
    """Allow access only to authenticated DOCTOR users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.DOCTOR
        )


class IsDoctorOrAdmin(BasePermission):
    """Allow access only to authenticated DOCTOR or ADMIN users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.DOCTOR, User.Role.ADMIN)
        )


class IsAdminOrReadOnly(BasePermission):
    """Allow public read access, but restrict writes to ADMIN users."""

    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsPatientOwnerOrStaff(BasePermission):
    """Patients can only access/edit their own profile; doctors can read; admins can manage."""

    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.DOCTOR:
            return request.method in SAFE_METHODS
        return obj.user_id == user.id


class IsDoctorOwnerOrAdmin(BasePermission):
    """Doctors can update their own profile; admins can manage all."""

    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.DOCTOR, User.Role.ADMIN)
        )

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        return user.role == User.Role.DOCTOR and obj.user_id == user.id


class IsAppointmentParticipantOrAdmin(BasePermission):
    """Allow access only to the appointment's patient, doctor, or an admin."""

    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.DOCTOR:
            return obj.doctor.user_id == user.id
        if user.role == User.Role.PATIENT:
            return obj.patient.user_id == user.id
        return False


class IsPrescriptionParticipantOrAdmin(BasePermission):
    """Patients can read own prescriptions; doctors manage own; admins manage all."""

    def has_permission(self, request, view) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role in (User.Role.DOCTOR, User.Role.ADMIN):
            return True
        return request.user.role == User.Role.PATIENT and request.method in SAFE_METHODS

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.DOCTOR:
            return obj.appointment.doctor.user_id == user.id
        if user.role == User.Role.PATIENT:
            return request.method in SAFE_METHODS and obj.appointment.patient.user_id == user.id
        return False


class IsMedicalReportAccessible(BasePermission):
    """Patients own their reports; doctors can view reports of patients they treat; admins manage all."""

    def has_permission(self, request, view) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == User.Role.DOCTOR:
            return request.method in SAFE_METHODS
        return True

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.PATIENT:
            return obj.patient.user_id == user.id
        if user.role == User.Role.DOCTOR and request.method in SAFE_METHODS:
            return obj.patient.appointments.filter(doctor__user_id=user.id).exists()
        return False


class IsBillOwnerOrAdmin(BasePermission):
    """Patients can only read their own bills; admins can create/update/read all bills."""

    def has_permission(self, request, view) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == User.Role.ADMIN:
            return True
        if request.user.role == User.Role.PATIENT and request.method in SAFE_METHODS:
            return True
        return False

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        return (
            user.role == User.Role.PATIENT
            and request.method in SAFE_METHODS
            and obj.patient.user_id == user.id
        )
