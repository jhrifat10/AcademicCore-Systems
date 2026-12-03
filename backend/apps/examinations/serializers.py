from decimal import Decimal

from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from apps.students.models import Student, StudentEnrollment
from apps.accounts.models import User
from .permissions import teaches_subject
from .models import Exam, ExamSubject, ExamResult


class ExamSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(source="academic_year.name", read_only=True)
    class_name = serializers.CharField(source="school_class.name", read_only=True)
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True, default="")

    class Meta:
        model = Exam
        fields = (
            "id", "name", "exam_type", "academic_year", "academic_year_name",
            "school_class", "class_name", "start_date", "end_date", "status", "results_published",
            "description", "created_by", "created_by_email", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        academic_year = attrs.get("academic_year", getattr(self.instance, "academic_year", None))
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({"end_date": "Exam end date cannot be before its start date."})
        if academic_year and start_date and end_date:
            if start_date < academic_year.start_date or end_date > academic_year.end_date:
                raise serializers.ValidationError("Exam dates must fall within the selected academic year.")
        name = attrs.get("name", getattr(self.instance, "name", None))
        school_class = attrs.get("school_class", getattr(self.instance, "school_class", None))
        if name and school_class and academic_year:
            duplicate = Exam.objects.filter(name=name, school_class=school_class, academic_year=academic_year)
            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError({"name": "An exam with this name already exists for this class and academic year."})
        return attrs


class ExamSubjectSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    subject_code = serializers.CharField(source="subject.code", read_only=True)
    exam_name = serializers.CharField(source="exam.name", read_only=True)

    class Meta:
        model = ExamSubject
        fields = (
            "id", "exam", "exam_name", "subject", "subject_name", "subject_code",
            "exam_date", "start_time", "end_time", "room", "max_marks", "pass_marks",
        )

    def validate(self, attrs):
        exam = attrs.get("exam", getattr(self.instance, "exam", None))
        subject = attrs.get("subject", getattr(self.instance, "subject", None))
        exam_date = attrs.get("exam_date", getattr(self.instance, "exam_date", None))
        max_marks = attrs.get("max_marks", getattr(self.instance, "max_marks", Decimal("100.00")))
        pass_marks = attrs.get("pass_marks", getattr(self.instance, "pass_marks", Decimal("33.00")))
        if max_marks <= 0:
            raise serializers.ValidationError({"max_marks": "Maximum marks must be greater than zero."})
        if pass_marks < 0 or pass_marks > max_marks:
            raise serializers.ValidationError({"pass_marks": "Pass marks must be between zero and maximum marks."})
        if exam and exam_date and not exam.start_date <= exam_date <= exam.end_date:
            raise serializers.ValidationError({"exam_date": "Subject exam date must fall within the exam schedule."})
        if exam and subject and subject.classes.exists() and not subject.classes.filter(pk=exam.school_class_id).exists():
            raise serializers.ValidationError({"subject": "This subject is not assigned to the exam's class."})
        if exam and subject:
            duplicate = ExamSubject.objects.filter(exam=exam, subject=subject)
            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError({"subject": "This subject is already scheduled for this exam."})
        start_time = attrs.get("start_time", getattr(self.instance, "start_time", None))
        end_time = attrs.get("end_time", getattr(self.instance, "end_time", None))
        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError({"end_time": "End time must be later than start time."})
        return attrs


class ExamResultSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    def get_student_name(self, obj):
        return obj.student.student_name or (obj.student.user.full_name if obj.student.user else "")
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    exam_name = serializers.CharField(source="exam_subject.exam.name", read_only=True)
    subject_name = serializers.CharField(source="exam_subject.subject.name", read_only=True)
    max_marks = serializers.DecimalField(source="exam_subject.max_marks", max_digits=7, decimal_places=2, read_only=True)
    pass_marks = serializers.DecimalField(source="exam_subject.pass_marks", max_digits=7, decimal_places=2, read_only=True)
    percentage = serializers.DecimalField(max_digits=7, decimal_places=2, read_only=True)
    grade = serializers.CharField(read_only=True)
    grade_point = serializers.DecimalField(max_digits=3, decimal_places=2, read_only=True)
    is_passed = serializers.BooleanField(read_only=True)
    entered_by_email = serializers.EmailField(source="entered_by.email", read_only=True, default="")

    class Meta:
        model = ExamResult
        fields = (
            "id", "exam_subject", "exam_name", "subject_name", "student",
            "student_name", "admission_number", "marks_obtained", "max_marks",
            "pass_marks", "percentage", "grade", "grade_point", "is_passed",
            "remarks", "entered_by", "entered_by_email", "created_at", "updated_at",
        )
        read_only_fields = ("id", "entered_by", "created_at", "updated_at")

    def validate(self, attrs):
        exam_subject = attrs.get("exam_subject", getattr(self.instance, "exam_subject", None))
        student = attrs.get("student", getattr(self.instance, "student", None))
        marks = attrs.get("marks_obtained", getattr(self.instance, "marks_obtained", None))
        if student and student.status != Student.Status.ACTIVE:
            raise serializers.ValidationError({"student": "Results can only be entered for active students."})
        if exam_subject and student:
            enrolled = StudentEnrollment.objects.filter(
                student=student, academic_year=exam_subject.exam.academic_year,
                section__school_class=exam_subject.exam.school_class,
                status=StudentEnrollment.Status.ACTIVE,
            ).exists()
            if not enrolled:
                raise serializers.ValidationError({"student": "Student must have an active enrollment in the exam class and academic year."})
        request = self.context.get("request")
        if request and request.user.role == User.Role.TEACHER and exam_subject and not teaches_subject(request.user, exam_subject.subject):
            raise PermissionDenied("You can enter marks only for subjects assigned to your teacher profile.")
        if exam_subject and student:
            duplicate = ExamResult.objects.filter(exam_subject=exam_subject, student=student)
            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError({"student": "A result already exists for this student and exam subject."})
        if exam_subject and marks is not None and (marks < 0 or marks > exam_subject.max_marks):
            raise serializers.ValidationError({"marks_obtained": f"Marks must be between 0 and {exam_subject.max_marks}."})
        return attrs

    def create(self, validated_data):
        validated_data["entered_by"] = self.context["request"].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data["entered_by"] = self.context["request"].user
        return super().update(instance, validated_data)
