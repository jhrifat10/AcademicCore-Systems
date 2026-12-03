from django.urls import path
from .views import StudentDetailView, StudentListCreateView
from .enrollment_views import StudentEnrollmentDetailView, StudentEnrollmentListCreateView
app_name = "students"
urlpatterns = [
    path("", StudentListCreateView.as_view(), name="student-list"),
    path("<int:pk>/", StudentDetailView.as_view(), name="student-detail"),
    path("enrollments/", StudentEnrollmentListCreateView.as_view(), name="student-enrollment-list"),
    path("enrollments/<int:pk>/", StudentEnrollmentDetailView.as_view(), name="student-enrollment-detail"),
]
