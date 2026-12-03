from django.contrib import admin
from .models import Teacher

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "teacher_name", "user", "designation", "employment_status", "hire_date")
    list_filter = ("employment_status", "hire_date")
    search_fields = ("employee_id", "teacher_name", "user__email", "user__first_name", "user__last_name")
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")
