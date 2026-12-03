from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("admission_number", "student_name", "user", "status", "admission_date")
    list_filter = ("status", "gender", "admission_date")
    search_fields = ("admission_number", "student_name", "user__email", "user__first_name", "user__last_name")
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")


from .models import StudentEnrollment


@admin.register(StudentEnrollment)
class StudentEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "academic_year", "section", "roll_number", "status", "enrollment_date")
    list_filter = ("academic_year", "section__school_class", "section", "status")
    search_fields = ("student__admission_number", "student__user__email", "student__user__first_name")
    list_select_related = ("student", "academic_year", "section", "section__school_class")
