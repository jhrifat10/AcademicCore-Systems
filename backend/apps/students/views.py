from django.db.models.deletion import ProtectedError
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from apps.accounts.models import User
from .models import Student
from .permissions import StudentRecordPermission
from .serializers import StudentSerializer

class StudentListCreateView(generics.ListCreateAPIView):
    serializer_class = StudentSerializer
    permission_classes = (StudentRecordPermission,)
    def get_queryset(self):
        qs = Student.objects.select_related("user")
        user = self.request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.TEACHER):
            return qs
        return qs.filter(user=user)

class StudentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = StudentSerializer
    permission_classes = (StudentRecordPermission,)
    def get_queryset(self):
        qs = Student.objects.select_related("user")
        user = self.request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.TEACHER):
            return qs
        return qs.filter(user=user)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "This student has linked attendance, fee, exam, or enrollment records. Mark the student inactive instead of deleting the record."
            })
