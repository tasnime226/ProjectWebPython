from rest_framework import viewsets

from .models import Exception 
from .serializers import ExceptionSerializer

class ExceptionViewSet(viewsets.ModelViewSet):
    queryset = Exception.objects.filter(statut="publiee")
    serializer_class = ExceptionSerializer
    filterset_fields = ("ville_depart", "ville_arrivee")
    # GET /api/expeditions/?ville_depart=Paris&ville_arrivee=Lyon