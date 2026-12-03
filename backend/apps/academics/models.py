from django.db import models
from django.db.models import Q
from apps.teachers.models import Teacher

class AcademicYear(models.Model):
    name = models.CharField(max_length=30, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)
    class Meta:
        ordering = ("-start_date",)
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gt=models.F("start_date")), name="academic_year_valid_dates"),
            models.UniqueConstraint(fields=("is_current",), condition=Q(is_current=True), name="one_current_academic_year"),
        ]
    def __str__(self):
        return self.name

class SchoolClass(models.Model):
    name = models.CharField(max_length=60, unique=True)
    code = models.SlugField(max_length=20, unique=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    class Meta:
        ordering = ("display_order", "name")
        verbose_name = "Class"
        verbose_name_plural = "Classes"
    def __str__(self):
        return self.name

class Section(models.Model):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="sections")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="sections")
    name = models.CharField(max_length=30)
    capacity = models.PositiveSmallIntegerField(default=40)
    class_teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name="class_sections")
    is_active = models.BooleanField(default=True)
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("school_class", "academic_year", "name"), name="unique_section_class_year"),
            models.CheckConstraint(condition=Q(capacity__gt=0), name="section_capacity_positive"),
        ]
    def __str__(self):
        return f"{self.school_class} - {self.name} ({self.academic_year})"

class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    classes = models.ManyToManyField(SchoolClass, blank=True, related_name="subjects")
    teachers = models.ManyToManyField(Teacher, blank=True, related_name="subjects")
    is_active = models.BooleanField(default=True)
    class Meta:
        ordering = ("name",)
    def __str__(self):
        return f"{self.name} ({self.code})"
