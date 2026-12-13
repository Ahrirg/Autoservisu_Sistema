from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from apps.main.prototype import prototype_submit
from apps.main.roles import Role, get_role, role_required
from apps.orders import priskyrimas
from apps.orders.forms import (
    MeistroUzsakymasForm,
    UzsakymasForm,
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
            with transaction.atomic():
                order = form.save(commit=False)
                order.vadybininkas = request.user.vadybininkas
                order.busena = Uzsakymas.Busena.NAUJAS
                order.bendra_kaina = apskaiciuoti_kaina(paslaugos, dalys)
                order.save()
                UzsakymoPaslauga.objects.bulk_create(
                    UzsakymoPaslauga(uzsakymas=order, paslauga=p) for p in paslaugos
                )
                UzsakymoDalis.objects.bulk_create(
                    UzsakymoDalis(uzsakymas=order, dalis=d, kiekis=kiekis)
                    for d, kiekis in dalys
                )
            messages.success(request, f"{order} sukurtas.")
            return redirect("orders:order_detail", order.pk)
        messages.error(request, "Užsakymas nesukurtas – ištaisykite klaidas.")
    return render(
        request,
        "orders/order_create.html",
        {"form": form, "daliu_form": daliu_form},
    )


@role_required(*STAFF)
def order_detail(request, pk):
    order = get_object_or_404(_orders_for(request.user), pk=pk)
    return render(request, "orders/order_detail.html", {"order": order})


@role_required(*STAFF)
def order_edit(request, pk):
    order = get_object_or_404(_orders_for(request.user), pk=pk)
    form_class = (
        UzsakymasForm
        if get_role(request.user) == Role.VADYBININKAS
        else MeistroUzsakymasForm
    )
    if request.method == "POST":
        # full implementation goes here: validate, save, notify client by
        # e-mail when busena changes (El. pašto sąsaja)
        return prototype_submit(request, "orders:order_detail", pk)
    return render(
        request,
        "orders/order_form.html",
        {"form": form_class(instance=order), "order": order},
    )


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
