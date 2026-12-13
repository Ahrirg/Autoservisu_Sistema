"""PA „Redaguoti paskyrą“ ir „Šalinti paskyrą“ (Lukas Dargevičius)."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Naudotojas, Vadybininkas
from apps.orders.models import Uzsakymas
from apps.vehicles.models import Automobilis, Vizitas

PASSWORD = "pass"


class PaskyraTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.klientas = Klientas.objects.create_user(
            "kl",
            email="kl@example.com",
            password=PASSWORD,
            first_name="Jonas",
            last_name="Jonaitis",
            adresas="Vilnius",
        )
        cls.vadybininkas = Vadybininkas.objects.create_user(
            "vad",
            email="vad@example.com",
            password=PASSWORD,
            first_name="Vida",
            last_name="Vadybė",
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

    def login(self, user):
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))


class RedaguotiPaskyraTests(PaskyraTestBase):
    url = reverse("accounts:profile_edit")

    def duomenys(self, **kwargs):
        return {
            "first_name": "Petras",
            "last_name": "Petraitis",
            "email": "petras@example.com",
            "username": "kl",
            "adresas": "Kaunas",
            "sutinka_gauti_pranesimus": "on",
            **kwargs,
        }

    def test_klientas_issaugo_ir_grizta_i_perziura(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys())
        self.assertRedirects(response, reverse("accounts:profile"))
        self.klientas.refresh_from_db()
        self.assertEqual(self.klientas.first_name, "Petras")
        self.assertEqual(self.klientas.adresas, "Kaunas")
        self.assertTrue(self.klientas.sutinka_gauti_pranesimus)

    def test_neteisingi_duomenys(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(email="ne-pastas"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Neteisingi paskyros duomenys.")
        self.klientas.refresh_from_db()
        self.assertEqual(self.klientas.first_name, "Jonas")

    def test_uzimtas_el_pastas(self):
        self.login(self.klientas)
        response = self.client.post(self.url, self.duomenys(email="VAD@example.com"))
        self.assertContains(response, "Šis el. paštas jau užimtas.")

    def test_vadybininkas_keicia_darbo_telefona(self):
        self.login(self.vadybininkas)
        response = self.client.post(
            self.url,
            {
                "first_name": "Vida",
                "last_name": "Vadybė",
                "email": "vad@example.com",
                "username": "vad",
                "darbo_telefonas": "+37061111111",
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        self.vadybininkas.refresh_from_db()
        self.assertEqual(self.vadybininkas.darbo_telefonas, "+37061111111")
        self.assertEqual(self.vadybininkas.atlyginimas, 2000)

    def test_meistras_negali(self):
        self.login(self.meistras)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        profile = self.client.get(reverse("accounts:profile"))
        self.assertNotContains(profile, reverse("accounts:profile_edit"))
        self.assertNotContains(profile, reverse("accounts:profile_delete"))


class SalintiPaskyraTests(PaskyraTestBase):
    url = reverse("accounts:profile_delete")

    def test_neteisingas_slaptazodis(self):
        self.login(self.klientas)
        response = self.client.post(self.url, {"password": "blogas"})
        self.assertContains(response, "Neteisingas slaptažodis.")
        self.assertTrue(Naudotojas.objects.filter(pk=self.klientas.pk).exists())

    def test_teisingas_slaptazodis_pasalina_ir_atjungia(self):
        self.login(self.klientas)
        response = self.client.post(self.url, {"password": PASSWORD}, follow=True)
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertContains(response, "Paskyra sėkmingai pašalinta.")
        self.assertFalse(Naudotojas.objects.filter(pk=self.klientas.pk).exists())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_meistras_negali(self):
        self.login(self.meistras)
        self.assertEqual(
            self.client.post(self.url, {"password": PASSWORD}).status_code, 403
        )
        self.assertTrue(Naudotojas.objects.filter(pk=self.meistras.pk).exists())

    def test_automobiliai_ir_vizitai_pasalinami_kartu(self):
        auto = Automobilis.objects.create(
            savininkas=self.klientas,
            vin="WAUZZZ8V0JA000001",
            valstybinis_nr="ABC123",
            marke="Audi",
            modelis="A3",
        )
        Vizitas.objects.create(automobilis=auto, data="2030-01-01", laikas="09:00")
        self.login(self.klientas)
        self.client.post(self.url, {"password": PASSWORD})
        self.assertFalse(Automobilis.objects.filter(pk=auto.pk).exists())
        self.assertFalse(Vizitas.objects.exists())


class SalintiPaskyraSuUzsakymaisTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def test_su_uzsakymais_pasalinti_negalima(self):
        uzsakymas = Uzsakymas.objects.select_related("vizitas__automobilis")[0]
        klientas = uzsakymas.vizitas.automobilis.savininkas
        self.assertTrue(self.client.login(username=klientas.username, password="pass"))
        response = self.client.post(
            reverse("accounts:profile_delete"), {"password": "pass"}
        )
        self.assertContains(response, "Paskyros pašalinti negalima")
        self.assertTrue(Naudotojas.objects.filter(pk=klientas.pk).exists())
        self.assertTrue(Uzsakymas.objects.filter(pk=uzsakymas.pk).exists())
