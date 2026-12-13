from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.models import Klientas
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


# --- Vizitai (Lukas Dargevičius) ---------------------------------------------


@role_required(*CLIENT_OR_MANAGER)
def visit_list(request):
    """Vizitų sąrašo langas. Klientas mato tik savo vizitus."""
    return render(
        request, "vehicles/visit_list.html", {"visits": _visits_for(request.user)}
    )


@role_required(*CLIENT_OR_MANAGER)
def visit_create(request):
    """PA „Sukurti vizitą“: vizito kūrimo langas -> įveda duomenis -> tikrinama
    -> [laikas laisvas] išsaugoma (būsena „Suplanuotas“) -> naujo vizito
    peržiūros langas; [laikas užimtas] / [neteisingi] klaidos pranešimas."""
    cars = _cars_for(request.user)
    if request.method == "POST":
        form = VizitasForm(request.POST, cars=cars)
        if form.is_valid() and form.laikas_laisvas():
            visit = form.save(commit=False)
            visit.busena = Vizitas.Busena.SUPLANUOTAS
            if get_role(request.user) == Role.VADYBININKAS:
                visit.vadybininkas = request.user.vadybininkas  # sukuria
            visit.save()
            messages.success(request, f"{visit} užregistruotas.")
            return redirect("vehicles:visit_detail", visit.pk)
        messages.error(request, "Vizitas neišsaugotas – ištaisykite klaidas.")
    else:
        form = VizitasForm(initial=request.GET.dict(), cars=cars)
    return render(request, "vehicles/visit_form.html", {"form": form})


@role_required(*CLIENT_OR_MANAGER)
def visit_detail(request, pk):
    """PA „Peržiūrėti vizitą“ – vizito peržiūros langas."""
    visit = get_object_or_404(_visits_for(request.user), pk=pk)
    return render(request, "vehicles/visit_detail.html", {"visit": visit})


def _klientas_gali_atsaukti(user, visit: Vizitas) -> bool:
    """Klientas gali pakeisti būseną į „Atšauktas“ (06_… P66), jei vizitas dar
    neįvykęs (suplanuotas / patvirtintas) ir pagal jį nesukurtas užsakymas."""
    return (
        get_role(user) == Role.KLIENTAS
        and visit.busena in (Vizitas.Busena.SUPLANUOTAS, Vizitas.Busena.PATVIRTINTAS)
        and not hasattr(visit, "uzsakymas")
    )


@role_required(*CLIENT_OR_MANAGER)
def visit_edit(request, pk):
    """PA „Redaguoti vizitą“: vizito redagavimo langas -> redaguoja ->
    tikrinama -> [laikas laisvas] išsaugoma -> redaguoto vizito peržiūros
    langas; [laikas užimtas] / [neteisingi] klaidos pranešimas."""
    visit = get_object_or_404(_visits_for(request.user), pk=pk)
    data = request.POST if request.method == "POST" else None
    form = VizitasForm(
        data,
        instance=visit,
        cars=_cars_for(request.user),
        gali_atsaukti=_klientas_gali_atsaukti(request.user, visit),
    )
    if request.method == "POST":
        if form.is_valid() and form.laikas_laisvas():
            visit = form.save()
            messages.success(request, f"{visit} pakeitimai išsaugoti.")
            return redirect("vehicles:visit_detail", visit.pk)
        messages.error(request, "Pakeitimai neišsaugoti – ištaisykite klaidas.")
    return render(request, "vehicles/visit_form.html", {"form": form, "visit": visit})
