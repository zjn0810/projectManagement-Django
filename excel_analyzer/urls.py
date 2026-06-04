from django.urls import path

from .views import (
    excel_analyzer,
    excel_analyzer_summary,

)

urlpatterns = [
    path("", excel_analyzer, name="excel_analyzer"),
    path("summary/", excel_analyzer_summary, name="excel_analyzer_summary"),

]
