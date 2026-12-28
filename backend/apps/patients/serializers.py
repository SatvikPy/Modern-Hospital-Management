from rest_framework import serializers

from apps.accounts.models import User
from apps.accounts.serializers import UserSerializer
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    user = UserSerializer(read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id",
            "user_id",
            "age",
            "gender",
            "blood_group",
            "address",
            "medical_history",
            "emergency_contact",
            "user",
            "created_at",
        ]
        read_only_fields = ["id", "user_id", "user", "created_at"]


class PatientWriteSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        required=False,
    )

    class Meta:
        model = Patient
        fields = [
            "user_id",
            "age",
            "gender",
            "blood_group",
            "address",
            "medical_history",
            "emergency_contact",
        ]

    def validate_user_id(self, user: User) -> User:
        if self.instance is None and Patient.objects.filter(user=user).exists():
            raise serializers.ValidationError("Patient profile already exists for this user.")
        return user
