"""PA „Peržiūrėti automobilį“ ir „Sukurti automobilį“ (Viltė Gluoksnytė)."""

import json
import urllib.error
from io import BytesIO
from unittest import mock

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.vehicles import vin_client
from apps.vehicles.models import Automobilis

PASSWORD = "pass"
VIN = "WVWZZZ1KZ6W000001"
VIN_DUOMENYS = vin_client.AutomobilioDuomenys(
    vin=VIN,
    marke="VOLKSWAGEN",
    modelis="Golf",
    pagaminimo_metai=2006,
    kuro_tipas="dyzelis",
)


def vin_sistema(atsakymas):
    """Netikra VIN išorinė sistema."""
    kwargs = (
        {"side_effect": atsakymas}
        if isinstance(atsakymas, Exception)
        else {"return_value": atsakymas}
    )
    return mock.patch.object(vin_client, "patikrinti_vin", **kwargs)


class AutomobiliaiTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.klientas = Klientas.objects.create_user(
            "kl", password=PASSWORD, first_name="Jonas", adresas="Vilnius"
        )
        cls.kitas = Klientas.objects.create_user(
            "kitas", password=PASSWORD, first_name="Ona", adresas="Kaunas"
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
        cls.savas = Automobilis.objects.create(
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


class PerziuretiAutomobiliTests(AutomobiliaiTestBase):
    def test_klientas_mato_tik_savo(self):
        self.login(self.klientas)
        response = self.client.get(reverse("vehicles:car_list"))
        self.assertContains(response, "ABC123")
        self.assertNotContains(response, "XYZ789")
        self.assertEqual(
            self.client.get(
                reverse("vehicles:car_detail", args=[self.svetimas.pk])
            ).status_code,
            404,
        )

    def test_meistras_ir_vadybininkas_mato_visus(self):
        for user in (self.meistras, self.vadybininkas):
            with self.subTest(user=user.username):
                self.login(user)
                response = self.client.get(reverse("vehicles:car_list"))
                self.assertContains(response, "ABC123")
                self.assertContains(response, "XYZ789")
                detail = reverse("vehicles:car_detail", args=[self.svetimas.pk])
                self.assertEqual(self.client.get(detail).status_code, 200)

    def test_meniu_automobiliai_visoms_rolems(self):
        for user in (self.klientas, self.meistras, self.vadybininkas):
            with self.subTest(user=user.username):
                self.login(user)
                response = self.client.get(reverse("main:dashboard"))
                self.assertContains(response, reverse("vehicles:car_list"))

    def test_kurti_gali_tik_vizitu_naudotojas(self):
        self.login(self.meistras)
        self.assertEqual(
            self.client.get(reverse("vehicles:car_create")).status_code, 403
        )
        response = self.client.get(reverse("vehicles:car_list"))
        self.assertNotContains(response, reverse("vehicles:car_create"))
        self.login(self.vadybininkas)
        response = self.client.get(reverse("vehicles:car_list"))
        self.assertContains(response, reverse("vehicles:car_create"))

    def test_perziuroje_nera_vin_tikrinimo(self):
        self.login(self.klientas)
        response = self.client.get(reverse("vehicles:car_detail", args=[self.savas.pk]))
        self.assertNotContains(response, "Tikrinti VIN")


class SukurtiAutomobiliTests(AutomobiliaiTestBase):
    url = reverse("vehicles:car_create")

    def test_klientas_sukuria_su_vin_duomenimis(self):
        self.login(self.klientas)
        with vin_sistema(VIN_DUOMENYS) as patikrinti:
            response = self.client.post(
                self.url, {"vin": VIN.lower(), "valstybinis_nr": "lab 001"}
            )
        patikrinti.assert_called_once_with(VIN)
        car = Automobilis.objects.get(vin=VIN)
        self.assertRedirects(response, reverse("vehicles:car_detail", args=[car.pk]))
        self.assertEqual(car.savininkas, self.klientas)
        self.assertEqual(car.valstybinis_nr, "LAB 001")
        self.assertEqual(
            (car.marke, car.modelis, car.pagaminimo_metai, car.kuro_tipas),
            ("VOLKSWAGEN", "Golf", 2006, "dyzelis"),
        )
        self.assertTrue(car.vin_patikrintas)
        self.assertIsNone(car.vadybininkas)

    def test_ivesti_duomenys_nepakeiciami(self):
        self.login(self.klientas)
        with vin_sistema(VIN_DUOMENYS):
            self.client.post(
                self.url,
                {
                    "vin": VIN,
                    "valstybinis_nr": "LAB001",
                    "marke": "Volkswagen",
                    "modelis": "Golf V",
                    "rida": "210000",
                },
            )
        car = Automobilis.objects.get(vin=VIN)
        self.assertEqual((car.marke, car.modelis), ("Volkswagen", "Golf V"))
        self.assertEqual(car.pagaminimo_metai, 2006)
        self.assertEqual(car.rida, 210000)

    def test_neteisingas_vin_neissaugomas(self):
        self.login(self.klientas)
        klaida = vin_client.VinKlaida("VIN sistema šio VIN neatpažino.")
        with vin_sistema(klaida):
            response = self.client.post(
                self.url, {"vin": VIN, "valstybinis_nr": "LAB001"}
            )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "VIN sistema šio VIN neatpažino.")
        self.assertFalse(Automobilis.objects.filter(vin=VIN).exists())

    def test_vin_sistema_negrazino_modelio(self):
        self.login(self.klientas)
        be_modelio = vin_client.AutomobilioDuomenys(vin=VIN, marke="VOLKSWAGEN")
        with vin_sistema(be_modelio):
            response = self.client.post(
                self.url, {"vin": VIN, "valstybinis_nr": "LAB001"}
            )
        self.assertContains(response, "įveskite patys")
        self.assertFalse(Automobilis.objects.filter(vin=VIN).exists())

    def test_vin_jau_yra(self):
        self.login(self.klientas)
        with vin_sistema(VIN_DUOMENYS) as patikrinti:
            response = self.client.post(
                self.url, {"vin": self.savas.vin, "valstybinis_nr": "LAB001"}
            )
        patikrinti.assert_not_called()
        self.assertContains(response, "jau yra sistemoje")

    def test_privalomi_vin_ir_valstybinis_nr(self):
        self.login(self.klientas)
        with vin_sistema(VIN_DUOMENYS) as patikrinti:
            response = self.client.post(self.url, {})
        patikrinti.assert_not_called()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.context["form"].errors), {"vin", "valstybinis_nr"}
        )

    def test_klientas_nemato_savininko_pasirinkimo(self):
        self.login(self.klientas)
        response = self.client.get(self.url)
        self.assertNotIn("savininkas", response.context["form"].fields)

    def test_vadybininkas_pasirenka_klienta(self):
        self.login(self.vadybininkas)
        response = self.client.get(self.url)
        laukas = response.context["form"].fields["savininkas"]
        self.assertQuerySetEqual(
            laukas.queryset, [self.kitas, self.klientas], ordered=False
        )
        with vin_sistema(VIN_DUOMENYS):
            self.client.post(
                self.url,
                {"savininkas": self.kitas.pk, "vin": VIN, "valstybinis_nr": "LAB001"},
            )
        car = Automobilis.objects.get(vin=VIN)
        self.assertEqual(car.savininkas, self.kitas)
        self.assertEqual(car.vadybininkas, self.vadybininkas)

    def test_vadybininkui_klientas_privalomas(self):
        self.login(self.vadybininkas)
        with vin_sistema(VIN_DUOMENYS):
            response = self.client.post(
                self.url, {"vin": VIN, "valstybinis_nr": "LAB001"}
            )
        self.assertIn("savininkas", response.context["form"].errors)
        self.assertFalse(Automobilis.objects.filter(vin=VIN).exists())


def vpic_atsakymas(**rezultatas):
    return BytesIO(json.dumps({"Results": [rezultatas]}).encode())


class VinSasajosTests(SimpleTestCase):
    def test_netinkamas_formatas_nesiunciamas(self):
        with mock.patch.object(vin_client, "_uzklausa") as uzklausa:
            for vin in ("123", "WVWZZZ1KZ6W00000I", "WVWZZZ1KZ6W0000012"):
                with self.subTest(vin=vin), self.assertRaises(vin_client.VinKlaida):
                    vin_client.patikrinti_vin(vin)
        uzklausa.assert_not_called()

    def test_duomenys_is_vpic(self):
        atsakymas = vpic_atsakymas(
            Make="TOYOTA",
            Model="Prius",
            ModelYear="2015",
            FuelTypePrimary="Gasoline",
            ElectrificationLevel="Strong HEV (Hybrid Electric Vehicle)",
            ErrorCode="1",
        )
        with mock.patch("urllib.request.urlopen", return_value=atsakymas) as urlopen:
            duomenys = vin_client.patikrinti_vin("jtdkn3du0f0000001")
        self.assertIn("/JTDKN3DU0F0000001?format=json", urlopen.call_args.args[0])
        self.assertEqual(
            duomenys,
            vin_client.AutomobilioDuomenys(
                vin="JTDKN3DU0F0000001",
                marke="TOYOTA",
                modelis="Prius",
                pagaminimo_metai=2015,
                kuro_tipas="hibridas",
            ),
        )

    def test_neatpazintas_vin(self):
        atsakymas = vpic_atsakymas(Make="", ErrorCode="7", ErrorText="7 - Manufacturer")
        with (
            mock.patch("urllib.request.urlopen", return_value=atsakymas),
            self.assertRaises(vin_client.VinKlaida),
        ):
            vin_client.patikrinti_vin(VIN)

    def test_sistema_nepasiekiama(self):
        klaida = urllib.error.URLError("timeout")
        with (
            mock.patch("urllib.request.urlopen", side_effect=klaida),
            self.assertRaises(vin_client.VinSistemaNepasiekiama),
        ):
            vin_client.patikrinti_vin(VIN)
