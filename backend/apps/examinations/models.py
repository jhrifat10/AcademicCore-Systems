from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.academics.models import AcademicYear, SchoolClass, Subject
from apps.students.models import Student


class Exam(models.Model):
    class ExamType(models.TextChoices):
        CLASS_TEST = "class_test", "Class Test"
        MONTHLY = "monthly", "Monthly Examination"
        MIDTERM = "midterm", "Midterm"
        FINAL = "final", "Final Examination"
        MODEL_TEST = "model_test", "Model Test"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SCHEDULED = "scheduled", "Scheduled"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    name = models.CharField(max_length=120)
    exam_type = models.CharField(max_length=20, choices=ExamType.choices, default=ExamType.OTHER)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="exams")
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="exams")
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    results_published = models.BooleanField(default=False, help_text="When enabled, students can view results for this exam.")
    description = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="created_exams",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-start_date", "name")
        constraints = [
            models.UniqueConstraint(fields=("name", "academic_year", "school_class"), name="unique_exam_class_year"),
            models.CheckConstraint(condition=Q(end_date__gte=models.F("start_date")), name="exam_valid_dates"),
        ]
        indexes = [models.Index(fields=("academic_year", "school_class", "status"), name="exam_class_status_idx")]

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "Exam end date cannot be before its start date."})
        if self.academic_year_id and self.start_date and self.end_date:
            if self.start_date < self.academic_year.start_date or self.end_date > self.academic_year.end_date:
                raise ValidationError("Exam dates must fall within the selected academic year.")

    def __str__(self):
        return f"{self.name} - {self.school_class} ({self.academic_year})"


class ExamSubject(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="exam_subjects")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="exam_subjects")
    exam_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    room = models.CharField(max_length=50, blank=True)
    max_marks = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal("100.00"))
    pass_marks = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal("33.00"))

    class Meta:
        ordering = ("exam_date", "start_time", "subject__name")
        constraints = [
            models.UniqueConstraint(fields=("exam", "subject"), name="unique_exam_subject"),
            models.CheckConstraint(condition=Q(max_marks__gt=0), name="exam_subject_max_positive"),
            models.CheckConstraint(condition=Q(pass_marks__gte=0), name="exam_subject_pass_nonnegative"),
            models.CheckConstraint(condition=Q(pass_marks__lte=models.F("max_marks")), name="exam_subject_pass_lte_max"),
        ]

    def clean(self):
        super().clean()
        if self.exam_id and self.exam_date:
            if not self.exam.start_date <= self.exam_date <= self.exam.end_date:
                raise ValidationError({"exam_date": "Subject exam date must fall within the exam schedule."})
        if self.max_marks is not None and self.pass_marks is not None and self.pass_marks > self.max_marks:
            raise ValidationError({"pass_marks": "Pass marks cannot exceed maximum marks."})
        if self.exam_id and self.subject_id and self.subject.classes.exists():
            if not self.subject.classes.filter(pk=self.exam.school_class_id).exists():
                raise ValidationError({"subject": "This subject is not assigned to the exam's class."})

    def __str__(self):
        return f"{self.exam.name} - {self.subject.name}"


class ExamResult(models.Model):
    exam_subject = models.ForeignKey(ExamSubject, on_delete=models.CASCADE, related_name="results")
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="exam_results")
    marks_obtained = models.DecimalField(max_digits=7, decimal_places=2)
    remarks = models.CharField(max_length=300, blank=True)
    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="entered_exam_results",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("student__admission_number",)
        constraints = [
            models.UniqueConstraint(fields=("exam_subject", "student"), name="unique_exam_result_student"),
            models.CheckConstraint(condition=Q(marks_obtained__gte=0), name="exam_result_marks_nonnegative"),
        ]
        indexes = [models.Index(fields=("student", "exam_subject"), name="exam_result_student_subj_idx")]

    def clean(self):
        super().clean()
        if self.student_id and self.student.status != Student.Status.ACTIVE:
            raise ValidationError({"student": "Results can only be entered for active students."})
        if self.exam_subject_id and self.marks_obtained is not None:
            if self.marks_obtained > self.exam_subject.max_marks:
                raise ValidationError({"marks_obtained": "Obtained marks cannot exceed maximum marks."})

    @property
    def percentage(self):
        if not self.exam_subject.max_marks:
            return Decimal("0.00")
        return (self.marks_obtained / self.exam_subject.max_marks) * Decimal("100")

    @property
    def grade(self):
        score = self.percentage
        if score >= 80:
            return "A+"
        if score >= 70:
            return "A"
        if score >= 60:
            return "A-"
        if score >= 50:
            return "B"
        if score >= 40:
            return "C"
        if score >= 33:
            return "D"
        return "F"

    @property
    def grade_point(self):
        return {
            "A+": Decimal("5.00"), "A": Decimal("4.00"), "A-": Decimal("3.50"),
            "B": Decimal("3.00"), "C": Decimal("2.00"), "D": Decimal("1.00"),
            "F": Decimal("0.00"),
        }[self.grade]

    @property
    def is_passed(self):
        return self.marks_obtained >= self.exam_subject.pass_marks

    def __str__(self):
        return f"{self.student} - {self.exam_subject}: {self.marks_obtained}"
