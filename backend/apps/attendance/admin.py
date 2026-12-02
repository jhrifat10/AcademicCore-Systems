from django.contrib import admin

from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "section", "attendance_date", "status", "marked_by")
    list_filter = ("status", "attendance_date", "section__school_class", "section__academic_year")
    search_fields = ("student__admission_number", "student__user__email", "section__name")
    date_hierarchy = "attendance_date"
    autocomplete_fields = ("student", "section", "marked_by")
