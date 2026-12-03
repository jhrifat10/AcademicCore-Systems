from django.conf import settings
from django.db import models

class Teacher(models.Model):
    class EmploymentStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        ON_LEAVE = "on_leave", "On Leave"
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="teacher_record")
    teacher_name = models.CharField(max_length=150, blank=True)
    employee_id = models.CharField(max_length=30, unique=True)
    designation = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    employment_status = models.CharField(max_length=15, choices=EmploymentStatus.choices, default=EmploymentStatus.ACTIVE)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ("employee_id",)
        indexes = [models.Index(fields=("employment_status",), name="teacher_status_idx")]
    def __str__(self):
        if self.user:
            return f"{self.employee_id} - {self.teacher_name or self.user.full_name or self.user.email}"
        return f"{self.employee_id} - {self.teacher_name}" if self.teacher_name else self.employee_id
