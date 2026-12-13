from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.inventory.models import Dalis
from apps.main.roles import Role, get_role, role_required
from apps.orders import priskyrimas
from apps.orders.forms import (
    MeistroUzsakymasForm,
    UzsakymasForm,
    UzsakymoDalisForm,
    UzsakymoDaliuForm,
    UzsakymoKurimoForm,
)
from apps.orders.models import Uzsakymas, UzsakymoDalis, UzsakymoPaslauga
from apps.vehicles.models import Vizitas

STAFF = (Role.VADYBININKAS, Role.MEISTRAS)


def _orders_for(user):
    qs = Uzsakymas.objects.select_related(
        "vizitas__automobilis__savininkas", "meistras", "vadybininkas"
    ).prefetch_related("paslaugos")
    if get_role(user) == Role.MEISTRAS:
        qs = qs.filter(meistras=user.meistras)
    return qs


def _initial_from_visit(request):
    """Užsakymas iš vizito (?vizitas=<pk>) – Vizito peržiūros langas →
    Užsakymo kūrimo langas (06_… P4, P45)."""
    vizitas = Vizitas.objects.filter(pk=request.GET.get("vizitas") or None).first()
    if not vizitas:
        return {}
    return {"vizitas": vizitas}


@role_required(*STAFF)
def order_list(request):
    return render(
        request, "orders/order_list.html", {"orders": _orders_for(request.user)}
    )


def recalculate_total(order):
    """One place for the price calculation, so every view uses the same logic."""
    services_total = sum(
        (service.kaina for service in order.paslaugos.all()),
        Decimal("0.00"),
    )
    parts_total = sum(
        (
            entry.dalis.kaina * entry.kiekis
            for entry in order.dalys_irasai.select_related("dalis")
        ),
        Decimal("0.00"),
    )
    order.bendra_kaina = services_total + parts_total
    order.save(update_fields=["bendra_kaina"])


@role_required(*STAFF)
def part_search(request):
    q = request.GET.get("q", "").strip()
    results = []
    if len(q) >= 2:
        for d in Dalis.objects.filter(pavadinimas__icontains=q)[:10]:
            results.append(
                {
                    "id": d.pk,
                    "name": str(d),
                    "likutis": d.likutis,
                    "kaina": str(d.kaina),
                }
            )
    return JsonResponse({"results": results})


def add_part_to_order(order, dalis, kiekis):
    """Takes stock and adds the part to the order. Returns False if there isn't enough stock."""
    taken = Dalis.objects.filter(pk=dalis.pk, likutis__gte=kiekis).update(
        likutis=F("likutis") - kiekis
    )
    if not taken:
        return False
    updated = UzsakymoDalis.objects.filter(uzsakymas=order, dalis=dalis).update(
        kiekis=F("kiekis") + kiekis
    )
    if not updated:
        UzsakymoDalis.objects.create(uzsakymas=order, dalis=dalis, kiekis=kiekis)
    return True


@role_required(Role.VADYBININKAS)
@require_POST
def order_add_part(request, pk):
    order = get_object_or_404(Uzsakymas, pk=pk)
    form = UzsakymoDalisForm(request.POST)

    if form.is_valid():
        dalis = form.cleaned_data["dalis"]
        kiekis = form.cleaned_data["kiekis"]

        with transaction.atomic():
            if not add_part_to_order(order, dalis, kiekis):
                messages.error(request, f"Nepakanka dalių sandėlyje: {dalis}.")
                return redirect("orders:order_detail", pk=order.pk)
            recalculate_total(order)

        messages.success(request, "Dalis pridėta prie užsakymo.")
    else:
        messages.error(
            request, "Dalies pridėti nepavyko - patikrinkite pasirinkimą ir kiekį."
        )

    return redirect("orders:order_detail", pk=order.pk)


def _read_parts(request):
    """Reads the part list sent by the page. Returns (list of (dalis, kiekis), has_error)."""
    parts = []
    ids = request.POST.getlist("part_id")
    qtys = request.POST.getlist("part_qty")
    if len(ids) != len(qtys):
        return [], True
    for pid, qty in zip(ids, qtys, strict=True):
        check = UzsakymoDalisForm({"dalis": pid, "kiekis": qty})
        if not check.is_valid():
            return [], True
        parts.append((check.cleaned_data["dalis"], check.cleaned_data["kiekis"]))
    return parts, False


# --- Sukurti užsakymą (Kristupas Paulauskas) --------------------------------


def apskaiciuoti_kaina(paslaugos, dalys) -> Decimal:
    """Bendra kaina (su PVM): paslaugų kainos + dalių kaina × kiekis."""
    return sum((p.kaina for p in paslaugos), Decimal("0")) + sum(
        (d.kaina * kiekis for d, kiekis in dalys), Decimal("0")
    )


@role_required(Role.VADYBININKAS)
def order_create(request):
    """PA „Sukurti užsakymą“.

    Pasirenkamas vizitas (automobilis – per vizitą, P4) ir paslaugos (bent
    viena); `opt` [reikalingos dalys] – dalys ir kiekiai. Patvirtinus sistema
    tikrina duomenis: [teisingi] apskaičiuoja kainą, išsaugo (būsena „Naujas“)
    ir rodo užsakymo peržiūros langą; [neteisingi] – klaidos pranešimas.
    """
    data = request.POST if request.method == "POST" else None
    form = UzsakymoKurimoForm(data, initial=_initial_from_visit(request))
    daliu_form = UzsakymoDaliuForm(data)
    if request.method == "POST":
        if form.is_valid() and daliu_form.is_valid():
            paslaugos = list(form.cleaned_data["paslaugos"])
            dalys = daliu_form.pasirinktos()
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.vadybininkas = request.user.vadybininkas
                    order.busena = Uzsakymas.Busena.NAUJAS
                    order.bendra_kaina = apskaiciuoti_kaina(paslaugos, dalys)
                    order.save()
                    UzsakymoPaslauga.objects.bulk_create(
                        UzsakymoPaslauga(uzsakymas=order, paslauga=p) for p in paslaugos
                    )
                    for d, kiekis in dalys:
                        if not add_part_to_order(order, d, kiekis):
                            raise ValueError(f"Nepakanka dalių sandėlyje: {d}.")
            except ValueError as e:
                messages.error(request, str(e))
            else:
                messages.success(request, f"{order} sukurtas.")
                return redirect("orders:order_detail", order.pk)
        else:
            messages.error(request, "Užsakymas nesukurtas – ištaisykite klaidas.")
    return render(
        request,
        "orders/order_create.html",
        {"form": form, "daliu_form": daliu_form},
    )


@role_required(*STAFF)
def order_detail(request, pk):
    order = get_object_or_404(_orders_for(request.user), pk=pk)
    return render(
        request,
        "orders/order_detail.html",
        {"order": order, "part_form": UzsakymoDalisForm()},
    )


@role_required(*STAFF)
def order_edit(request, pk):
    order = get_object_or_404(_orders_for(request.user), pk=pk)
    form_class = (
        UzsakymasForm
        if get_role(request.user) == Role.VADYBININKAS
        else MeistroUzsakymasForm
    )
    if request.method == "POST":
        form = form_class(request.POST, instance=order)
        parts, parts_error = _read_parts(request)
        if form.is_valid() and not parts_error:
            try:
                with transaction.atomic():
                    order = form.save()
                    for dalis, kiekis in parts:
                        if not add_part_to_order(order, dalis, kiekis):
                            raise ValueError(f"Nepakanka dalių sandėlyje: {dalis}.")
                    recalculate_total(order)
            except ValueError as e:
                messages.error(request, str(e))
            else:
                messages.success(request, "Užsakymas sėkmingai atnaujintas.")
                return redirect("orders:order_detail", pk=order.pk)
        else:
            messages.error(request, "Užsakymas neišsaugotas - ištaisykite klaidas.")
    else:
        form = form_class(instance=order)
    return render(request, "orders/order_form.html", {"form": form, "order": order})


# --- Priskirti meistrą užsakymui (Kristupas Paulauskas) ---------------------


@role_required(Role.VADYBININKAS)
def assign_master(request, pk):
    """PA „Priskirti meistrą užsakymui“ (funkcija „Automatinis mechaniko
    priskyrimas užsakymui“).

    Sistema ieško laisvų meistrų: [rastas] – pateikia mažiausiai užimtą
    (``apps/orders/priskyrimas.py``) kaip siūlomą; `opt` [nori kito] –
    laisvų meistrų sąrašas (``?kitas=1``). Patvirtinus – išsaugo ir rodo
    užsakymo peržiūros langą. [else] – pranešimas, kad laisvų meistrų nėra.
    """
    order = get_object_or_404(
        Uzsakymas.objects.select_related("meistras", "vizitas__automobilis"), pk=pk
    )
    laisvi = priskyrimas.meistru_uzimtumas(order)

    if request.method == "POST":
        pasirinktas = next(
            (m for m in laisvi if str(m.meistras.pk) == request.POST.get("meistras")),
            None,
        )
        if pasirinktas is None:
            messages.error(request, "Pasirinktas meistras nelaisvas arba nerastas.")
        else:
            priskyrimas.priskirti(order, pasirinktas.meistras)
            messages.success(
                request, f"Meistras {pasirinktas.meistras} priskirtas užsakymui."
            )
            return redirect("orders:order_detail", order.pk)

    if not laisvi:
        messages.warning(request, "Šiuo metu laisvų meistrų nėra.")
    return render(
        request,
        "orders/assign_master.html",
        {
            "order": order,
            "siulomas": laisvi[0] if laisvi else None,
            "laisvi": laisvi,
            "rodyti_sarasa": bool(request.GET.get("kitas")) or request.method == "POST",
        },
    )
