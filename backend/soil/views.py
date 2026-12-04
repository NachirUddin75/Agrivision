from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import SoilAnalysis, SoilAnalysisHistory
from .serializers import SoilAnalysisSerializer

TRACKED_FIELDS = (
    "soil_ph",
    "moisture",
    "nitrogen",
    "phosphorus",
    "potassium",
    "soil_type",
    "location",
)


class SoilAnalysisListCreateView(generics.ListCreateAPIView):
    serializer_class = SoilAnalysisSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            SoilAnalysis.objects.filter(user=self.request.user)
            .prefetch_related("history", "history__changed_by")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SoilAnalysisDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SoilAnalysisSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            SoilAnalysis.objects.filter(user=self.request.user)
            .prefetch_related("history", "history__changed_by")
        )

    def perform_update(self, serializer):
        instance = self.get_object()
        old_values = {field: getattr(instance, field) for field in TRACKED_FIELDS}
        old_image = instance.soil_image.name if instance.soil_image else ""

        updated = serializer.save()

        changes = {}
        for field in TRACKED_FIELDS:
            old_val = old_values.get(field)
            new_val = getattr(updated, field)
            if old_val != new_val:
                changes[field] = {
                    "old": old_val if old_val not in (None, "") else "—",
                    "new": new_val if new_val not in (None, "") else "—",
                }

        new_image = updated.soil_image.name if updated.soil_image else ""
        if old_image != new_image:
            changes["soil_image"] = {
                "old": old_image.split("/")[-1] if old_image else "None",
                "new": new_image.split("/")[-1] if new_image else "None",
            }

        if changes:
            SoilAnalysisHistory.objects.create(
                soil_analysis=updated,
                changed_by=self.request.user,
                changes=changes,
            )