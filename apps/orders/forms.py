import datetime as dt
from typing import cast

from django import forms

from apps.inventory.models import Dalis
from apps.main.forms import CarbonFormMixin, DateInput
from apps.orders.models import Uzsakymas
from apps.vehicles.models import Vizitas

# --- Sukurti užsakymą (Kristupas Paulauskas) --------------------------------


class VizitoPasirinkimas(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj} · {obj.automobilis}"


class UzsakymoKurimoForm(CarbonFormMixin, forms.ModelForm):
    """Užsakymo kūrimo langas.

    Renkamas vizitas (automobilis – per vizitą, 06_… P4) ir bent viena paslauga
    (Paslauga 1..* — Užsakymas). Būsenos nėra – naujas užsakymas visada
    „Naujas“ (nustato sistema).
    """

    class Meta:
        model = Uzsakymas
        fields = ("vizitas", "paslaugos", "planuojama_pabaigos_data", "pastaba")
        widgets = {
            "paslaugos": forms.CheckboxSelectMultiple(),
            "planuojama_pabaigos_data": DateInput(),
            "pastaba": forms.Textarea(attrs={"rows": 3}),
        }
        field_classes = {"vizitas": VizitoPasirinkimas}
        error_messages = {
            "vizitas": {"unique": "Šiam vizitui užsakymas jau sukurtas."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Vizitas 1 — 0..1 Užsakymas: rodomi tik vizitai be užsakymo
        vizitas = cast(forms.ModelChoiceField, self.fields["vizitas"])
        vizitas.queryset = (
            Vizitas.objects.filter(uzsakymas__isnull=True)
            .select_related("automobilis")
            .order_by("-data", "-laikas")
        )
        self.fields["paslaugos"].required = True
        self.fields["paslaugos"].error_messages["required"] = (
            "Pasirinkite bent vieną paslaugą."
        )

    def clean_planuojama_pabaigos_data(self):
        data = self.cleaned_data.get("planuojama_pabaigos_data")
        if data and data < dt.date.today():
            raise forms.ValidationError("Pabaigos data negali būti praeityje.")
        return data


class UzsakymoDaliuForm(CarbonFormMixin, forms.Form):
    """`opt` [reikalingos dalys]: dalys ir jų kiekis (``UzsakymoDalis``, P5).

    Kiekvienai daliai – kiekio laukas; 0 arba tuščia – dalis nenaudojama.
    """

    PREFIKSAS = "dalis_"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dalys = {d.pk: d for d in Dalis.objects.order_by("pavadinimas")}
        for dalis in self.dalys.values():
            self.fields[f"{self.PREFIKSAS}{dalis.pk}"] = forms.IntegerField(
                label=f"{dalis} · {dalis.kaina} € · likutis {dalis.likutis}",
                required=False,
                min_value=0,
                widget=forms.NumberInput(attrs={"placeholder": "0"}),
            )

    def pasirinktos(self) -> list[tuple[Dalis, int]]:
        """Pasirinktos dalys su kiekiu (kiekis >= 1)."""
        return [
            (self.dalys[int(name.removeprefix(self.PREFIKSAS))], kiekis)
            for name, kiekis in self.cleaned_data.items()
            if kiekis
        ]


# --- Redaguoti užsakymą (Gustas Šadbaras) ------------------------------------


class UzsakymoDalisForm(forms.Form):
    dalis = forms.ModelChoiceField(
        queryset=Dalis.objects.all(), widget=forms.HiddenInput
    )
    kiekis = forms.IntegerField(min_value=1, initial=1, label="Kiekis")


class UzsakymasForm(CarbonFormMixin, forms.ModelForm):
    class Meta:
        model = Uzsakymas
        fields = (
            "vizitas",
            "paslaugos",
            "planuojama_pabaigos_data",
            "busena",
            "pastaba",
        )
        widgets = {
            "paslaugos": forms.CheckboxSelectMultiple(),
            "planuojama_pabaigos_data": DateInput(),
            "pastaba": forms.Textarea(attrs={"rows": 3}),
        }


class MeistroUzsakymasForm(CarbonFormMixin, forms.ModelForm):
    """What a mechanic may change on an assigned order."""

    class Meta:
        model = Uzsakymas
        fields = ("busena", "pastaba")
        widgets = {"pastaba": forms.Textarea(attrs={"rows": 3})}
