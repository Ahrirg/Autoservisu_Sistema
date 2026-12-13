from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.forms import (
    PASKYRA_EGZISTUOJA,
    KlientasForm,
    KlientoRegistracijosForm,
    LoginForm,
    MeistrasForm,
    PaskyrosTipas,
    RegisterForm,
    UserForm,
    VadybininkoRegistracijosForm,
)
from apps.accounts.models import Meistras
from apps.main.prototype import prototype_submit
from apps.main.roles import Role, role_required


class PrisijungimoView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


# --- Registracija (PA „Registruotis“) – Martynas Matutis ---------------------


def register(request):
    """Registracijos langas.

    1. Pateikiama registracijos forma. 2. Pasirenkamas paskyros tipas
    (vadybininkas / klientas). 3. Pateikiami duomenys, sistema juos patikrina ir
    išsaugo. Alternatyvos: duomenys neteisingi -> klaidos pranešimas; paskyra jau
    egzistuoja -> pranešimas apie tai. Sėkmė -> pranešimas apie sėkmingą
    registraciją ir grįžtama į Prisijungimo langą (navigavimo planas:
    Prisijungimo langas — Registracijos langas). Prisijungus atidaromas
    Pagrindinis langas.
    """
    if request.user.is_authenticated:
        return redirect("main:dashboard")

    data = request.POST or None
    form = RegisterForm(data)
    kliento_form = KlientoRegistracijosForm(data)
    vadybininko_form = VadybininkoRegistracijosForm(data)

    if request.method == "POST":
        tipas = request.POST.get("paskyros_tipas")
        profilio_form = (
            vadybininko_form if tipas == PaskyrosTipas.VADYBININKAS else kliento_form
        )
        form_ok = form.is_valid()
        profilis_ok = profilio_form.is_valid()
        if form_ok and profilis_ok:
            with transaction.atomic():
                # Viena DDL lentelė Naudotojas: naudotojo ir rolės duomenys
                # saugomi kartu, rolė – typeSelector
                user = form.save(commit=False)
                user.tipas = profilio_form.Meta.model.TIPAS
                for name, value in profilio_form.cleaned_data.items():
                    setattr(user, name, value)
                user.save()
            messages.success(
                request, "Registracija sėkminga. Prisijunkite prie savo paskyros."
            )
            return redirect("accounts:login")
        # Nepasirinkto tipo skiltis nevaliduojama – rodoma be klaidų
        if tipas == PaskyrosTipas.VADYBININKAS:
            kliento_form = KlientoRegistracijosForm(initial=request.POST.dict())
        else:
            vadybininko_form = VadybininkoRegistracijosForm(initial=request.POST.dict())
        if form.paskyra_egzistuoja():
            messages.error(request, PASKYRA_EGZISTUOJA)
        else:
            messages.error(request, "Neteisingi registracijos duomenys.")

    return render(
        request,
        "accounts/register.html",
        {
            "form": form,
            "kliento_form": kliento_form,
            "vadybininko_form": vadybininko_form,
            "tipas": request.POST.get("paskyros_tipas", PaskyrosTipas.KLIENTAS),
        },
    )


# --- Naudotojo paskyra ------------------------------------------------------


@role_required()
def profile_detail(request):
    return render(request, "accounts/profile_detail.html")


@role_required()
def profile_edit(request):
    user_form = UserForm(request.POST or None, instance=request.user)
    klientas = getattr(request.user, "klientas", None)
    klientas_form = KlientasForm(instance=klientas) if klientas else None
    if request.method == "POST":
        # full implementation goes here: validate user_form/klientas_form, save both
        return prototype_submit(request, "accounts:profile")
    return render(
        request,
        "accounts/profile_edit.html",
        {"user_form": user_form, "klientas_form": klientas_form},
    )


@role_required()
def profile_delete(request):
    if request.method == "POST":
        # full implementation goes here: anonymise/delete user, logout, redirect
        return prototype_submit(
            request, "main:dashboard", message="Prototipas: paskyra nepašalinta."
        )
    return render(request, "accounts/profile_delete.html")


# --- Darbuotojai (valdo vadybininkas) ---------------------------------------


@role_required(Role.VADYBININKAS)
def employee_list(request):
    meistrai = Meistras.objects.order_by("last_name", "first_name")
    return render(request, "accounts/employee_list.html", {"meistrai": meistrai})


@role_required(Role.VADYBININKAS)
def employee_detail(request, pk):
    meistras = get_object_or_404(Meistras, pk=pk)
    return render(request, "accounts/employee_detail.html", {"meistras": meistras})


@role_required(Role.VADYBININKAS)
def employee_create(request):
    if request.method == "POST":
        # full implementation goes here: create Meistras (Naudotojas, typeSelector)
        return prototype_submit(request, "accounts:employee_list")
    return render(
        request,
        "accounts/employee_form.html",
        {"user_form": UserForm(), "form": MeistrasForm()},
    )


@role_required(Role.VADYBININKAS)
def employee_edit(request, pk):
    meistras = get_object_or_404(Meistras, pk=pk)
    if request.method == "POST":
        # full implementation goes here: validate and save Meistras
        return prototype_submit(request, "accounts:employee_detail", pk)
    return render(
        request,
        "accounts/employee_form.html",
        {
            "meistras": meistras,
            "user_form": UserForm(instance=meistras.user),
            "form": MeistrasForm(instance=meistras),
        },
    )
