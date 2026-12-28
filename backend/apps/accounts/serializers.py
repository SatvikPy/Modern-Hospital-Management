from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "role",
            "phone",
            "first_name",
            "last_name",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    username = serializers.CharField(min_length=3)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "role",
            "phone",
            "first_name",
            "last_name",
        ]

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("Email already registered.")
        return normalized

    def validate_username(self, value: str) -> str:
        if User.objects.filter(username__iexact=value.strip()).exists():
            raise serializers.ValidationError("Username already taken.")
        return value.strip()

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password", "")
        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=password,
        )
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled.")
        attrs["user"] = user
        return attrs


class RefreshTokenSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()

    def validate(self, attrs):
        raw_token = attrs.get("refresh_token")
        try:
            old_refresh = RefreshToken(raw_token)
            user_id = old_refresh["user_id"]
            user = User.objects.get(pk=user_id, is_active=True)
        except (TokenError, User.DoesNotExist, KeyError):
            raise serializers.ValidationError("Invalid or expired refresh token.")

        # Blacklist rotated refresh token when blacklist app is enabled
        try:
            old_refresh.blacklist()
        except AttributeError:
            pass

        new_refresh = RefreshToken.for_user(user)
        attrs["user"] = user
        attrs["access_token"] = str(new_refresh.access_token)
        attrs["refresh_token"] = str(new_refresh)
        return attrs


class AuthResponseSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    refresh_token = serializers.CharField()
    user = UserSerializer()


class HealthStatusSerializer(serializers.Serializer):
    status = serializers.CharField()
