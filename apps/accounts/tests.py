"""PA „Registruotis“ (Martynas Matutis)."""

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Naudotojas, Vadybininkas

PASSWORD = "Sudetingas-Slaptazodis-42"


def registracijos_duomenys(**overrides):
    data = {
        "paskyros_tipas": "klientas",
        "username": "jonas",
        "first_name": "Jonas",
        "last_name": "Jonaitis",
        "email": "jonas@example.com",
        "password1": PASSWORD,
        "password2": PASSWORD,
        "adresas": "Gedimino pr. 1, Vilnius",
    }
    data.update(overrides)
    return data


class RegistracijaTests(TestCase):
    url = reverse("accounts:register")

    def test_forma_su_paskyros_tipu(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'name="paskyros_tipas"')
        self.assertContains(response, 'value="vadybininkas"')
        self.assertContains(response, "Kliento duomenys")

    def test_kliento_registracija(self):
        response = self.client.post(self.url, registracijos_duomenys(), follow=True)
        # Po registracijos – atgal į Prisijungimo langą, naudotojas neprijungiamas
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertContains(response, "Registracija sėkminga")
        self.assertNotIn("_auth_user_id", self.client.session)
        klientas = Klientas.objects.get(username="jonas")
        self.assertEqual(klientas.adresas, "Gedimino pr. 1, Vilnius")
        self.assertFalse(hasattr(klientas, "vadybininkas"))

    def test_po_registracijos_prisijungus_pagrindinis_langas(self):
        self.client.post(self.url, registracijos_duomenys())
        response = self.client.post(
            reverse("accounts:login"), {"username": "jonas", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("main:dashboard"))

    def test_vadybininko_registracija(self):
        data = registracijos_duomenys(
            paskyros_tipas="vadybininkas",
            adresas="",
            idarbinimo_data="2025-01-15",
            atlyginimas="2000.00",
            darbo_telefonas="+37060000000",
        )
        response = self.client.post(self.url, data)
        self.assertRedirects(response, reverse("accounts:login"))
        vadybininkas = Vadybininkas.objects.get(username="jonas")
        self.assertEqual(vadybininkas.darbo_telefonas, "+37060000000")
        self.assertFalse(Klientas.objects.filter(username="jonas").exists())

    def test_klientui_adresas_privalomas(self):
        response = self.client.post(self.url, registracijos_duomenys(adresas=""))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Neteisingi registracijos duomenys")
        self.assertFalse(Naudotojas.objects.filter(username="jonas").exists())

    def test_vadybininkui_privalomi_darbo_duomenys(self):
        data = registracijos_duomenys(paskyros_tipas="vadybininkas")
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Naudotojas.objects.filter(username="jonas").exists())

    def test_neteisingi_duomenys(self):
        data = registracijos_duomenys(password2="kitas", email="ne-el-pastas")
        response = self.client.post(self.url, data)
        self.assertContains(response, "Neteisingi registracijos duomenys")
        self.assertContains(response, "Slaptažodžiai nesutampa.")
        self.assertFalse(Naudotojas.objects.filter(username="jonas").exists())

    def test_paskyra_jau_egzistuoja_pagal_varda(self):
        Klientas.objects.create_user(
            "jonas", "kitas@example.com", PASSWORD, adresas="Vilnius"
        )
        response = self.client.post(self.url, registracijos_duomenys())
        self.assertContains(response, "Paskyra jau egzistuoja.")
        self.assertEqual(Naudotojas.objects.filter(username="jonas").count(), 1)

    def test_el_pastas_uzimtas(self):
        Klientas.objects.create_user(
            "kitas", "Jonas@Example.com", PASSWORD, adresas="Vilnius"
        )
        response = self.client.post(self.url, registracijos_duomenys())
        self.assertContains(response, "Paskyra jau egzistuoja.")
        self.assertContains(response, "Šis el. paštas jau užimtas.")
        self.assertFalse(Naudotojas.objects.filter(username="jonas").exists())

    def test_prisijungusiam_nukreipia_i_pagrindini(self):
        Klientas.objects.create_user(
            "jonas", "jonas@example.com", PASSWORD, adresas="Vilnius"
        )
        self.client.login(username="jonas", password=PASSWORD)
        self.assertRedirects(self.client.get(self.url), reverse("main:dashboard"))
