from django.db.models.deletion import ProtectedError
from rest_framework import generics, status
from rest_framework.response import Response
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

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {"detail": "This student has attendance, fee, or exam records and cannot be deleted. Mark the student inactive instead."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
