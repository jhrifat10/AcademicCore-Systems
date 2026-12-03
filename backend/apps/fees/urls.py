from django.urls import path

from .views import (
    FeeStructureListCreateView, FeeStructureDetailView,
    FeeInvoiceListCreateView, FeeInvoiceDetailView,
    FeePaymentListCreateView, FeePaymentDetailView, FeeReportView, FeeStudentLookupView,
)

urlpatterns = [
    path("students/", FeeStudentLookupView.as_view(), name="fee-student-lookup"),
    path("structures/", FeeStructureListCreateView.as_view(), name="fee-structure-list"),
    path("structures/<int:pk>/", FeeStructureDetailView.as_view(), name="fee-structure-detail"),
    path("invoices/", FeeInvoiceListCreateView.as_view(), name="fee-invoice-list"),
    path("invoices/<int:pk>/", FeeInvoiceDetailView.as_view(), name="fee-invoice-detail"),
    path("payments/", FeePaymentListCreateView.as_view(), name="fee-payment-list"),
    path("payments/<int:pk>/", FeePaymentDetailView.as_view(), name="fee-payment-detail"),
    path("reports/summary/", FeeReportView.as_view(), name="fee-report-summary"),
]
