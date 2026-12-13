from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.main.roles import Role, role_required
from apps.services.forms import PaslaugaForm
from apps.services.models import Paslauga


@role_required(Role.VADYBININKAS)
def service_list(request):
    return render(
        request, "services/service_list.html", {"services": Paslauga.objects.all()}
    )


@role_required(Role.VADYBININKAS)
def service_create(request):
    if request.method == "POST":
        form = PaslaugaForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.vadybininkas = request.user.vadybininkas
            service.save()
            messages.success(request, "Paslauga sėkmingai sukurta.")
            return redirect("services:service_list")
        messages.error(request, "Paslauga neišsaugota - ištaisykite klaidas.")
    else:
        form = PaslaugaForm()
    return render(request, "services/service_form.html", {"form": form})


@role_required(Role.VADYBININKAS)
def service_detail(request, pk):
    service = get_object_or_404(Paslauga, pk=pk)
    return render(request, "services/service_detail.html", {"service": service})


@role_required(Role.VADYBININKAS)
def service_edit(request, pk):
    service = get_object_or_404(Paslauga, pk=pk)
    if request.method == "POST":
        form = PaslaugaForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Paslauga sėkmingai atnaujinta.")
            return redirect("services:service_detail", pk=service.pk)
        messages.error(request, "Paslauga neišsaugota - ištaisykite klaidas.")
    else:
        form = PaslaugaForm(instance=service)
    return render(
        request,
        "services/service_form.html",
        {"form": form, "service": service},
    )
