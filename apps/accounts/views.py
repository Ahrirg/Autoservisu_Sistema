from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.forms import (
    PASKYRA_EGZISTUOJA,
    DarbuotojoNaudotojoForm,
    DarbuotojuPaieskaForm,
    KlientasForm,
    KlientoRegistracijosForm,
    LoginForm,
    MeistrasForm,
    PaskyrosSalinimoForm,
    PaskyrosTipas,
    RegisterForm,
    UserForm,
    VadybininkasForm,
    VadybininkoRegistracijosForm,
)
from apps.accounts.models import Meistras, Naudotojas, Tipas
from apps.main.roles import Role, get_role, role_required
from apps.orders.priskyrimas import atnaujinti_uzimtuma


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


# --- Naudotojo paskyra (PA „Redaguoti / Šalinti paskyrą“) – Lukas Dargevičius
#
# Paskyros peržiūra – visiems (IS naudotojas); redaguoti ir šalinti – tik
# Vizitų naudotojas (Klientas, Vadybininkas).

VIZITU_NAUDOTOJAS = (Role.KLIENTAS, Role.VADYBININKAS)


@role_required()
def profile_detail(request):
    """Naudotojo peržiūros langas."""
    return render(request, "accounts/profile_detail.html")


def _profilio_form(user, data=None):
    """Rolės duomenų forma (ta pati lentelė Naudotojas)."""
    role = get_role(user)
    if role == Role.KLIENTAS:
        return KlientasForm(data, instance=user.klientas)
    if role == Role.VADYBININKAS:
        return VadybininkasForm(data, instance=user.vadybininkas)
    return None


@role_required(*VIZITU_NAUDOTOJAS)
def profile_edit(request):
    """PA „Redaguoti paskyrą“: naudotojo redagavimo langas -> redaguoja ->
    tikrinama -> [teisingi] išsaugoma -> redaguotos paskyros peržiūros langas;
    [neteisingi] klaidos pranešimas."""
    data = request.POST if request.method == "POST" else None
    user_form = UserForm(data, instance=request.user)
    profilio_form = _profilio_form(request.user, data)
    if request.method == "POST":
        user_ok = user_form.is_valid()
        profilis_ok = profilio_form is None or profilio_form.is_valid()
        if user_ok and profilis_ok:
            # Abi formos – tas pats įrašas (viena lentelė Naudotojas)
            naudotojas = user_form.save(commit=False)
            if profilio_form is not None:
                for name, value in profilio_form.cleaned_data.items():
                    setattr(naudotojas, name, value)
            naudotojas.save()
            messages.success(request, "Paskyros duomenys išsaugoti.")
            return redirect("accounts:profile")
        messages.error(request, "Neteisingi paskyros duomenys.")
    return render(
        request,
        "accounts/profile_edit.html",
        {"user_form": user_form, "profilio_form": profilio_form},
    )


@role_required(*VIZITU_NAUDOTOJAS)
def profile_delete(request):
    """PA „Šalinti paskyrą“: naudotojo šalinimo langas -> įveda slaptažodį ->
    tikrinama -> [teisingas] paskyra pašalinama, naudotojas atjungiamas,
    pranešimas apie sėkmę; [neteisingas] klaidos pranešimas."""
    form = PaskyrosSalinimoForm(request.POST or None, user=request.user)
    if request.method == "POST":
        if form.is_valid():
            naudotojas = request.user
            try:
                with transaction.atomic():
                    naudotojas.delete()
            except (ProtectedError, IntegrityError):
                # TODO(projektas): P64 – sekų diagramoje šakos nėra. Užsakymai ir
                # sąskaitos (PROTECT) turi likti, todėl tokios paskyros šalinti
                # negalima.
                messages.error(
                    request,
                    "Paskyros pašalinti negalima – su ja susiję užsakymai "
                    "ar sąskaitos turi būti išsaugoti.",
                )
            else:
                logout(request)
                messages.success(request, "Paskyra sėkmingai pašalinta.")
                return redirect("accounts:login")
        else:
            messages.error(request, "Neteisingas slaptažodis.")
    return render(request, "accounts/profile_delete.html", {"form": form})


# --- Darbuotojai (PA „Sukurti / Redaguoti / Peržiūrėti darbuotoją“) –
# Kristupas Paulauskas ------------------------------------------------------
#
# Darbuotojai – meistrai ir vadybininkai (Darbuotojas = Vadybininkas, Meistras).
# Komandos sprendimas: vadybininkas sukuria ir redaguoja tik meistrus; naujo
# vadybininko kurti ar pareigų keisti negalima (TODO(projektas): P34).

DARBUOTOJU_TIPAI = (Tipas.MEISTRAS, Tipas.VADYBININKAS)


def _darbuotojai():
    return Naudotojas.objects.filter(tipas__in=DARBUOTOJU_TIPAI)


@role_required(Role.VADYBININKAS)
def employee_list(request):
    """Darbuotojų sąrašo langas; `opt` [nori ieškoti] – paieškos kriterijai ->
    atrinktų darbuotojų sąrašas."""
    darbuotojai = _darbuotojai().order_by("last_name", "first_name")
    paieska = DarbuotojuPaieskaForm(request.GET or None)
    filtruota = False
    if paieska.is_valid():
        q = paieska.cleaned_data["q"].strip()
        pareigos = paieska.cleaned_data["pareigos"]
        kvalifikacija = paieska.cleaned_data["kvalifikacija"].strip()
        if q:
            for zodis in q.split():
                darbuotojai = darbuotojai.filter(
                    Q(first_name__icontains=zodis)
                    | Q(last_name__icontains=zodis)
                    | Q(username__icontains=zodis)
                    | Q(email__icontains=zodis)
                )
        if pareigos:
            darbuotojai = darbuotojai.filter(tipas=pareigos)
        if kvalifikacija:
            darbuotojai = darbuotojai.filter(kvalifikacija__icontains=kvalifikacija)
        filtruota = bool(q or pareigos or kvalifikacija)
        if filtruota and not darbuotojai.exists():
            messages.warning(request, "Darbuotojų pagal kriterijus nerasta.")
    return render(
        request,
        "accounts/employee_list.html",
        {"darbuotojai": darbuotojai, "form": paieska, "filtruota": filtruota},
    )


@role_required(Role.VADYBININKAS)
def employee_detail(request, pk):
    """Darbuotojo peržiūros langas ([nerasti] – 404)."""
    darbuotojas = get_object_or_404(_darbuotojai(), pk=pk)
    return render(
        request,
        "accounts/employee_detail.html",
        {
            "darbuotojas": darbuotojas,
            "yra_meistras": darbuotojas.tipas == Tipas.MEISTRAS,
        },
    )


@role_required(Role.VADYBININKAS)
def employee_create(request):
    """PA „Sukurti darbuotoją“: įvedami darbuotojo (meistro) duomenys ir
    kvalifikacija -> tikrinama -> [teisingi] išsaugoma -> darbuotojo peržiūros
    langas; [neteisingi] klaida."""
    data = request.POST if request.method == "POST" else None
    user_form = DarbuotojoNaudotojoForm(data, instance=Meistras())
    form = MeistrasForm(data)
    if request.method == "POST":
        user_ok, meistras_ok = user_form.is_valid(), form.is_valid()
        if user_ok and meistras_ok:
            meistras = user_form.save(commit=False)
            for name, value in form.cleaned_data.items():
                setattr(meistras, name, value)
            meistras.uzimtas = False
            # Vadybininkas — administruoja — Naudotojas
            meistras.administruojantis_vadybininkas = request.user
            meistras.save()
            messages.success(request, f"Darbuotojas {meistras} sukurtas.")
            return redirect("accounts:employee_detail", meistras.pk)
        messages.error(request, "Darbuotojas nesukurtas – ištaisykite klaidas.")
    return render(
        request,
        "accounts/employee_form.html",
        {"user_form": user_form, "form": form},
    )


@role_required(Role.VADYBININKAS)
def employee_edit(request, pk):
    """PA „Redaguoti darbuotoją“ (tik meistrai): keičiami duomenys ->
    tikrinama -> [teisingi] išsaugoma -> darbuotojo peržiūros langas;
    [neteisingi] klaida."""
    meistras = get_object_or_404(Meistras, pk=pk)
    data = request.POST if request.method == "POST" else None
    user_form = DarbuotojoNaudotojoForm(data, instance=meistras)
    form = MeistrasForm(data, instance=meistras)
    if request.method == "POST":
        user_ok, meistras_ok = user_form.is_valid(), form.is_valid()
        if user_ok and meistras_ok:
            # Abi formos – tas pats įrašas (viena lentelė Naudotojas)
            form.save(commit=False)
            meistras = user_form.save()
            atnaujinti_uzimtuma(meistras)
            messages.success(request, f"Darbuotojo {meistras} duomenys išsaugoti.")
            return redirect("accounts:employee_detail", meistras.pk)
        messages.error(request, "Pakeitimai neišsaugoti – ištaisykite klaidas.")
    return render(
        request,
        "accounts/employee_form.html",
        {"meistras": meistras, "user_form": user_form, "form": form},
    )
