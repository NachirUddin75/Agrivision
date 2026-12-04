from django.urls import path

from .views import SoilAnalysisListCreateView, SoilAnalysisDetailView


urlpatterns = [
    path(
        "",
        SoilAnalysisListCreateView.as_view(),
        name="soil-analysis",
    ),
    path(
        "<int:pk>/",
        SoilAnalysisDetailView.as_view(),
        name="soil-analysis-detail",
    ),
]