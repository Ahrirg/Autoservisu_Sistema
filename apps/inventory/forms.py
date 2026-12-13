from django import forms

from apps.inventory.models import Dalis
from apps.main.forms import CarbonFormMixin


class DalisForm(CarbonFormMixin, forms.ModelForm):
    """PA „Įvesti dalį“ / „Redaguoti dalies likutį“ (Viltė Gluoksnytė).

    ``prognozuojamas_poreikis`` rašo tik prognozavimas, ``vadybininkas`` –
    nustato vaizdas.
    """

    class Meta:
        model = Dalis
        fields = (
            "pavadinimas",
            "gamintojas",
            "katalogo_nr",
            "kaina",
            "likutis",
            "minimalus_likutis",
            "vieta",
        )

    def clean_katalogo_nr(self):
        return self.cleaned_data["katalogo_nr"].strip()

    def clean_kaina(self):
        kaina = self.cleaned_data["kaina"]
        if kaina is not None and kaina < 0:
            raise forms.ValidationError("Kaina negali būti neigiama.")
        return kaina


class LikutisForm(CarbonFormMixin, forms.ModelForm):
    """Meistras redaguoja tik dalies likutį."""

    class Meta:
        model = Dalis
        fields = ("likutis",)
