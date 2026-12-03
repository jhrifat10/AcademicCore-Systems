from django.contrib import admin

from .models import Exam, ExamSubject, ExamResult


class ExamSubjectInline(admin.TabularInline):
    model = ExamSubject
    extra = 0


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("name", "exam_type", "school_class", "academic_year", "start_date", "end_date", "status", "results_published")
    list_filter = ("exam_type", "status", "academic_year", "school_class")
    search_fields = ("name", "school_class__name", "academic_year__name")
    list_select_related = ("school_class", "academic_year")
    inlines = (ExamSubjectInline,)
    list_editable = ("results_published",)


@admin.register(ExamSubject)
class ExamSubjectAdmin(admin.ModelAdmin):
    list_display = ("exam", "subject", "exam_date", "max_marks", "pass_marks", "room")
    list_filter = ("exam__academic_year", "exam__school_class", "exam_date")
    search_fields = ("exam__name", "subject__name")
    list_select_related = ("exam", "subject")


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ("student", "exam_subject", "marks_obtained", "grade", "is_passed", "entered_by")
    list_filter = ("exam_subject__exam", "exam_subject__subject")
    search_fields = ("student__admission_number", "student__user__email", "exam_subject__exam__name")
    list_select_related = ("student", "exam_subject", "entered_by")
    readonly_fields = ("created_at", "updated_at")
