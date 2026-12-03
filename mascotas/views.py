from datetime import timedelta
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone

from rest_framework_simplejwt.tokens import RefreshToken

from .models import Mascota, SesionUsuario
from .forms import MascotaForm


def sesion_requerida(vista):
    """Decorador personalizado que comprueba la sesión antes de entrar a una vista.

    Si no hay una sesión válida en la base de datos, se redirige al login.
    Usa functools.wraps para conservar el nombre y la documentación de la vista.
    """
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        clave = request.session.session_key
        sesion = None
        if clave:
            sesion = SesionUsuario.objects.filter(clave_sesion=clave).first()

        # Sesión inexistente, inactiva o vencida: se bloquea el acceso.
        if (sesion is None or not sesion.activa
                or sesion.fecha_expiracion < timezone.now()):
            if sesion is not None:
                sesion.activa = False
                sesion.save()
            return redirect('login')

        if not request.user.is_authenticated:
            return redirect('login')

        return vista(request, *args, **kwargs)

    return envoltura


def inicio(request):
    total = Mascota.objects.count()
    return render(request, 'mascotas/inicio.html', {'total': total})


def iniciar_sesion(request):
    """Inicio de sesión web: valida credenciales y crea la sesión + tokens JWT."""
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)

        # Nos aseguramos de tener una clave de sesión guardada.
        if not request.session.session_key:
            request.session.save()
        clave = request.session.session_key

        # Generamos los tokens JWT asociados a esta sesión.
        refresh = RefreshToken.for_user(user)

        SesionUsuario.objects.create(
            usuario=user,
            clave_sesion=clave,
            token_acceso=str(refresh.access_token),
            token_refresco=str(refresh),
            fecha_expiracion=timezone.now() + timedelta(seconds=settings.SESSION_COOKIE_AGE),
            activa=True,
        )

        destino = request.POST.get('next') or settings.LOGIN_REDIRECT_URL
        return redirect(destino)

    return render(request, 'registration/login.html', {
        'form': form,
        'next': request.GET.get('next', ''),
    })


def cerrar_sesion(request):
    """Cierra la sesión web y revoca la sesión registrada en la base de datos."""
    clave = request.session.session_key
    sesion = None
    if clave:
        sesion = SesionUsuario.objects.filter(clave_sesion=clave).first()
        if sesion is not None:
            sesion.activa = False
            sesion.save()

    # Revocamos el Refresh Token (blacklist) si corresponde.
    if sesion is not None and sesion.token_refresco:
        try:
            RefreshToken(sesion.token_refresco).blacklist()
        except Exception:
            pass

    logout(request)
    return redirect(settings.LOGOUT_REDIRECT_URL)


@sesion_requerida
def listar_mascotas(request):
    mascotas = Mascota.objects.all().order_by('nombre')
    return render(request, 'mascotas/listado.html', {'mascotas': mascotas})


@sesion_requerida
def crear_mascota(request):
    if request.method == 'POST':
        form = MascotaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mascota registrada correctamente.')
            return redirect('listar_mascotas')
    else:
        form = MascotaForm()
    return render(request, 'mascotas/crear.html', {'form': form})


@sesion_requerida
def detalle_mascota(request, id):
    mascota = get_object_or_404(Mascota, id=id)
    return render(request, 'mascotas/detalle.html', {'mascota': mascota})


@sesion_requerida
def editar_mascota(request, id):
    mascota = get_object_or_404(Mascota, id=id)
    if request.method == 'POST':
        form = MascotaForm(request.POST, instance=mascota)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mascota modificada correctamente.')
            return redirect('listar_mascotas')
    else:
        form = MascotaForm(instance=mascota)
    return render(request, 'mascotas/editar.html', {'form': form, 'mascota': mascota})


@sesion_requerida
def eliminar_mascota(request, id):
    mascota = get_object_or_404(Mascota, id=id)
    if request.method == 'POST':
        mascota.delete()
        messages.success(request, 'Mascota eliminada correctamente.')
        return redirect('listar_mascotas')
    return render(request, 'mascotas/eliminar.html', {'mascota': mascota})