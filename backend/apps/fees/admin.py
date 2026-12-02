from django.contrib import admin

from .models import FeeStructure, FeeInvoice, FeePayment


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("title", "fee_type", "school_class", "academic_year", "amount", "due_day", "is_active")
    list_filter = ("fee_type", "academic_year", "school_class", "is_active")
    search_fields = ("title", "school_class__name", "academic_year__name")
    list_select_related = ("school_class", "academic_year")


@admin.register(FeeInvoice)
class FeeInvoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "fee_structure", "billing_month", "amount_due", "due_date", "payment_status")
    list_filter = ("billing_month", "due_date", "fee_structure__fee_type", "fee_structure__school_class")
    search_fields = ("student__admission_number", "student__user__email", "fee_structure__title")
    date_hierarchy = "billing_month"
    list_select_related = ("student", "fee_structure")

    @admin.display(description="Payment status")
    def payment_status(self, obj):
        return obj.status


@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ("receipt_number", "invoice", "amount", "payment_method", "paid_at", "received_by")
    list_filter = ("payment_method", "paid_at")
    search_fields = ("receipt_number", "transaction_reference", "invoice__student__admission_number")
    readonly_fields = ("receipt_number", "created_at")
    date_hierarchy = "paid_at"
