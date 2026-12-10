import folium
from folium import plugins

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST


def create_map():
    min_lat, max_lat = -3.8890, -3.6880
    min_lon, max_lon = -38.636, -38.401
    bounds = [[min_lat, min_lon], [max_lat, max_lon]]

    mapa = folium.Map(
        location=[(min_lat + max_lat) / 2, (min_lon + max_lon) / 2],
        zoom_start=11,
        min_zoom=11,
        tiles="OpenStreetMap",
        max_bounds=True,
        min_lat=min_lat,
        max_lat=max_lat,
        min_lon=min_lon,
        max_lon=max_lon,
        max_bounds_viscosity=1,
    )
    mapa.fit_bounds(bounds)

    folium.Marker(
        [-3.7319, -38.5267],
        popup="Centro de Fortaleza",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(mapa)
    folium.Marker(
        [-3.7453, -38.5223],
        popup="Entrega #1",
        tooltip="Entrega #1",
    ).add_to(mapa)
    folium.Marker(
        [-3.7255, -38.5410],
        popup="Entrega #2",
        icon=folium.Icon(color="red", icon="exclamation-sign"),
    ).add_to(mapa)

    plugins.LocateControl().add_to(mapa)
    plugins.MiniMap().add_to(mapa)
    return mapa.get_root().render()


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username", ""),
            password=request.POST.get("password", ""),
        )
        if user is not None:
            login(request, user)
            return redirect("home")
        messages.error(request, "Usuário ou senha inválidos.")
    return render(request, "entregas/login.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def home_view(request):
    return render(request, "entregas/index.html", {"map_html": create_map()})
