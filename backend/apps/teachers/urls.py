from django.urls import path
from .views import TeacherDetailView, TeacherListCreateView
app_name = "teachers"
urlpatterns = [
    path("", TeacherListCreateView.as_view(), name="teacher-list"),
    path("<int:pk>/", TeacherDetailView.as_view(), name="teacher-detail"),
]
