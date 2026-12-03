from rest_framework import serializers

from apps.accounts.models import User
from apps.students.models import StudentEnrollment
from .models import Attendance


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    def get_student_name(self, obj):
        return obj.student.student_name or (obj.student.user.full_name if obj.student.user else "")
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    section_name = serializers.CharField(source="section.name", read_only=True)
    class_name = serializers.CharField(source="section.school_class.name", read_only=True)
    academic_year = serializers.CharField(source="section.academic_year.name", read_only=True)
    marked_by_email = serializers.EmailField(source="marked_by.email", read_only=True, default="")

    class Meta:
        model = Attendance
        fields = (
            "id", "student", "student_name", "admission_number", "section",
            "section_name", "class_name", "academic_year", "attendance_date",
            "status", "notes", "marked_by", "marked_by_email", "created_at", "updated_at",
        )
        read_only_fields = (
            "id", "student_name", "admission_number", "section_name", "class_name",
            "academic_year", "marked_by", "marked_by_email", "created_at", "updated_at",
        )

    def validate(self, attrs):
        instance = self.instance
        student = attrs.get("student", getattr(instance, "student", None))
        section = attrs.get("section", getattr(instance, "section", None))
        attendance_date = attrs.get("attendance_date", getattr(instance, "attendance_date", None))
        user = self.context["request"].user

        if student and student.status != student.Status.ACTIVE:
            raise serializers.ValidationError({"student": "Attendance can only be recorded for active students."})

        if section and attendance_date:
            year = section.academic_year
            if not year.start_date <= attendance_date <= year.end_date:
                raise serializers.ValidationError({
                    "attendance_date": "Date must be within the selected section's academic year."
                })

        if student and section:
            enrolled = StudentEnrollment.objects.filter(
                student=student,
                section=section,
                academic_year=section.academic_year,
                status=StudentEnrollment.Status.ACTIVE,
            ).exists()
            if not enrolled:
                raise serializers.ValidationError({
                    "student": "Student must have an active enrollment in the selected section and academic year."
                })

        if user.role == User.Role.TEACHER and not user.is_superuser:
            teacher = getattr(user, "teacher_record", None)
            if not teacher or not section or section.class_teacher_id != teacher.id:
                raise serializers.ValidationError({
                    "section": "Teachers can only manage attendance for their assigned sections."
                })

        if student and section and attendance_date:
            duplicate_records = Attendance.objects.filter(
                student=student, section=section, attendance_date=attendance_date,
            )
            if instance:
                duplicate_records = duplicate_records.exclude(pk=instance.pk)
            if duplicate_records.exists():
                raise serializers.ValidationError(
                    "Attendance has already been recorded for this student, section and date."
                )
        return attrs
