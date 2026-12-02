from django.urls import path
from .views import StudentDetailView, StudentListCreateView
app_name = "students"
urlpatterns = [
    path("", StudentListCreateView.as_view(), name="student-list"),
    path("<int:pk>/", StudentDetailView.as_view(), name="student-detail"),
]
