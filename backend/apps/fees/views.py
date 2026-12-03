from datetime import date
from decimal import Decimal

from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.students.models import Student
from .models import FeeStructure, FeeInvoice, FeePayment
from .permissions import FeeStructurePermission, InvoicePermission, PaymentPermission, STAFF_ROLES
from .serializers import FeeStructureSerializer, FeeInvoiceSerializer, FeePaymentSerializer


class FeeStudentLookupView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        if not (request.user.is_superuser or request.user.role in STAFF_ROLES):
            return Response({"detail": "Only fee staff can search students for invoicing."}, status=403)
        students = Student.objects.filter(status=Student.Status.ACTIVE).select_related("user").order_by("admission_number")
        return Response([
            {
                "id": student.id,
                "student_name": student.student_name or (student.user.full_name if student.user else ""),
                "admission_number": student.admission_number,
                "email": student.user.email if student.user else "",
            }
            for student in students
        ])


class FeeStructureListCreateView(generics.ListCreateAPIView):
    serializer_class = FeeStructureSerializer
    permission_classes = (FeeStructurePermission,)

    def get_queryset(self):
        queryset = FeeStructure.objects.select_related("school_class", "academic_year")
        user = self.request.user
        if user.role == User.Role.STUDENT:
            queryset = queryset.filter(is_active=True)
        for param in ("school_class", "academic_year", "fee_type"):
            value = self.request.query_params.get(param)
            if value:
                queryset = queryset.filter(**{param: value})
        return queryset


class FeeStructureDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = FeeStructureSerializer
    permission_classes = (FeeStructurePermission,)
    queryset = FeeStructure.objects.select_related("school_class", "academic_year")


class FeeInvoiceListCreateView(generics.ListCreateAPIView):
    serializer_class = FeeInvoiceSerializer
    permission_classes = (InvoicePermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = FeeInvoice.objects.select_related(
            "student__user", "fee_structure__school_class", "fee_structure__academic_year", "created_by",
        ).prefetch_related("payments")
        if not (user.is_superuser or user.role in STAFF_ROLES):
            student = getattr(user, "student_record", None)
            queryset = queryset.filter(student=student) if student else queryset.none()
        for param in ("student", "billing_month", "fee_structure"):
            value = self.request.query_params.get(param)
            if value and (param != "student" or user.is_superuser or user.role in STAFF_ROLES):
                queryset = queryset.filter(**{param: value})
        status = self.request.query_params.get("status")
        if status in ("paid", "partial", "overdue", "unpaid"):
            ids = [invoice.id for invoice in queryset if invoice.status == status]
            queryset = queryset.filter(id__in=ids)
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class FeeInvoiceDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = FeeInvoiceSerializer
    permission_classes = (InvoicePermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = FeeInvoice.objects.select_related(
            "student__user", "fee_structure__school_class", "fee_structure__academic_year", "created_by",
        ).prefetch_related("payments")
        if user.is_superuser or user.role in STAFF_ROLES:
            return queryset
        student = getattr(user, "student_record", None)
        return queryset.filter(student=student) if student else queryset.none()


class FeePaymentListCreateView(generics.ListCreateAPIView):
    serializer_class = FeePaymentSerializer
    permission_classes = (PaymentPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = FeePayment.objects.select_related(
            "invoice__student__user", "invoice__fee_structure", "received_by",
        )
        if not (user.is_superuser or user.role in STAFF_ROLES):
            student = getattr(user, "student_record", None)
            queryset = queryset.filter(invoice__student=student) if student else queryset.none()
        invoice_id = self.request.query_params.get("invoice")
        if invoice_id:
            queryset = queryset.filter(invoice_id=invoice_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(received_by=self.request.user)


class FeePaymentDetailView(generics.RetrieveAPIView):
    serializer_class = FeePaymentSerializer
    permission_classes = (PaymentPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = FeePayment.objects.select_related("invoice__student__user", "invoice__fee_structure", "received_by")
        if user.is_superuser or user.role in STAFF_ROLES:
            return queryset
        student = getattr(user, "student_record", None)
        return queryset.filter(invoice__student=student) if student else queryset.none()


class FeeReportView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        user = request.user
        if not (user.is_superuser or user.role in STAFF_ROLES):
            return Response({"detail": "Only administrators and accountants can view fee reports."}, status=403)

        start_value = request.query_params.get("start_date")
        end_value = request.query_params.get("end_date")
        start_date = parse_date(start_value) if start_value else date(timezone.localdate().year, 1, 1)
        end_date = parse_date(end_value) if end_value else timezone.localdate()
        if not start_date or not end_date or start_date > end_date:
            return Response({"detail": "Provide a valid date range using start_date and end_date (YYYY-MM-DD)."}, status=400)

        payments = FeePayment.objects.filter(paid_at__date__gte=start_date, paid_at__date__lte=end_date)
        invoices = FeeInvoice.objects.filter(billing_month__gte=date(start_date.year, start_date.month, 1),
                                              billing_month__lte=date(end_date.year, end_date.month, 1))
        collected = payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        invoiced = invoices.aggregate(total=Sum("amount_due"))["total"] or Decimal("0.00")
        outstanding = sum((invoice.balance_due for invoice in invoices.prefetch_related("payments")), Decimal("0.00"))
        monthly = list(
            payments.annotate(month=TruncMonth("paid_at"))
            .values("month").annotate(total=Sum("amount"), payment_count=Count("id"))
            .order_by("month")
        )
        return Response({
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_invoiced": invoiced,
            "total_collected": collected,
            "total_outstanding": outstanding,
            "payment_count": payments.count(),
            "monthly_collection": [
                {"month": item["month"].date().isoformat(), "total": item["total"], "payment_count": item["payment_count"]}
                for item in monthly
            ],
        })
