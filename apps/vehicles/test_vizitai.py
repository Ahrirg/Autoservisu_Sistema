"""PA „Sukurti / Peržiūrėti / Redaguoti vizitą“ (Lukas Dargevičius)."""

import datetime as dt

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.vehicles.models import Automobilis, Vizitas

PASSWORD = "pass"
RYTOJ = dt.date.today() + dt.timedelta(days=1)


class VizitaiTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.klientas = Klientas.objects.create_user(
            "kl", password=PASSWORD, adresas="Vilnius"
        )
        cls.kitas = Klientas.objects.create_user(
            "kitas", password=PASSWORD, adresas="Kaunas"
        )
        cls.vadybininkas = Vadybininkas.objects.create_user(
            "vad",
            password=PASSWORD,
            idarbinimo_data="2021-01-01",
            atlyginimas=2000,
            darbo_telefonas="+37060000000",
        )
        cls.meistras = Meistras.objects.create_user(
            "meist",
            password=PASSWORD,
            kvalifikacija="Variklių remontas",
            valandinis_ikainis=30,
        )
        cls.auto = Automobilis.objects.create(
            savininkas=cls.klientas,
            vin="WAUZZZ8V0JA000001",
            valstybinis_nr="ABC123",
            marke="Audi",
            modelis="A3",
        )
        cls.svetimas = Automobilis.objects.create(
            savininkas=cls.kitas,
            vin="WBA00000000000002",
            valstybinis_nr="XYZ789",
            marke="BMW",
            modelis="320",
        )

    def login(self, user):
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))

    def duomenys(self, **kwargs):
        return {
            "automobilis": self.auto.pk,
            "data": RYTOJ.isoformat(),
            "laikas": "09:30",
            "problemos_aprasymas": "Barška",
            **kwargs,
        }


class SukurtiVizitaTests(VizitaiTestBase):
    url = reverse("vehicles:visit_create")

    def test_sukuriamas_ir_atidaroma_perziura(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys())
        vizitas = Vizitas.objects.get()
        self.assertRedirects(
            response, reverse("vehicles:visit_detail", args=[vizitas.pk])
        )
        self.assertEqual(vizitas.busena, Vizitas.Busena.SUPLANUOTAS)
        self.assertEqual(vizitas.klientas, self.klientas)
        self.assertIsNone(vizitas.vadybininkas)

    def test_vadybininkas_pazymimas_kaip_kurejas(self):
        self.login(self.vadybininkas)
        self.client.post(self.url, self.duomenys(automobilis=self.svetimas.pk))
        vizitas = Vizitas.objects.get()
        self.assertEqual(vizitas.vadybininkas, self.vadybininkas)
        self.assertEqual(vizitas.klientas, self.kitas)

    def test_laikas_uzimtas(self):
        Vizitas.objects.create(automobilis=self.svetimas, data=RYTOJ, laikas="09:30")
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys())
        self.assertContains(response, "Šis laikas užimtas")
        self.assertEqual(Vizitas.objects.count(), 1)

    def test_atsaukto_vizito_laikas_laisvas(self):
        Vizitas.objects.create(
            automobilis=self.svetimas,
            data=RYTOJ,
            laikas="09:30",
            busena=Vizitas.Busena.ATSAUKTAS,
        )
        self.login(self.klientas)
        self.client.post(self.url, self.duomenys())
        self.assertEqual(Vizitas.objects.count(), 2)

    def test_neteisingi_duomenys(self):
        self.login(self.klientas)
        vakar = dt.date.today() - dt.timedelta(days=1)
        response = self.client.post(self.url, self.duomenys(data=vakar.isoformat()))
        self.assertContains(response, "negali būti praėjusi")
        response = self.client.post(
            self.url, self.duomenys(automobilis=self.svetimas.pk)
        )
        self.assertContains(response, 'class="form-error"')
        self.assertFalse(Vizitas.objects.exists())

    def test_meistras_negali(self):
        self.login(self.meistras)
        self.assertEqual(self.client.get(self.url).status_code, 403)


class RedaguotiVizitaTests(VizitaiTestBase):
    def setUp(self):
        self.vizitas = Vizitas.objects.create(
            automobilis=self.auto, data=RYTOJ, laikas="09:30"
        )
        self.url = reverse("vehicles:visit_edit", args=[self.vizitas.pk])

    def test_issaugoma_ir_grizta_i_perziura(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(laikas="11:00"))
        self.assertRedirects(
            response, reverse("vehicles:visit_detail", args=[self.vizitas.pk])
        )
        self.vizitas.refresh_from_db()
        self.assertEqual(self.vizitas.laikas, dt.time(11, 0))

    def test_tas_pats_laikas_nelaikomas_uzimtu(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(problemos_aprasymas="Kita"))
        self.assertEqual(response.status_code, 302)

    def test_laikas_uzimtas(self):
        Vizitas.objects.create(automobilis=self.svetimas, data=RYTOJ, laikas="11:00")
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(laikas="11:00"))
        self.assertContains(response, "Šis laikas užimtas")
        self.vizitas.refresh_from_db()
        self.assertEqual(self.vizitas.laikas, dt.time(9, 30))

    def test_svetimo_vizito_redaguoti_negalima(self):
        self.login(self.kitas)
        self.assertEqual(self.client.get(self.url).status_code, 404)


class PerziuretiVizitaTests(VizitaiTestBase):
    def test_nera_atsaukimo_mygtuko(self):
        vizitas = Vizitas.objects.create(
            automobilis=self.auto, data=RYTOJ, laikas="09:30"
        )
        self.login(self.klientas)
        response = self.client.get(reverse("vehicles:visit_detail", args=[vizitas.pk]))
        self.assertNotContains(response, "Atšaukti vizitą")
        self.assertContains(response, reverse("vehicles:visit_edit", args=[vizitas.pk]))


class AtsauktiVizitaRedaguojantTests(VizitaiTestBase):
    """Komandos sprendimas P66: klientas keičia būseną į „Atšauktas“."""

    def setUp(self):
        self.vizitas = Vizitas.objects.create(
            automobilis=self.auto, data=RYTOJ, laikas="09:30"
        )
        self.url = reverse("vehicles:visit_edit", args=[self.vizitas.pk])

    def test_klientas_pakeicia_busena_i_atsaukta(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(busena="atsauktas"))
        self.assertRedirects(
            response, reverse("vehicles:visit_detail", args=[self.vizitas.pk])
        )
        self.vizitas.refresh_from_db()
        self.assertEqual(self.vizitas.busena, Vizitas.Busena.ATSAUKTAS)
        self.assertTrue(Vizitas.objects.filter(pk=self.vizitas.pk).exists())

    def test_atsaukiant_laiko_uzimtumas_netikrinamas(self):
        Vizitas.objects.create(automobilis=self.svetimas, data=RYTOJ, laikas="11:00")
        self.login(self.klientas)
        self.client.post(self.url, self.duomenys(laikas="11:00", busena="atsauktas"))
        self.vizitas.refresh_from_db()
        self.assertEqual(self.vizitas.busena, Vizitas.Busena.ATSAUKTAS)

    def test_kitos_busenos_klientas_nustatyti_negali(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(busena="atliktas"))
        self.assertContains(response, 'class="form-error"')
        self.vizitas.refresh_from_db()
        self.assertEqual(self.vizitas.busena, Vizitas.Busena.SUPLANUOTAS)

    def test_atlikto_vizito_atsaukti_negalima(self):
        self.vizitas.busena = Vizitas.Busena.ATLIKTAS
        self.vizitas.save()
        self.login(self.klientas)
        response = self.client.get(self.url)
        self.assertNotIn("busena", response.context["form"].fields)

    def test_vadybininkas_busenos_lauko_nemato(self):
        self.login(self.vadybininkas)
        response = self.client.get(self.url)
        self.assertNotIn("busena", response.context["form"].fields)

    def test_kuriant_busenos_lauko_nera(self):
        self.login(self.klientas)
        response = self.client.get(reverse("vehicles:visit_create"))
        self.assertNotIn("busena", response.context["form"].fields)
