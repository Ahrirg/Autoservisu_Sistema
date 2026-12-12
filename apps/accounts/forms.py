from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
    UsernameField,
)
from django.contrib.auth.models import User

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.main.forms import CarbonFormMixin, DateInput

USER_LABELS = {
    "username": "Prisijungimo vardas",
    "first_name": "Vardas",
    "last_name": "Pavardė",
    "email": "El. paštas",
}


class LoginForm(CarbonFormMixin, AuthenticationForm):
    error_messages = {
        "invalid_login": "Neteisingas vardas arba slaptažodis.",
        "inactive": "Ši paskyra neaktyvi.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = USER_LABELS["username"]
        self.fields["password"].label = "Slaptažodis"


# --- Registracija (PA „Registruotis“, Martynas Matutis) ---------------------


class PaskyrosTipas:
    KLIENTAS = "klientas"
    VADYBININKAS = "vadybininkas"
    CHOICES = [(KLIENTAS, "Klientas"), (VADYBININKAS, "Vadybininkas")]


PASKYRA_EGZISTUOJA = "Paskyra jau egzistuoja."


class RegisterForm(CarbonFormMixin, UserCreationForm):
    """Naudotojo duomenys + paskyros tipas (sekų diagrama „Registruotis“, 3–4 žingsniai)."""

    paskyros_tipas = forms.ChoiceField(
        label="Paskyros tipas",
        choices=PaskyrosTipas.CHOICES,
        initial=PaskyrosTipas.KLIENTAS,
        widget=forms.RadioSelect,
    )
    first_name = forms.CharField(label=USER_LABELS["first_name"], max_length=150)
    last_name = forms.CharField(label=USER_LABELS["last_name"], max_length=150)
    email = forms.EmailField(label=USER_LABELS["email"])

    error_messages = {
        **UserCreationForm.error_messages,
        "password_mismatch": "Slaptažodžiai nesutampa.",
    }

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")
        field_classes = {"username": UsernameField}
        labels = USER_LABELS
        error_messages = {
            "username": {
                "unique": "Naudotojas tokiu vardu jau yra.",
                # UnicodeUsernameValidator (code "invalid")
                "invalid": "Varde gali būti tik raidės, skaičiai "
                "ir simboliai @ . + - _",
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Slaptažodis"
        self.fields["password2"].label = "Pakartokite slaptažodį"
        # Paskyros tipas pirmas (pasirenkamas prieš pateikiant duomenis)
        self.order_fields(["paskyros_tipas", *self.Meta.fields])

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Šis el. paštas jau užimtas.", code="email_taken"
            )
        return email

    def paskyra_egzistuoja(self) -> bool:
        """Alternatyvus scenarijus [paskyra jau egzistuoja]."""
        return any(
            error.code in {"unique", "email_taken"}
            for name in ("username", "email")
            for error in self.errors.as_data().get(name, [])
        )


class KlientoRegistracijosForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = Klientas
        fields = ("adresas",)


class VadybininkoRegistracijosForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = Vadybininkas
        fields = ("idarbinimo_data", "atlyginimas", "darbo_telefonas")
        widgets = {"idarbinimo_data": DateInput()}


# --- Kitų narių formos (nekeista) -------------------------------------------


class UserForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "username")
        labels = USER_LABELS


class KlientasForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = Klientas
        fields = ("adresas", "sutinka_gauti_pranesimus")


class MeistrasForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = Meistras
        exclude = ("user",)
        widgets = {"idarbinimo_data": DateInput()}
