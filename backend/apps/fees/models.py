import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q, Sum
from django.utils import timezone

from apps.academics.models import AcademicYear, SchoolClass
from apps.students.models import Student


class FeeStructure(models.Model):
    class FeeType(models.TextChoices):
        MONTHLY = "monthly", "Monthly Tuition"
        ADMISSION = "admission", "Admission"
        EXAM = "exam", "Examination"
        TRANSPORT = "transport", "Transport"
        OTHER = "other", "Other"

    title = models.CharField(max_length=120)
    fee_type = models.CharField(max_length=20, choices=FeeType.choices, default=FeeType.MONTHLY)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="fee_structures")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="fee_structures")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_day = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Day of month for monthly fees (1-28).")
    description = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("school_class__display_order", "fee_type", "title")
        constraints = [
            models.UniqueConstraint(
                fields=("title", "school_class", "academic_year"),
                name="unique_fee_structure_class_year",
            ),
            models.CheckConstraint(condition=Q(amount__gt=0), name="fee_structure_amount_positive"),
            models.CheckConstraint(
                condition=Q(due_day__isnull=True) | Q(due_day__gte=1, due_day__lte=28),
                name="fee_structure_due_day_valid",
            ),
        ]
        indexes = [models.Index(fields=("school_class", "academic_year", "is_active"), name="fee_structure_lookup_idx")]

    def clean(self):
        super().clean()
        if self.fee_type == self.FeeType.MONTHLY and self.due_day is None:
            raise ValidationError({"due_day": "A due day is required for monthly fees."})

    def __str__(self):
        return f"{self.title} - {self.school_class} ({self.academic_year})"


class FeeInvoice(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="fee_invoices")
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.PROTECT, related_name="invoices")
    billing_month = models.DateField(help_text="Use the first day of the billing month.")
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    notes = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="created_fee_invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-billing_month", "student__admission_number")
        constraints = [
            models.UniqueConstraint(
                fields=("student", "fee_structure", "billing_month"),
                name="unique_student_fee_month",
            ),
            models.CheckConstraint(condition=Q(amount_due__gt=0), name="fee_invoice_amount_positive"),
        ]
        indexes = [
            models.Index(fields=("billing_month", "due_date"), name="fee_invoice_month_due_idx"),
            models.Index(fields=("student", "billing_month"), name="fee_invoice_student_month_idx"),
        ]

    def clean(self):
        super().clean()
        if self.billing_month and self.billing_month.day != 1:
            raise ValidationError({"billing_month": "Billing month must be the first day of the month."})
        if self.fee_structure_id and self.billing_month:
            year = self.fee_structure.academic_year
            if not year.start_date <= self.billing_month <= year.end_date:
                raise ValidationError({"billing_month": "Billing month must fall within the fee structure's academic year."})

    @property
    def total_paid(self):
        return self.payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    @property
    def balance_due(self):
        return max(self.amount_due - self.total_paid, Decimal("0.00"))

    @property
    def status(self):
        if self.balance_due == 0:
            return "paid"
        if self.total_paid > 0:
            return "partial"
        if self.due_date < timezone.localdate():
            return "overdue"
        return "unpaid"

    def __str__(self):
        return f"{self.student} - {self.fee_structure.title} - {self.billing_month:%Y-%m}"


class FeePayment(models.Model):
    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Cash"
        BANK = "bank", "Bank Transfer"
        MOBILE_BANKING = "mobile_banking", "Mobile Banking"
        CARD = "card", "Card"
        OTHER = "other", "Other"

    invoice = models.ForeignKey(FeeInvoice, on_delete=models.PROTECT, related_name="payments")
    receipt_number = models.CharField(max_length=32, unique=True, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    transaction_reference = models.CharField(max_length=100, null=True, blank=True, unique=True)
    notes = models.CharField(max_length=500, blank=True)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="received_fee_payments",
    )
    paid_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-paid_at", "-id")
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="fee_payment_amount_positive")]
        indexes = [models.Index(fields=("paid_at",), name="fee_payment_paid_at_idx")]

    def save(self, *args, **kwargs):
        if not self.receipt_number:
            self.receipt_number = f"AC-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.receipt_number} - {self.amount}"
