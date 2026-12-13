"""PA „Sukurti / Redaguoti / Peržiūrėti darbuotoją“ ir „Prisijungti“ (Kristupas Paulauskas)."""

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Naudotojas, Vadybininkas

PASSWORD = "pass"
NAUJAS_SLAPTAZODIS = "Sudetingas-Slaptazodis-42"


def meistro_duomenys(**overrides):
    data = {
        "first_name": "Petras",
        "last_name": "Petraitis",
        "email": "petras@example.com",
        "username": "petras",
        "password1": NAUJAS_SLAPTAZODIS,
        "password2": NAUJAS_SLAPTAZODIS,
        "kvalifikacija": "Elektrika",
        "darbo_stazas": "4",
        "valandinis_ikainis": "28.50",
        "idarbinimo_data": "2024-03-01",
        "max_uzsakymu_skaicius": "3",
    }
    data.update(overrides)
    return data


class DarbuotojuTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.vadybininkas = Vadybininkas.objects.create_user(
            "vad",
            email="vad@example.com",
            password=PASSWORD,
            first_name="Vida",
            last_name="Vadybininkaitė",
            idarbinimo_data="2021-01-01",
            atlyginimas=2000,
            darbo_telefonas="+37060000000",
        )
        cls.meistras = Meistras.objects.create_user(
            "meist",
            email="meist@example.com",
            password=PASSWORD,
            first_name="Mantas",
            last_name="Meistraitis",
            kvalifikacija="Variklių remontas",
            valandinis_ikainis=30,
            idarbinimo_data="2022-01-01",
        )
        cls.klientas = Klientas.objects.create_user(
            "kl", email="kl@example.com", password=PASSWORD, adresas="Vilnius"
        )

    def login(self, user):
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))


class TeisesTests(DarbuotojuTestBase):
    def test_tik_vadybininkas(self):
        urls = [
            reverse("accounts:employee_list"),
            reverse("accounts:employee_create"),
            reverse("accounts:employee_detail", args=[self.meistras.pk]),
            reverse("accounts:employee_edit", args=[self.meistras.pk]),
        ]
        for user in (self.meistras, self.klientas):
            self.login(user)
            for url in urls:
                with self.subTest(user=user.username, url=url):
                    self.assertEqual(self.client.get(url).status_code, 403)


class PerziuretiDarbuotojaTests(DarbuotojuTestBase):
    url = reverse("accounts:employee_list")

    def setUp(self):
        self.login(self.vadybininkas)

    def test_sarase_visi_darbuotojai_be_klientu(self):
        response = self.client.get(self.url)
        darbuotojai = list(response.context["darbuotojai"])
        self.assertIn(self.meistras.pk, [d.pk for d in darbuotojai])
        self.assertIn(self.vadybininkas.pk, [d.pk for d in darbuotojai])
        self.assertNotIn(self.klientas.pk, [d.pk for d in darbuotojai])
        self.assertContains(response, "Vadybininkas")

    def test_paieska(self):
        response = self.client.get(self.url, {"q": "mantas"})
        self.assertEqual(
            [d.pk for d in response.context["darbuotojai"]], [self.meistras.pk]
        )
        response = self.client.get(self.url, {"pareigos": "Vadybininkas"})
        self.assertEqual(
            [d.pk for d in response.context["darbuotojai"]], [self.vadybininkas.pk]
        )
        response = self.client.get(self.url, {"kvalifikacija": "variklių"})
        self.assertEqual(
            [d.pk for d in response.context["darbuotojai"]], [self.meistras.pk]
        )

    def test_paieska_nerasta(self):
        response = self.client.get(self.url, {"q": "nera-tokio"})
        self.assertContains(response, "Darbuotojų pagal kriterijus nerasta")

    def test_perziura(self):
        response = self.client.get(
            reverse("accounts:employee_detail", args=[self.meistras.pk])
        )
        self.assertContains(response, "Variklių remontas")
        self.assertContains(
            response, reverse("accounts:employee_edit", args=[self.meistras.pk])
        )

    def test_vadybininko_perziura_be_redagavimo(self):
        response = self.client.get(
            reverse("accounts:employee_detail", args=[self.vadybininkas.pk])
        )
        self.assertContains(response, "+37060000000")
        self.assertNotContains(
            response, reverse("accounts:employee_edit", args=[self.vadybininkas.pk])
        )

    def test_klientas_nera_darbuotojas(self):
        response = self.client.get(
            reverse("accounts:employee_detail", args=[self.klientas.pk])
        )
        self.assertEqual(response.status_code, 404)


class SukurtiDarbuotojaTests(DarbuotojuTestBase):
    url = reverse("accounts:employee_create")

    def setUp(self):
        self.login(self.vadybininkas)

    def test_forma_be_pareigu_pasirinkimo(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'name="tipas"')
        self.assertNotContains(response, 'name="atlyginimas"')
        self.assertContains(response, 'name="kvalifikacija"')
        self.assertContains(response, 'name="password1"')

    def test_sukuriamas_meistras(self):
        response = self.client.post(self.url, meistro_duomenys())
        meistras = Meistras.objects.get(username="petras")
        self.assertRedirects(
            response, reverse("accounts:employee_detail", args=[meistras.pk])
        )
        self.assertEqual(meistras.kvalifikacija, "Elektrika")
        self.assertFalse(meistras.uzimtas)
        self.assertEqual(
            meistras.administruojantis_vadybininkas_id, self.vadybininkas.pk
        )
        # Sukurtas meistras gali prisijungti (PA „Prisijungti“)
        self.client.logout()
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "petras", "password": NAUJAS_SLAPTAZODIS},
        )
        self.assertRedirects(response, reverse("main:dashboard"))

    def test_vadybininko_sukurti_negalima(self):
        self.client.post(self.url, meistro_duomenys(tipas="Vadybininkas"))
        naudotojas = Naudotojas.objects.get(username="petras")
        self.assertEqual(naudotojas.tipas, "Meistras")
        self.assertEqual(Vadybininkas.objects.count(), 1)

    def test_neteisingi_duomenys(self):
        cases = {
            "kvalifikacija": meistro_duomenys(kvalifikacija=""),
            "idarbinimo_data": meistro_duomenys(idarbinimo_data=""),
            "password2": meistro_duomenys(password2="kitas"),
            "email": meistro_duomenys(email="kl@example.com"),
            "username": meistro_duomenys(username="kl"),
            "max_uzsakymu_skaicius": meistro_duomenys(max_uzsakymu_skaicius="0"),
        }
        for laukas, data in cases.items():
            with self.subTest(laukas=laukas):
                response = self.client.post(self.url, data)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Darbuotojas nesukurtas")
                self.assertFalse(
                    Naudotojas.objects.filter(
                        username=data["username"], tipas="Meistras"
                    ).exists()
                )


class RedaguotiDarbuotojaTests(DarbuotojuTestBase):
    def setUp(self):
        self.login(self.vadybininkas)
        self.url = reverse("accounts:employee_edit", args=[self.meistras.pk])

    def duomenys(self, **overrides):
        data = meistro_duomenys(
            username="meist", email="meist@example.com", **overrides
        )
        del data["password1"], data["password2"]
        return data

    def test_redagavimas(self):
        response = self.client.post(self.url, self.duomenys(kvalifikacija="Kėbulas"))
        self.assertRedirects(
            response, reverse("accounts:employee_detail", args=[self.meistras.pk])
        )
        self.meistras.refresh_from_db()
        self.assertEqual(self.meistras.kvalifikacija, "Kėbulas")
        self.assertEqual(self.meistras.first_name, "Petras")
        self.assertEqual(self.meistras.tipas, "Meistras")
        # Slaptažodis nepakito
        self.assertTrue(self.meistras.check_password(PASSWORD))

    def test_neteisingi_duomenys_neissaugomi(self):
        response = self.client.post(self.url, self.duomenys(kvalifikacija=""))
        self.assertContains(response, "Pakeitimai neišsaugoti")
        self.meistras.refresh_from_db()
        self.assertEqual(self.meistras.kvalifikacija, "Variklių remontas")

    def test_pareigu_keisti_negalima(self):
        self.client.post(self.url, self.duomenys(tipas="Vadybininkas"))
        self.meistras.refresh_from_db()
        self.assertEqual(self.meistras.tipas, "Meistras")

    def test_vadybininko_redaguoti_negalima(self):
        url = reverse("accounts:employee_edit", args=[self.vadybininkas.pk])
        self.assertEqual(self.client.get(url).status_code, 404)


class PrisijungtiTests(DarbuotojuTestBase):
    def test_neteisingi_duomenys(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "meist", "password": "blogas"}
        )
        self.assertContains(response, "Neteisingas vardas arba slaptažodis")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_teisingi_duomenys(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "meist", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("main:dashboard"))
