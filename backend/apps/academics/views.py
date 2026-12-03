from rest_framework import generics
from .models import AcademicYear, SchoolClass, Section, Subject
from .permissions import IsAdminOrReadOnly
from .serializers import AcademicYearSerializer, SchoolClassSerializer, SectionSerializer, SubjectSerializer
class AcademicYearListCreate(generics.ListCreateAPIView):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = (IsAdminOrReadOnly,)
class AcademicYearDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SchoolClassListCreate(generics.ListCreateAPIView):
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SchoolClassDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SectionListCreate(generics.ListCreateAPIView):
    queryset = Section.objects.select_related("school_class", "academic_year", "class_teacher")
    serializer_class = SectionSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SectionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Section.objects.select_related("school_class", "academic_year", "class_teacher")
    serializer_class = SectionSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SubjectListCreate(generics.ListCreateAPIView):
    queryset = Subject.objects.prefetch_related("classes", "teachers")
    serializer_class = SubjectSerializer
    permission_classes = (IsAdminOrReadOnly,)
class SubjectDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Subject.objects.prefetch_related("classes", "teachers")
    serializer_class = SubjectSerializer
    permission_classes = (IsAdminOrReadOnly,)
