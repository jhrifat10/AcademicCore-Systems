from django.urls import path
from .views import AcademicYearListCreate, AcademicYearDetail, SchoolClassListCreate, SchoolClassDetail, SectionListCreate, SectionDetail, SubjectListCreate, SubjectDetail
urlpatterns = [
    path("years/", AcademicYearListCreate.as_view()),
    path("years/<int:pk>/", AcademicYearDetail.as_view()),
    path("classes/", SchoolClassListCreate.as_view()),
    path("classes/<int:pk>/", SchoolClassDetail.as_view()),
    path("sections/", SectionListCreate.as_view()),
    path("sections/<int:pk>/", SectionDetail.as_view()),
    path("subjects/", SubjectListCreate.as_view()),
    path("subjects/<int:pk>/", SubjectDetail.as_view()),
]
