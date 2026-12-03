from django.conf import settings
from django.db import models
from django.utils import timezone

class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        GRADUATED = "graduated", "Graduated"
        TRANSFERRED = "transferred", "Transferred"
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="student_record")
    student_name = models.CharField(max_length=150, blank=True)
    admission_number = models.CharField(max_length=30, unique=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, blank=True)
    guardian_name = models.CharField(max_length=150, blank=True)
    guardian_phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    admission_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ("admission_number",)
        indexes = [models.Index(fields=("status",), name="student_status_idx")]
    def __str__(self):
        if self.user:
            return f"{self.admission_number} - {self.student_name or self.user.full_name or self.user.email}"
        return f"{self.admission_number} - {self.student_name}" if self.student_name else self.admission_number


class StudentEnrollment(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        TRANSFERRED = "transferred", "Transferred"

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    academic_year = models.ForeignKey("academics.AcademicYear", on_delete=models.PROTECT, related_name="student_enrollments")
    section = models.ForeignKey("academics.Section", on_delete=models.PROTECT, related_name="student_enrollments")
    roll_number = models.PositiveSmallIntegerField()
    enrollment_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ("section__school_class__display_order", "section__name", "roll_number")
        constraints = [
            models.UniqueConstraint(fields=("student", "academic_year"), name="unique_student_academic_year_enrollment"),
            models.UniqueConstraint(fields=("section", "roll_number"), name="unique_section_roll_number"),
            models.CheckConstraint(condition=models.Q(roll_number__gt=0), name="enrollment_roll_positive"),
        ]
        indexes = [models.Index(fields=("academic_year", "section", "status"), name="enrollment_year_section_idx")]

    def clean(self):
        super().clean()
        from django.core.exceptions import ValidationError
        if self.section_id and self.academic_year_id and self.section.academic_year_id != self.academic_year_id:
            raise ValidationError({"academic_year": "Academic year must match the selected section."})
        if self.student_id and self.student.status != Student.Status.ACTIVE:
            raise ValidationError({"student": "Only active students can be enrolled."})
        if self.enrollment_date and self.academic_year_id:
            if not self.academic_year.start_date <= self.enrollment_date <= self.academic_year.end_date:
                raise ValidationError({"enrollment_date": "Enrollment date must fall within the academic year."})

    def __str__(self):
        return f"{self.student} - {self.section} (Roll {self.roll_number})"
