from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Mascota
from .serializers import MascotaSerializer


class MascotaViewSet(viewsets.ModelViewSet):
    # ModelViewSet entrega: GET (lista y por id), POST, PUT/PATCH y DELETE.
    # Exige autenticación JWT (Access Token) para todos los endpoints.
    permission_classes = [IsAuthenticated]
    queryset = Mascota.objects.all().order_by('id')
    serializer_class = MascotaSerializer
