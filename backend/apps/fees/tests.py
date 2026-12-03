from datetime import date
from decimal import Decimal

from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.academics.models import AcademicYear, SchoolClass
from apps.students.models import Student
from .models import FeeStructure, FeeInvoice, FeePayment


class FeeManagementApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="fee-admin@example.com", password="StrongPass123!", role=User.Role.ADMIN,
        )
        self.accountant = User.objects.create_user(
            email="accountant@example.com", password="StrongPass123!", role=User.Role.ACCOUNTANT,
        )
        self.student_user = User.objects.create_user(
            email="fee-student@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        self.other_student_user = User.objects.create_user(
            email="other-fee-student@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        self.student = Student.objects.create(user=self.student_user, admission_number="F-001")
        self.other_student = Student.objects.create(user=self.other_student_user, admission_number="F-002")
        self.year = AcademicYear.objects.create(
            name="2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31), is_current=True,
        )
        self.school_class = SchoolClass.objects.create(name="Fee Class One", code="fee-class-one")
        self.structure = FeeStructure.objects.create(
            title="Monthly Tuition", fee_type=FeeStructure.FeeType.MONTHLY,
            school_class=self.school_class, academic_year=self.year,
            amount=Decimal("1500.00"), due_day=10,
        )
        self.invoice = FeeInvoice.objects.create(
            student=self.student, fee_structure=self.structure,
            billing_month=date(2026, 12, 1), amount_due=Decimal("1500.00"),
            due_date=date(2026, 12, 10), created_by=self.admin,
        )

    def test_accountant_can_create_fee_structure(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/structures/", {
            "title": "Exam Fee", "fee_type": "exam", "school_class": self.school_class.id,
            "academic_year": self.year.id, "amount": "500.00", "due_day": None,
        }, format="json")
        self.assertEqual(response.status_code, 201)

    def test_teacher_can_read_but_not_create_fee_structure(self):
        teacher = User.objects.create_user(email="fee-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER)
        self.client.force_authenticate(teacher)
        self.assertEqual(self.client.get("/api/fees/structures/").status_code, 200)
        self.assertEqual(self.client.post("/api/fees/structures/", {}, format="json").status_code, 403)

    def test_student_sees_only_active_fee_structures(self):
        FeeStructure.objects.create(
            title="Archived Fee", fee_type="other", school_class=self.school_class,
            academic_year=self.year, amount=Decimal("100.00"), is_active=False,
        )
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/fees/structures/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

    def test_accountant_can_generate_invoice(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/invoices/", {
            "student": self.other_student.id, "fee_structure": self.structure.id,
            "billing_month": "2026-12-01", "due_date": "2026-12-10",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["amount_due"], "1500.00")

    def test_duplicate_student_month_invoice_is_rejected(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/fees/invoices/", {
            "student": self.student.id, "fee_structure": self.structure.id,
            "billing_month": "2026-12-01", "due_date": "2026-12-10",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_student_can_only_read_own_invoice(self):
        FeeInvoice.objects.create(
            student=self.other_student, fee_structure=self.structure,
            billing_month=date(2026, 11, 1), amount_due=Decimal("1500.00"),
            due_date=date(2026, 11, 10),
        )
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/fees/invoices/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["student"], self.student.id)

    def test_student_cannot_create_invoice(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.post("/api/fees/invoices/", {}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_accountant_can_record_partial_payment(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/payments/", {
            "invoice": self.invoice.id, "amount": "500.00", "payment_method": "cash",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.status, "partial")
        self.assertEqual(self.invoice.balance_due, Decimal("1000.00"))

    def test_payment_cannot_exceed_invoice_balance(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/payments/", {
            "invoice": self.invoice.id, "amount": "1600.00", "payment_method": "cash",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(FeePayment.objects.count(), 0)

    def test_student_cannot_record_payment(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.post("/api/fees/payments/", {
            "invoice": self.invoice.id, "amount": "100.00",
        }, format="json")
        self.assertEqual(response.status_code, 403)

    def test_student_can_only_view_own_payment_history(self):
        FeePayment.objects.create(invoice=self.invoice, amount=Decimal("250.00"), received_by=self.accountant)
        other_invoice = FeeInvoice.objects.create(
            student=self.other_student, fee_structure=self.structure,
            billing_month=date(2026, 11, 1), amount_due=Decimal("1500.00"),
            due_date=date(2026, 11, 10),
        )
        FeePayment.objects.create(invoice=other_invoice, amount=Decimal("100.00"), received_by=self.accountant)
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/fees/payments/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

    def test_payment_records_are_read_only_after_creation(self):
        payment = FeePayment.objects.create(invoice=self.invoice, amount=Decimal("100.00"))
        self.client.force_authenticate(self.accountant)
        self.assertEqual(self.client.patch(f"/api/fees/payments/{payment.id}/", {"amount": "50.00"}, format="json").status_code, 405)

    def test_student_cannot_view_fee_reports(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/fees/reports/summary/?start_date=2026-12-01&end_date=2026-12-31")
        self.assertEqual(response.status_code, 403)

    def test_accountant_can_view_fee_reports(self):
        FeePayment.objects.create(invoice=self.invoice, amount=Decimal("500.00"), received_by=self.accountant)
        self.client.force_authenticate(self.accountant)
        response = self.client.get("/api/fees/reports/summary/?start_date=2026-12-01&end_date=2026-12-31")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_collected"], Decimal("500.00"))
        self.assertEqual(response.data["total_outstanding"], Decimal("1000.00"))

    def test_accountant_can_search_active_students_for_invoicing(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.get("/api/fees/students/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["id"], self.student.id)
        self.assertEqual(response.data[0]["admission_number"], "F-001")

    def test_student_cannot_use_fee_staff_student_lookup(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/fees/students/")
        self.assertEqual(response.status_code, 403)

    def test_empty_transaction_reference_is_normalized_to_null(self):
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/payments/", {
            "invoice": self.invoice.id,
            "amount": "100.00",
            "payment_method": "mobile_banking",
            "transaction_reference": "",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        payment = FeePayment.objects.get(pk=response.data["id"])
        self.assertIsNone(payment.transaction_reference)

    def test_duplicate_transaction_reference_returns_validation_error(self):
        FeePayment.objects.create(
            invoice=self.invoice, amount=Decimal("100.00"),
            transaction_reference="TXN-UNIQUE-001",
        )
        other_invoice = FeeInvoice.objects.create(
            student=self.other_student, fee_structure=self.structure,
            billing_month=date(2026, 11, 1), amount_due=Decimal("1500.00"),
            due_date=date(2026, 11, 10),
        )
        self.client.force_authenticate(self.accountant)
        response = self.client.post("/api/fees/payments/", {
            "invoice": other_invoice.id,
            "amount": "100.00",
            "transaction_reference": "TXN-UNIQUE-001",
        }, format="json")
        self.assertEqual(response.status_code, 400)
