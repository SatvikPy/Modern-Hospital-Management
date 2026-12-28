from rest_framework import serializers

from apps.accounts.models import User
from apps.accounts.serializers import UserSerializer
from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    user = UserSerializer(read_only=True)
    consultation_fee = serializers.FloatField(allow_null=True, required=False)

    class Meta:
        model = Doctor
        fields = [
            "id",
            "user_id",
            "specialization",
            "experience",
            "qualification",
            "availability",
            "consultation_fee",
            "bio",
            "user",
            "created_at",
        ]
        read_only_fields = ["id", "user_id", "user", "created_at"]


class DoctorWriteSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        required=True,
    )
    consultation_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        allow_null=True,
        required=False,
    )

    class Meta:
        model = Doctor
        fields = [
            "user_id",
            "specialization",
            "experience",
            "qualification",
            "availability",
            "consultation_fee",
            "bio",
        ]

    def validate_user_id(self, user: User) -> User:
        if self.instance is None and Doctor.objects.filter(user=user).exists():
            raise serializers.ValidationError("Doctor profile already exists for this user.")
        return user


class DoctorUpdateSerializer(serializers.ModelSerializer):
    consultation_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        allow_null=True,
        required=False,
    )

    class Meta:
        model = Doctor
        fields = [
            "specialization",
            "experience",
            "qualification",
            "availability",
            "consultation_fee",
            "bio",
        ]
