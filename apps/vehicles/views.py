from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.models import Klientas
from apps.main.prototype import prototype_submit
from apps.main.roles import Role, get_role, role_required
from apps.vehicles import vin_client
from apps.vehicles.forms import AutomobilisForm, VizitasForm
from apps.vehicles.models import Automobilis, Vizitas

CLIENT_OR_MANAGER = (Role.KLIENTAS, Role.VADYBININKAS)
# PA „Peržiūrėti automobilį“ – IS naudotojas (Klientas, Vadybininkas, Meistras)
IS_NAUDOTOJAS = (Role.KLIENTAS, Role.VADYBININKAS, Role.MEISTRAS)


def _cars_for(user):
    qs = Automobilis.objects.select_related("savininkas")
    if get_role(user) == Role.KLIENTAS:
        qs = qs.filter(savininkas=user.klientas)
    return qs


def _visits_for(user):
    qs = Vizitas.objects.select_related("automobilis__savininkas")
    if get_role(user) == Role.KLIENTAS:
        qs = qs.filter(automobilis__savininkas=user.klientas)
    return qs


# --- Automobiliai (Viltė Gluoksnytė) ----------------------------------------


@role_required(*IS_NAUDOTOJAS)
def car_list(request):
    """Automobilių sąrašo langas. Klientas mato tik savo automobilius."""
    return render(request, "vehicles/car_list.html", {"cars": _cars_for(request.user)})


@role_required(*CLIENT_OR_MANAGER)
def car_create(request):
    """PA „Sukurti automobilį“.

    Automobilio sukūrimo langas -> įvedami duomenys ir VIN -> VIN siunčiamas
    VIN išorinei sistemai -> [VIN teisingas] sistema grąžina automobilio
    duomenis, automobilis išsaugomas -> automobilio peržiūros langas;
    [neteisingas] klaidos pranešimas, neišsaugoma.
    """
    vadybininkas = get_role(request.user) == Role.VADYBININKAS
    klientai = (
        Klientas.objects.order_by("last_name", "first_name") if vadybininkas else None
    )
    form = AutomobilisForm(
        request.POST if request.method == "POST" else None, klientai=klientai
    )
    if request.method == "POST" and form.is_valid():
        try:
            duomenys = vin_client.patikrinti_vin(form.cleaned_data["vin"])
        except vin_client.VinKlaida as exc:
            form.add_error("vin", str(exc))
        else:
            if form.papildyti_is_vin_sistemos(duomenys):
                car = form.save(commit=False)
                car.vin_patikrintas = True
                if vadybininkas:
                    car.vadybininkas = request.user.vadybininkas  # registruoja
                else:
                    car.savininkas = request.user.klientas
                car.save()
                messages.success(request, f"Automobilis {car} sukurtas.")
                return redirect("vehicles:car_detail", car.pk)
    if request.method == "POST":
        messages.error(request, "Automobilis neišsaugotas – ištaisykite klaidas.")
    return render(request, "vehicles/car_form.html", {"form": form})


@role_required(*IS_NAUDOTOJAS)
def car_detail(request, pk):
    """PA „Peržiūrėti automobilį“ – automobilio peržiūros langas."""
    car = get_object_or_404(_cars_for(request.user), pk=pk)
    return render(request, "vehicles/car_detail.html", {"car": car})


# --- Vizitai -----------------------------------------------------------------


@role_required(*CLIENT_OR_MANAGER)
def visit_list(request):
    return render(
        request, "vehicles/visit_list.html", {"visits": _visits_for(request.user)}
    )


@role_required(*CLIENT_OR_MANAGER)
def visit_create(request):
    form = VizitasForm(initial=request.GET.dict(), cars=_cars_for(request.user))
    if request.method == "POST":
        # full implementation goes here: validate slot availability, save Vizitas
        return prototype_submit(request, "vehicles:visit_list")
    return render(request, "vehicles/visit_form.html", {"form": form})


@role_required(*CLIENT_OR_MANAGER)
def visit_detail(request, pk):
    visit = get_object_or_404(_visits_for(request.user), pk=pk)
    return render(request, "vehicles/visit_detail.html", {"visit": visit})


@role_required(*CLIENT_OR_MANAGER)
def visit_edit(request, pk):
    visit = get_object_or_404(_visits_for(request.user), pk=pk)
    if request.method == "POST":
        # full implementation goes here: validate, save changes to Vizitas
        return prototype_submit(request, "vehicles:visit_detail", pk)
    form = VizitasForm(instance=visit, cars=_cars_for(request.user))
    return render(request, "vehicles/visit_form.html", {"form": form, "visit": visit})
