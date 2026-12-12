"""Finansų dalies valdymas – sąskaitų formos (Martynas Matutis)."""

from django import forms

from apps.billing.models import Saskaita
from apps.main.forms import CarbonFormMixin, DateInput


class _SaskaitosForm(CarbonFormMixin, forms.ModelForm):
    def clean(self):
        cleaned = super().clean()
        israsyta = cleaned.get("israsymo_data")
        terminas = cleaned.get("apmokejimo_terminas")
        if israsyta and terminas and terminas < israsyta:
            self.add_error(
                "apmokejimo_terminas",
                "Apmokėjimo terminas negali būti ankstesnis už išrašymo datą.",
            )
        return cleaned


class SaskaitosKurimoForm(_SaskaitosForm):
    """PA „Sukurti sąskaitą“: sumos imamos iš užsakymo, vadybininkas patvirtina datas."""

    class Meta:
        model = Saskaita
        fields = ("israsymo_data", "apmokejimo_terminas")
        widgets = {
            "israsymo_data": DateInput(),
            "apmokejimo_terminas": DateInput(),
        }


class SaskaitosRedagavimoForm(_SaskaitosForm):
    """PA „Redaguoti sąskaitą“: būsena nekeičiama (ją keičia tik apmokėjimas)."""

    class Meta:
        model = Saskaita
        fields = ("israsymo_data", "apmokejimo_terminas", "suma", "pvm_suma")
        widgets = {
            "israsymo_data": DateInput(),
            "apmokejimo_terminas": DateInput(),
        }

    def clean_suma(self):
        suma = self.cleaned_data["suma"]
        if suma <= 0:
            raise forms.ValidationError("Suma turi būti didesnė už 0.")
        return suma

    def clean_pvm_suma(self):
        pvm = self.cleaned_data["pvm_suma"]
        if pvm < 0:
            raise forms.ValidationError("PVM suma negali būti neigiama.")
        return pvm


class SaskaituPaieskaForm(CarbonFormMixin, forms.Form):
    """PA „Peržiūrėti sąskaitą“: neprivalomas filtravimas pagal paieškos kriterijus."""

    q = forms.CharField(
        label="Paieška",
        required=False,
        widget=forms.TextInput(
            attrs={"placeholder": "Sąskaitos / užsakymo Nr., klientas, valst. Nr."}
        ),
    )
    busena = forms.ChoiceField(
        label="Būsena",
        required=False,
        choices=[("", "Visos"), *Saskaita.Busena.choices],
    )
    data_nuo = forms.DateField(label="Išrašyta nuo", required=False, widget=DateInput())
    data_iki = forms.DateField(label="Išrašyta iki", required=False, widget=DateInput())

    def clean(self):
        cleaned = super().clean()
        nuo, iki = cleaned.get("data_nuo"), cleaned.get("data_iki")
        if nuo and iki and nuo > iki:
            self.add_error("data_iki", "Data „iki“ negali būti ankstesnė už „nuo“.")
        return cleaned
