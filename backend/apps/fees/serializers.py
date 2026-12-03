from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.accounts.models import User
from apps.students.models import Student
from .models import FeeStructure, FeeInvoice, FeePayment


class FeeStructureSerializer(serializers.ModelSerializer):
    school_class_name = serializers.CharField(source="school_class.name", read_only=True)
    academic_year_name = serializers.CharField(source="academic_year.name", read_only=True)

    class Meta:
        model = FeeStructure
        fields = (
            "id", "title", "fee_type", "school_class", "school_class_name",
            "academic_year", "academic_year_name", "amount", "due_day",
            "description", "is_active", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        fee_type = attrs.get("fee_type", getattr(self.instance, "fee_type", FeeStructure.FeeType.MONTHLY))
        due_day = attrs.get("due_day", getattr(self.instance, "due_day", None))
        amount = attrs.get("amount", getattr(self.instance, "amount", None))
        if amount is not None and amount <= Decimal("0.00"):
            raise serializers.ValidationError({"amount": "Fee amount must be greater than zero."})
        if fee_type == FeeStructure.FeeType.MONTHLY and due_day is None:
            raise serializers.ValidationError({"due_day": "A due day is required for monthly fees."})
        if fee_type == FeeStructure.FeeType.MONTHLY and due_day is not None and not 1 <= due_day <= 28:
            raise serializers.ValidationError({"due_day": "Due day must be between 1 and 28."})
        if fee_type != FeeStructure.FeeType.MONTHLY and due_day is not None:
            raise serializers.ValidationError({"due_day": "Due day is only used for monthly fee structures."})
        return attrs


class FeeInvoiceSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    def get_student_name(self, obj):
        return obj.student.student_name or (obj.student.user.full_name if obj.student.user else "")
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    fee_title = serializers.CharField(source="fee_structure.title", read_only=True)
    fee_type = serializers.CharField(source="fee_structure.fee_type", read_only=True)
    amount_due = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    total_paid = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    balance_due = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    status = serializers.CharField(read_only=True)

    class Meta:
        model = FeeInvoice
        fields = (
            "id", "student", "student_name", "admission_number", "fee_structure",
            "fee_title", "fee_type", "billing_month", "amount_due", "total_paid",
            "balance_due", "due_date", "status", "notes", "created_by", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate(self, attrs):
        student = attrs.get("student", getattr(self.instance, "student", None))
        fee_structure = attrs.get("fee_structure", getattr(self.instance, "fee_structure", None))
        billing_month = attrs.get("billing_month", getattr(self.instance, "billing_month", None))
        if self.instance and self.instance.payments.exists():
            protected_fields = ("student", "fee_structure", "billing_month", "amount_due")
            if any(field in attrs and attrs[field] != getattr(self.instance, field) for field in protected_fields):
                raise serializers.ValidationError("Invoice financial details cannot be changed after a payment has been recorded.")
        amount_due = attrs.get("amount_due", getattr(self.instance, "amount_due", None))
        if amount_due is not None and amount_due <= Decimal("0.00"):
            raise serializers.ValidationError({"amount_due": "Invoice amount must be greater than zero."})
        if student and student.status != Student.Status.ACTIVE:
            raise serializers.ValidationError({"student": "Invoices can only be generated for active students."})
        if billing_month and billing_month.day != 1:
            raise serializers.ValidationError({"billing_month": "Use the first day of the billing month, e.g. 2026-12-01."})
        if fee_structure and billing_month:
            year = fee_structure.academic_year
            if not year.start_date <= billing_month <= year.end_date:
                raise serializers.ValidationError({"billing_month": "Billing month must fall within the fee structure's academic year."})
        return attrs

    def create(self, validated_data):
        validated_data.setdefault("amount_due", validated_data["fee_structure"].amount)
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class FeePaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    transaction_reference = serializers.CharField(
        required=False, allow_null=True, allow_blank=True,
        validators=[UniqueValidator(queryset=FeePayment.objects.all())],
    )

    def validate_transaction_reference(self, value):
        return (value.strip() or None) if value is not None else None

    def get_student_name(self, obj):
        student = obj.invoice.student
        return student.student_name or (student.user.full_name if student.user else "")
    admission_number = serializers.CharField(source="invoice.student.admission_number", read_only=True)
    invoice_balance = serializers.DecimalField(source="invoice.balance_due", max_digits=10, decimal_places=2, read_only=True)
    received_by_email = serializers.EmailField(source="received_by.email", read_only=True, default="")

    class Meta:
        model = FeePayment
        fields = (
            "id", "invoice", "student_name", "admission_number", "receipt_number",
            "amount", "payment_method", "transaction_reference", "notes",
            "received_by", "received_by_email", "paid_at", "invoice_balance", "created_at",
        )
        read_only_fields = ("id", "receipt_number", "received_by", "received_by_email", "paid_at", "created_at")

    def validate(self, attrs):
        invoice = attrs["invoice"]
        amount = attrs["amount"]
        if amount <= Decimal("0.00"):
            raise serializers.ValidationError({"amount": "Payment amount must be greater than zero."})
        if invoice.status == "paid":
            raise serializers.ValidationError({"invoice": "This invoice has already been paid in full."})
        if amount > invoice.balance_due:
            raise serializers.ValidationError({"amount": f"Payment exceeds the outstanding balance of {invoice.balance_due}."})
        if self.context["request"].user.role == User.Role.STUDENT:
            raise serializers.ValidationError({"detail": "Students cannot submit payments through this endpoint."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        # Lock the invoice row to prevent concurrent payments from exceeding its balance.
        invoice = FeeInvoice.objects.select_for_update().get(pk=validated_data["invoice"].pk)
        paid = invoice.payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        balance = invoice.amount_due - paid
        amount = validated_data["amount"]
        if amount > balance:
            raise serializers.ValidationError({"amount": f"Payment exceeds the outstanding balance of {balance}."})
        if balance <= 0:
            raise serializers.ValidationError({"invoice": "This invoice has already been paid in full."})
        validated_data["invoice"] = invoice
        validated_data["received_by"] = self.context["request"].user
        return super().create(validated_data)
