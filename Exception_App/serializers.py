from rest_framework import serializers
from .models import Exception # <-- Changé ici

class ExceptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exception # <-- Changé ici
        fields = (
            "date_souhaitee",
            "ville_depart",
            "ville_arrivee",
            "poids_kg",
            "description",
            "statut",
            "entreprise",
        )
        read_only_fields = ("reference", "created_at", "updated_at")