"""PA „Įvesti dalį“ ir „Redaguoti dalies likutį“ (Viltė Gluoksnytė)."""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.inventory.models import Dalis

PASSWORD = "pass"
DUOMENYS = {
    "pavadinimas": "Tepalo filtras",
    "gamintojas": "MANN",
    "katalogo_nr": " W712/95 ",
    "kaina": "8.50",
    "likutis": "10",
    "minimalus_likutis": "3",
    "vieta": "A-1",
}


class DaliesTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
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
        cls.klientas = Klientas.objects.create_user(
            "kl", password=PASSWORD, adresas="Vilnius"
        )
        cls.dalis = Dalis.objects.create(
            vadybininkas=cls.vadybininkas,
            pavadinimas="Oro filtras",
            katalogo_nr="C27009",
            kaina=Decimal("12.00"),
            likutis=5,
            minimalus_likutis=2,
        )

    def login(self, user):
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))


class IvestiDaliTests(DaliesTestBase):
    url = reverse("inventory:part_create")

    def test_tik_vadybininkas(self):
        for user in (self.meistras, self.klientas):
            with self.subTest(user=user.username):
                self.login(user)
                self.assertEqual(self.client.get(self.url).status_code, 403)
                self.assertEqual(self.client.post(self.url, DUOMENYS).status_code, 403)

    def test_teisingi_duomenys_issaugomi(self):
        self.login(self.vadybininkas)
        response = self.client.post(self.url, DUOMENYS)
        dalis = Dalis.objects.get(katalogo_nr="W712/95")
        # po įvedimo – Dalies peržiūros langas
        self.assertRedirects(
            response, reverse("inventory:part_detail", args=[dalis.pk])
        )
        self.assertEqual(dalis.vadybininkas, self.vadybininkas)
        self.assertEqual((dalis.kaina, dalis.likutis), (Decimal("8.50"), 10))
        self.assertIsNone(dalis.prognozuojamas_poreikis)

    def test_neteisingi_duomenys_neissaugomi(self):
        self.login(self.vadybininkas)
        blogi = {**DUOMENYS, "pavadinimas": "", "kaina": "-1", "likutis": "-5"}
        response = self.client.post(self.url, blogi)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.context["form"].errors), {"pavadinimas", "kaina", "likutis"}
        )
        self.assertContains(response, "Dalis neišsaugota")
        self.assertFalse(Dalis.objects.filter(katalogo_nr="W712/95").exists())

    def test_katalogo_nr_unikalus(self):
        self.login(self.vadybininkas)
        response = self.client.post(self.url, {**DUOMENYS, "katalogo_nr": "C27009"})
        self.assertIn("katalogo_nr", response.context["form"].errors)
        self.assertEqual(Dalis.objects.filter(katalogo_nr="C27009").count(), 1)


class RedaguotiDaliesLikutiTests(DaliesTestBase):
    def url(self):
        return reverse("inventory:part_edit", args=[self.dalis.pk])

    def test_meistras_keicia_tik_likuti(self):
        self.login(self.meistras)
        response = self.client.post(
            self.url(), {"likutis": "7", "kaina": "99", "pavadinimas": "Kita"}
        )
        self.assertRedirects(
            response, reverse("inventory:part_detail", args=[self.dalis.pk])
        )
        self.dalis.refresh_from_db()
        self.assertEqual(self.dalis.likutis, 7)
        self.assertEqual(self.dalis.kaina, Decimal("12.00"))
        self.assertEqual(self.dalis.pavadinimas, "Oro filtras")

    def test_vadybininkas_redaguoja_duomenis(self):
        self.login(self.vadybininkas)
        response = self.client.post(
            self.url(), {**DUOMENYS, "katalogo_nr": "C27009", "likutis": "0"}
        )
        self.assertRedirects(
            response, reverse("inventory:part_detail", args=[self.dalis.pk])
        )
        self.dalis.refresh_from_db()
        self.assertEqual(
            (self.dalis.pavadinimas, self.dalis.likutis), ("Tepalo filtras", 0)
        )

    def test_neteisingas_likutis(self):
        self.login(self.meistras)
        response = self.client.post(self.url(), {"likutis": "-1"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("likutis", response.context["form"].errors)
        self.dalis.refresh_from_db()
        self.assertEqual(self.dalis.likutis, 5)

    def test_klientui_draudziama(self):
        self.login(self.klientas)
        self.assertEqual(self.client.get(self.url()).status_code, 403)
