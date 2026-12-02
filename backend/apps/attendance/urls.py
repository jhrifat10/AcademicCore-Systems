from django.urls import path

from .views import AttendanceDetailView, AttendanceListCreateView

app_name = "attendance"
urlpatterns = [
    path("", AttendanceListCreateView.as_view(), name="attendance-list-create"),
    path("<int:pk>/", AttendanceDetailView.as_view(), name="attendance-detail"),
]
