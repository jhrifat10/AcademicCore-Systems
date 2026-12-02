from rest_framework import generics
from apps.accounts.models import User
from .models import Teacher
from .permissions import TeacherRecordPermission
from .serializers import TeacherSerializer

class TeacherListCreateView(generics.ListCreateAPIView):
    serializer_class = TeacherSerializer
    permission_classes = (TeacherRecordPermission,)
    def get_queryset(self):
        qs = Teacher.objects.select_related("user")
        user = self.request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return qs
        return qs.filter(user=user)

class TeacherDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TeacherSerializer
    permission_classes = (TeacherRecordPermission,)
    def get_queryset(self):
        qs = Teacher.objects.select_related("user")
        user = self.request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return qs
        return qs.filter(user=user)
