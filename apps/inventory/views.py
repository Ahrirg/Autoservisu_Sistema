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
from apps.main.prototype import prototype_submit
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
    if request.method == "POST":
        # full implementation goes here: validate and save Dalis
        return prototype_submit(request, "inventory:part_list")
    return render(request, "inventory/part_form.html", {"form": DalisForm()})


@role_required(*STAFF)
def part_edit(request, pk):
    part = get_object_or_404(Dalis, pk=pk)
    if request.method == "POST":
        # full implementation goes here: validate and save Dalis / likutis
        return prototype_submit(request, "inventory:part_detail", pk)
    form_class = (
        DalisForm if get_role(request.user) == Role.VADYBININKAS else LikutisForm
    )
    return render(
        request,
        "inventory/part_form.html",
        {"form": form_class(instance=part), "part": part},
    )
