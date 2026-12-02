from django.contrib import admin

from .models import StudentEnrollment


@admin.register(StudentEnrollment)
class StudentEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "academic_year", "section", "roll_number", "status", "enrollment_date")
    list_filter = ("academic_year", "section__school_class", "section", "status")
    search_fields = ("student__admission_number", "student__user__email", "student__user__first_name")
    list_select_related = ("student", "academic_year", "section", "section__school_class")
