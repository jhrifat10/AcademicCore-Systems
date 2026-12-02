from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.academics.models import Section
from apps.students.models import Student


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"
        EXCUSED = "excused", "Excused"

    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="attendance_records")
    section = models.ForeignKey(Section, on_delete=models.PROTECT, related_name="attendance_records")
    attendance_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices)
    notes = models.CharField(max_length=500, blank=True)
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="marked_attendance_records",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-attendance_date", "section", "student__admission_number")
        constraints = [
            models.UniqueConstraint(
                fields=("student", "section", "attendance_date"),
                name="unique_student_section_attendance_day",
            ),
        ]
        indexes = [
            models.Index(fields=("attendance_date", "section"), name="attendance_day_section_idx"),
            models.Index(fields=("student", "attendance_date"), name="attendance_student_day_idx"),
        ]

    def clean(self):
        super().clean()
        if self.section_id and self.attendance_date:
            year = self.section.academic_year
            if not year.start_date <= self.attendance_date <= year.end_date:
                raise ValidationError({
                    "attendance_date": "Attendance date must fall within the section's academic year."
                })

    def __str__(self):
        return f"{self.student} - {self.attendance_date} - {self.get_status_display()}"
