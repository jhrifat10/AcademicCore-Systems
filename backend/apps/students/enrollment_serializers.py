from rest_framework import serializers

from .models import StudentEnrollment


class StudentEnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    def get_student_name(self, obj):
        return obj.student.student_name or (obj.student.user.full_name if obj.student.user else "")
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    class_name = serializers.CharField(source="section.school_class.name", read_only=True)
    section_name = serializers.CharField(source="section.name", read_only=True)
    academic_year_name = serializers.CharField(source="academic_year.name", read_only=True)

    class Meta:
        model = StudentEnrollment
        fields = (
            "id", "student", "student_name", "admission_number", "academic_year",
            "academic_year_name", "section", "class_name", "section_name",
            "roll_number", "enrollment_date", "status",
        )
        read_only_fields = ("id",)

    def validate(self, attrs):
        student = attrs.get("student", getattr(self.instance, "student", None))
        section = attrs.get("section", getattr(self.instance, "section", None))
        academic_year = attrs.get("academic_year", getattr(self.instance, "academic_year", None))
        enrollment_date = attrs.get("enrollment_date", getattr(self.instance, "enrollment_date", None))
        roll_number = attrs.get("roll_number", getattr(self.instance, "roll_number", None))
        if roll_number is not None and roll_number < 1:
            raise serializers.ValidationError({"roll_number": "Roll number must be greater than zero."})
        if student and student.status != "active":
            raise serializers.ValidationError({"student": "Only active students can be enrolled."})
        if section and academic_year and section.academic_year_id != academic_year.id:
            raise serializers.ValidationError({"academic_year": "Academic year must match the selected section."})
        if student and academic_year:
            duplicate = StudentEnrollment.objects.filter(student=student, academic_year=academic_year)
            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError({"student": "This student is already enrolled for the selected academic year."})
        if section and roll_number:
            duplicate_roll = StudentEnrollment.objects.filter(section=section, roll_number=roll_number)
            if self.instance:
                duplicate_roll = duplicate_roll.exclude(pk=self.instance.pk)
            if duplicate_roll.exists():
                raise serializers.ValidationError({"roll_number": "This roll number is already used in the selected section."})
        if section and roll_number and section.capacity:
            enrolled_count = section.student_enrollments.exclude(pk=getattr(self.instance, "pk", None)).filter(status="active").count()
            if enrolled_count >= section.capacity:
                raise serializers.ValidationError({"section": "This section has reached its enrollment capacity."})
        if academic_year and enrollment_date:
            if not academic_year.start_date <= enrollment_date <= academic_year.end_date:
                raise serializers.ValidationError({"enrollment_date": "Enrollment date must fall within the academic year."})
        return attrs
