from django.urls import path

from .views import (
    ExamListCreateView, ExamDetailView,
    ExamSubjectListCreateView, ExamSubjectDetailView,
    ExamResultListCreateView, ExamResultDetailView, ExamReportView, ExamResultStudentLookupView,
)

urlpatterns = [
    path("students/", ExamResultStudentLookupView.as_view(), name="exam-result-student-lookup"),
    path("", ExamListCreateView.as_view(), name="exam-list"),
    path("<int:pk>/", ExamDetailView.as_view(), name="exam-detail"),
    path("<int:exam_id>/report/", ExamReportView.as_view(), name="exam-report"),
    path("subjects/", ExamSubjectListCreateView.as_view(), name="exam-subject-list"),
    path("subjects/<int:pk>/", ExamSubjectDetailView.as_view(), name="exam-subject-detail"),
    path("results/", ExamResultListCreateView.as_view(), name="exam-result-list"),
    path("results/<int:pk>/", ExamResultDetailView.as_view(), name="exam-result-detail"),
]
