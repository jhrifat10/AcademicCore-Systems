from rest_framework import serializers
from apps.accounts.models import User
from .models import Teacher

class TeacherSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True, default="")
    class Meta:
        model = Teacher
        fields = ("id", "user", "user_email", "full_name", "employee_id", "designation", "qualification", "phone", "hire_date", "employment_status", "address", "created_at", "updated_at")
        read_only_fields = ("id", "user_email", "full_name", "created_at", "updated_at")
        extra_kwargs = {"user": {"required": False, "allow_null": True}}
    def validate_user(self, user):
        if user is None:
            return user
        if not user.is_active:
            raise serializers.ValidationError("The linked user account is inactive.")
        if not user.is_superuser and user.role != User.Role.TEACHER:
            raise serializers.ValidationError("The linked account must have the Teacher role.")
        return user
