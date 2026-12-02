import django.db.models.deletion
import django.utils.timezone
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("academics", "0001_initial"),
        ("students", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="FeeStructure",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120)),
                ("fee_type", models.CharField(choices=[("monthly", "Monthly Tuition"), ("admission", "Admission"), ("exam", "Examination"), ("transport", "Transport"), ("other", "Other")], default="monthly", max_length=20)),
                ("amount", models.DecimalField(decimal_places=2, max_digits=10)),
                ("due_day", models.PositiveSmallIntegerField(blank=True, help_text="Day of month for monthly fees (1-28).", null=True)),
                ("description", models.CharField(blank=True, max_length=500)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("academic_year", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="fee_structures", to="academics.academicyear")),
                ("school_class", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="fee_structures", to="academics.schoolclass")),
            ],
            options={"ordering": ("school_class__display_order", "fee_type", "title")},
        ),
        migrations.CreateModel(
            name="FeeInvoice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("billing_month", models.DateField(help_text="Use the first day of the billing month.")),
                ("amount_due", models.DecimalField(decimal_places=2, max_digits=10)),
                ("due_date", models.DateField()),
                ("notes", models.CharField(blank=True, max_length=500)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_fee_invoices", to=settings.AUTH_USER_MODEL)),
                ("fee_structure", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="invoices", to="fees.feestructure")),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="fee_invoices", to="students.student")),
            ],
            options={"ordering": ("-billing_month", "student__admission_number")},
        ),
        migrations.CreateModel(
            name="FeePayment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("receipt_number", models.CharField(editable=False, max_length=32, unique=True)),
                ("amount", models.DecimalField(decimal_places=2, max_digits=10)),
                ("payment_method", models.CharField(choices=[("cash", "Cash"), ("bank", "Bank Transfer"), ("mobile_banking", "Mobile Banking"), ("card", "Card"), ("other", "Other")], default="cash", max_length=20)),
                ("transaction_reference", models.CharField(blank=True, max_length=100, null=True, unique=True)),
                ("notes", models.CharField(blank=True, max_length=500)),
                ("paid_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("invoice", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="payments", to="fees.feeinvoice")),
                ("received_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="received_fee_payments", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("-paid_at", "-id")},
        ),
        migrations.AddConstraint(model_name="feestructure", constraint=models.UniqueConstraint(fields=("title", "school_class", "academic_year"), name="unique_fee_structure_class_year")),
        migrations.AddConstraint(model_name="feestructure", constraint=models.CheckConstraint(condition=models.Q(("amount__gt", Decimal("0"))), name="fee_structure_amount_positive")),
        migrations.AddConstraint(model_name="feestructure", constraint=models.CheckConstraint(condition=models.Q(("due_day__isnull", True), ("due_day__gte", 1), ("due_day__lte", 28), _connector="OR"), name="fee_structure_due_day_valid")),
        migrations.AddIndex(model_name="feestructure", index=models.Index(fields=["school_class", "academic_year", "is_active"], name="fee_structure_lookup_idx")),
        migrations.AddConstraint(model_name="feeinvoice", constraint=models.UniqueConstraint(fields=("student", "fee_structure", "billing_month"), name="unique_student_fee_month")),
        migrations.AddConstraint(model_name="feeinvoice", constraint=models.CheckConstraint(condition=models.Q(("amount_due__gt", Decimal("0"))), name="fee_invoice_amount_positive")),
        migrations.AddIndex(model_name="feeinvoice", index=models.Index(fields=["billing_month", "due_date"], name="fee_invoice_month_due_idx")),
        migrations.AddIndex(model_name="feeinvoice", index=models.Index(fields=["student", "billing_month"], name="fee_invoice_student_month_idx")),
        migrations.AddConstraint(model_name="feepayment", constraint=models.CheckConstraint(condition=models.Q(("amount__gt", Decimal("0"))), name="fee_payment_amount_positive")),
        migrations.AddIndex(model_name="feepayment", index=models.Index(fields=["paid_at"], name="fee_payment_paid_at_idx")),
    ]
