"""Finansų dalies valdymas.

Sąskaitos sukūrimas / peržiūra / redagavimas – Martynas Matutis.
Sąskaitos apmokėjimas (``invoice_pay``) – Lukas Dargevičius.
"""

import datetime as dt

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.billing import stripe_client
from apps.billing.forms import (
    SaskaitosKurimoForm,
    SaskaitosRedagavimoForm,
    SaskaituPaieskaForm,
)
from apps.billing.models import Saskaita, israsyti_sumas
from apps.main.roles import Role, get_role, role_required
from apps.orders.models import Uzsakymas

CLIENT_OR_MANAGER = (Role.KLIENTAS, Role.VADYBININKAS)
APMOKEJIMO_TERMINAS_DIENOMIS = 14


def _invoices_for(user):
    qs = Saskaita.objects.select_related(
        "uzsakymas__vizitas__automobilis", "uzsakymas__vizitas__klientas__user"
    )
    if get_role(user) == Role.KLIENTAS:
        # Klientas mato tik savo sąskaitas (Klientas valdo Vizitas -> Užsakymas)
        qs = qs.filter(uzsakymas__vizitas__klientas=user.klientas)
    return qs


def _filtruoti(qs, form: SaskaituPaieskaForm):
    if not form.is_valid():
        return qs
    data = form.cleaned_data
    if q := data["q"].strip().lstrip("#"):
        conditions = (
            Q(uzsakymas__vizitas__klientas__user__first_name__icontains=q)
            | Q(uzsakymas__vizitas__klientas__user__last_name__icontains=q)
            | Q(uzsakymas__vizitas__automobilis__valstybinis_nr__icontains=q)
        )
        if q.isdigit():
            conditions |= Q(pk=int(q)) | Q(uzsakymas__pk=int(q))
        qs = qs.filter(conditions)
    if data["busena"]:
        qs = qs.filter(busena=data["busena"])
    if data["data_nuo"]:
        qs = qs.filter(israsymo_data__gte=data["data_nuo"])
    if data["data_iki"]:
        qs = qs.filter(israsymo_data__lte=data["data_iki"])
    return qs


# --- Sąskaitos peržiūra -----------------------------------------------------


@role_required(*CLIENT_OR_MANAGER)
def invoice_list(request):
    """Sąskaitų sąrašas; opt [nori filtruoti] -> atfiltruotas sąrašas."""
    form = SaskaituPaieskaForm(request.GET or None)
    invoices = _filtruoti(_invoices_for(request.user), form)
    return render(
        request,
        "billing/invoice_list.html",
        {"invoices": invoices, "form": form, "filtruota": bool(request.GET)},
    )


@role_required(*CLIENT_OR_MANAGER)
def invoice_detail(request, pk):
    """Pasirinkta sąskaita."""
    invoice = get_object_or_404(_invoices_for(request.user), pk=pk)
    return render(request, "billing/invoice_detail.html", {"invoice": invoice})


# --- Sąskaitos sukūrimas ----------------------------------------------------


def _uzsakymai_be_saskaitos():
    return (
        Uzsakymas.objects.filter(saskaita__isnull=True)
        .select_related("vizitas__automobilis", "vizitas__klientas__user")
        .order_by("-sukurimo_data")
    )


@role_required(Role.VADYBININKAS)
def invoice_create(request):
    """1. Užsakymų sąrašas -> 2. pasirinktas užsakymas -> 3. forma su užsakymo
    duomenimis -> 4. patvirtinimas -> sąskaita sukurta (arba klaidos pranešimas).
    """
    uzsakymo_pk = request.POST.get("uzsakymas") or request.GET.get("uzsakymas")
    if not uzsakymo_pk:
        return render(
            request,
            "billing/invoice_order_select.html",
            {"orders": _uzsakymai_be_saskaitos()},
        )

    order = get_object_or_404(
        Uzsakymas.objects.select_related(
            "vizitas__automobilis", "vizitas__klientas__user"
        ),
        pk=uzsakymo_pk,
    )
    esama = Saskaita.objects.filter(uzsakymas=order).first()
    if esama:
        messages.error(request, f"{order} jau turi sąskaitą.")
        return redirect("billing:invoice_detail", esama.pk)

    suma, pvm_suma = israsyti_sumas(order.bendra_kaina)
    today = dt.date.today()
    form = SaskaitosKurimoForm(
        request.POST or None,
        initial={
            "israsymo_data": today,
            "apmokejimo_terminas": today
            + dt.timedelta(days=APMOKEJIMO_TERMINAS_DIENOMIS),
        },
    )
    if request.method == "POST":
        if order.bendra_kaina <= 0:
            messages.error(
                request, "Užsakymo kaina lygi 0 – sąskaitos išrašyti negalima."
            )
        elif form.is_valid():
            invoice = form.save(commit=False)
            invoice.uzsakymas = order
            invoice.vadybininkas = request.user.vadybininkas
            invoice.suma = suma
            invoice.pvm_suma = pvm_suma
            invoice.save()
            messages.success(request, f"{invoice} sėkmingai sukurta.")
            return redirect("billing:invoice_detail", invoice.pk)
        else:
            messages.error(request, "Neteisingi sąskaitos duomenys.")

    return render(
        request,
        "billing/invoice_form.html",
        {
            "form": form,
            "order": order,
            "suma": suma,
            "pvm_suma": pvm_suma,
            "suma_su_pvm": order.bendra_kaina,
        },
    )


# --- Sąskaitos redagavimas --------------------------------------------------


@role_required(Role.VADYBININKAS)
def invoice_edit(request, pk):
    """[neapmokėta] -> redagavimo forma -> išsaugoti (+ Stripe) / klaida;
    [apmokėta] -> „apmokėtos sąskaitos redaguoti negalima“.
    """
    invoice = get_object_or_404(_invoices_for(request.user), pk=pk)
    if invoice.apmoketa:
        messages.error(request, "Apmokėtos sąskaitos redaguoti negalima.")
        return redirect("billing:invoice_detail", invoice.pk)

    form = SaskaitosRedagavimoForm(request.POST or None, instance=invoice)
    if request.method == "POST":
        if form.is_valid():
            try:
                with transaction.atomic():
                    invoice = form.save()
                    stripe_client.atnaujinti_saskaita(invoice)
            except stripe_client.StripeKlaida as exc:
                messages.error(request, f"Nepavyko atnaujinti Stripe: {exc}")
            else:
                messages.success(request, "Sąskaitos pakeitimai išsaugoti.")
                return redirect("billing:invoice_detail", invoice.pk)
        else:
            messages.error(request, "Neteisingi sąskaitos duomenys.")

    return render(
        request, "billing/invoice_form.html", {"form": form, "invoice": invoice}
    )


# --- Sąskaitos apmokėjimas (Lukas Dargevičius) ------------------------------


@role_required(Role.KLIENTAS)
def invoice_pay(request, pk):
    invoice = get_object_or_404(_invoices_for(request.user), pk=pk)
    # full implementation goes here: create Stripe Checkout session, handle
    # webhook -> Mokejimas record, set busena=APMOKETA and apmokejimo_data
    return render(request, "billing/invoice_pay.html", {"invoice": invoice})
