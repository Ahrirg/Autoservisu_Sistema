import datetime as dt

from django import forms

from apps.main.forms import CarbonFormMixin, DateInput, TimeInput
from apps.vehicles.models import Automobilis, Vizitas
from apps.vehicles.vin_client import AutomobilioDuomenys, normalizuoti_vin


class AutomobilisForm(CarbonFormMixin, forms.ModelForm):
    """PA „Sukurti automobilį“ (Viltė Gluoksnytė).

    Naudotojas įveda VIN ir valstybinį Nr.; markę, modelį, metus ir kuro tipą
    grąžina VIN išorinė sistema, jei jų neįvedė pats (``06_…`` P7).
    Vadybininkas pasirenka klientą – automobilio savininką (P20).
    """

    is_vin_sistemos = ("marke", "modelis", "pagaminimo_metai", "kuro_tipas")

    class Meta:
        model = Automobilis
        fields = (
            "savininkas",
            "vin",
            "valstybinis_nr",
            "marke",
            "modelis",
            "pagaminimo_metai",
            "rida",
            "kuro_tipas",
        )
        labels = {"savininkas": "Klientas (savininkas)"}

    def __init__(self, *args, klientai=None, **kwargs):
        super().__init__(*args, **kwargs)
        if klientai is None:
            # kuria klientas – savininkas jis pats (nustato vaizdas)
            del self.fields["savininkas"]
        else:
            field = self.fields["savininkas"]
            assert isinstance(field, forms.ModelChoiceField)
            field.queryset = klientai
        for name in self.is_vin_sistemos:
            self.fields[name].required = False

    def clean_vin(self):
        vin = normalizuoti_vin(self.cleaned_data["vin"])
        if Automobilis.objects.filter(vin=vin).exists():
            raise forms.ValidationError("Automobilis su tokiu VIN jau yra sistemoje.")
        return vin

    def clean_valstybinis_nr(self):
        return self.cleaned_data["valstybinis_nr"].strip().upper()

    def papildyti_is_vin_sistemos(self, duomenys: AutomobilioDuomenys) -> bool:
        """Neįvesti laukai – iš VIN sistemos. Grąžina False, jei trūksta privalomų."""
        automobilis = self.instance
        for name in self.is_vin_sistemos:
            if getattr(automobilis, name) in (None, ""):
                setattr(automobilis, name, getattr(duomenys, name) or None)
        for name in ("marke", "modelis"):  # DDL: NOT NULL
            if not getattr(automobilis, name):
                self.add_error(
                    name, "VIN sistema šio duomens negrąžino – įveskite patys."
                )
        return not self.errors


class VizitasForm(CarbonFormMixin, forms.ModelForm):
    """PA „Sukurti / Redaguoti vizitą“ (Lukas Dargevičius).

    Klientas renkasi tik savo automobilius – vizito klientas visada
    automobilio savininkas (``06_…`` P10, P55).
    """

    class Meta:
        model = Vizitas
        fields = ("automobilis", "data", "laikas", "problemos_aprasymas", "busena")
        widgets = {
            "data": DateInput(),
            "laikas": TimeInput(),
            "problemos_aprasymas": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, cars=None, gali_atsaukti=False, **kwargs):
        super().__init__(*args, **kwargs)
        if cars is not None:
            field = self.fields["automobilis"]
            assert isinstance(field, forms.ModelChoiceField)
            field.queryset = cars
        if gali_atsaukti:
            # Komandos sprendimas (06_… P66): klientas redagavimo lange gali
            # pakeisti būseną tik į „Atšauktas“ (kitas būsenas nustato sistema).
            field = self.fields["busena"]
            assert isinstance(field, forms.ChoiceField)
            field.choices = [
                (self.instance.busena, self.instance.get_busena_display()),
                (Vizitas.Busena.ATSAUKTAS, Vizitas.Busena.ATSAUKTAS.label),
            ]
            field.required = False
        else:
            del self.fields["busena"]

    def clean_busena(self):
        # Nepasirinkta – būsena nekeičiama
        return self.cleaned_data.get("busena") or self.instance.busena

    def clean_data(self):
        data = self.cleaned_data["data"]
        nepakeista = self.instance.pk and data == self.instance.data
        if not nepakeista and data < dt.date.today():
            raise forms.ValidationError("Vizito data negali būti praėjusi.")
        return data

    def laikas_laisvas(self) -> bool:
        """[Laikas laisvas] / [Laikas užimtas] (sekų diagrama).

        PRIELAIDA (``06_…`` P65): laikas užimtas, jei tą pačią datą ir laiką
        jau yra kitas neatšauktas vizitas. Atšauktas vizitas laiko neužima.
        """
        if self.cleaned_data.get("busena") == Vizitas.Busena.ATSAUKTAS:
            return True
        uzimta = Vizitas.objects.filter(
            data=self.cleaned_data["data"], laikas=self.cleaned_data["laikas"]
        ).exclude(busena=Vizitas.Busena.ATSAUKTAS)
        if self.instance.pk:
            uzimta = uzimta.exclude(pk=self.instance.pk)
        if uzimta.exists():
            self.add_error("laikas", "Šis laikas užimtas – pasirinkite kitą.")
            return False
        return True
