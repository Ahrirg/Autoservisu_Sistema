"""Automobilių ir inventoriaus dalies valdymas – dalys.

Dalies likučių peržiūra ir Dalies poreikio prognozavimo rezultatų rodymas –
Martynas Matutis. Pats prognozavimas paleidžiamas tik Laikmačio
(``manage.py prognozuoti_dalis --laikmatis``).
Dalies įvedimas (``part_create``) ir Dalies likučio redagavimas (``part_edit``) –
Viltė Gluoksnytė.
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.inventory import prognozavimas
from apps.inventory.forms import DalisForm, LikutisForm
from apps.inventory.models import Dalis
from apps.main.roles import Role, get_role, role_required

STAFF = (Role.VADYBININKAS, Role.MEISTRAS)


# --- Dalies likučių peržiūra (Martynas Matutis) -----------------------------


@role_required(*STAFF)
def part_list(request):
    """Dalių sąrašo langas + paieška pagal dalies kodą.

    PA „Peržiūrėti dalies likutį“: įvedamas dalies kodas -> dalies paieška ->
    [rasta] informacija apie dalį ir jos likutį / [nerasta] pranešimas.
    """
    kodas = request.GET.get("kodas", "").strip()
    if kodas:
        dalis = Dalis.objects.filter(katalogo_nr__iexact=kodas).first()
        if dalis:
            return redirect("inventory:part_detail", dalis.pk)
        messages.warning(request, f"Dalies su kodu „{kodas}“ sistemoje nėra.")

    context = {"parts": Dalis.objects.all(), "kodas": kodas}
    if get_role(request.user) == Role.VADYBININKAS:
        # Dalies poreikio prognozavimo rezultatai (prognozuoja Laikmatis kas
        # savaitę): pranešimai vadybininkui ir prognozių suvestinė
        context["pranesimai"] = prognozavimas.pranesimai_vadybininkui()
        context["prognozes"] = prognozavimas.prognoziu_suvestine()
        context["paskutinis_prognozavimas"] = (
            prognozavimas.paskutinio_prognozavimo_data()
        )
    return render(request, "inventory/part_list.html", context)


@role_required(*STAFF)
def part_detail(request, pk):
    """Dalies peržiūros langas: informacija apie dalį ir jos likutį."""
    part = get_object_or_404(Dalis, pk=pk)
    return render(request, "inventory/part_detail.html", {"part": part})


# --- Dalies įvedimas / likučio redagavimas (Viltė Gluoksnytė) ---------------


@role_required(Role.VADYBININKAS)
def part_create(request):
    """PA „Įvesti dalį“: dalies įvedimo langas -> duomenys tikrinami ->
    [teisingi] išsaugoma -> dalies peržiūros langas; [neteisingi] klaida.
    """
    form = DalisForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if form.is_valid():
            part = form.save(commit=False)
            part.vadybininkas = request.user.vadybininkas  # inventorizuoja
            part.save()
            messages.success(request, f"Dalis „{part.pavadinimas}“ įvesta.")
            return redirect("inventory:part_detail", part.pk)
        messages.error(request, "Dalis neišsaugota – ištaisykite klaidas.")
    return render(request, "inventory/part_form.html", {"form": form})


@role_required(*STAFF)
def part_edit(request, pk):
    """PA „Redaguoti dalies likutį“ (Darbuotojas): dalies redagavimo langas ->
    nauji duomenys tikrinami -> [teisingi] išsaugoma -> dalies peržiūros
    langas; [neteisingi] klaida.

    Vadybininkas redaguoja visus dalies duomenis, Meistras – tik likutį
    (``PROTOTIPO_PAZEIDIMAI`` – prielaida).
    """
    part = get_object_or_404(Dalis, pk=pk)
    form_class = (
        DalisForm if get_role(request.user) == Role.VADYBININKAS else LikutisForm
    )
    form = form_class(request.POST if request.method == "POST" else None, instance=part)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(
                request, f"Dalies „{part.pavadinimas}“ duomenys išsaugoti."
            )
            return redirect("inventory:part_detail", part.pk)
        messages.error(request, "Pakeitimai neišsaugoti – ištaisykite klaidas.")
    return render(request, "inventory/part_form.html", {"form": form, "part": part})
