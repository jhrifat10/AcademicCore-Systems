from django.urls import path

from .views import AttendanceDetailView, AttendanceListCreateView, AttendanceReportView

app_name = "attendance"
urlpatterns = [
    path("report/", AttendanceReportView.as_view(), name="attendance-report"),
    path("", AttendanceListCreateView.as_view(), name="attendance-list-create"),
    path("<int:pk>/", AttendanceDetailView.as_view(), name="attendance-detail"),
]
