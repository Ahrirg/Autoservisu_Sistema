"""PA „Registruotis“ (Martynas Matutis)."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Vadybininkas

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
        self.assertRedirects(response, reverse("main:dashboard"))
        self.assertContains(response, "Registracija sėkminga")
        klientas = Klientas.objects.get(user__username="jonas")
        self.assertEqual(klientas.adresas, "Gedimino pr. 1, Vilnius")
        self.assertFalse(hasattr(klientas.user, "vadybininkas"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), klientas.user.pk)

    def test_vadybininko_registracija(self):
        data = registracijos_duomenys(
            paskyros_tipas="vadybininkas",
            adresas="",
            idarbinimo_data="2025-01-15",
            atlyginimas="2000.00",
            darbo_telefonas="+37060000000",
        )
        response = self.client.post(self.url, data)
        self.assertRedirects(response, reverse("main:dashboard"))
        vadybininkas = Vadybininkas.objects.get(user__username="jonas")
        self.assertEqual(vadybininkas.darbo_telefonas, "+37060000000")
        self.assertFalse(Klientas.objects.filter(user__username="jonas").exists())

    def test_klientui_adresas_privalomas(self):
        response = self.client.post(self.url, registracijos_duomenys(adresas=""))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Neteisingi registracijos duomenys")
        self.assertFalse(User.objects.filter(username="jonas").exists())

    def test_vadybininkui_privalomi_darbo_duomenys(self):
        data = registracijos_duomenys(paskyros_tipas="vadybininkas")
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="jonas").exists())

    def test_neteisingi_duomenys(self):
        data = registracijos_duomenys(password2="kitas", email="ne-el-pastas")
        response = self.client.post(self.url, data)
        self.assertContains(response, "Neteisingi registracijos duomenys")
        self.assertContains(response, "Slaptažodžiai nesutampa.")
        self.assertFalse(User.objects.filter(username="jonas").exists())

    def test_paskyra_jau_egzistuoja_pagal_varda(self):
        User.objects.create_user("jonas", "kitas@example.com", PASSWORD)
        response = self.client.post(self.url, registracijos_duomenys())
        self.assertContains(response, "Paskyra jau egzistuoja.")
        self.assertEqual(User.objects.filter(username="jonas").count(), 1)

    def test_el_pastas_uzimtas(self):
        User.objects.create_user("kitas", "Jonas@Example.com", PASSWORD)
        response = self.client.post(self.url, registracijos_duomenys())
        self.assertContains(response, "Paskyra jau egzistuoja.")
        self.assertContains(response, "Šis el. paštas jau užimtas.")
        self.assertFalse(User.objects.filter(username="jonas").exists())

    def test_prisijungusiam_nukreipia_i_pagrindini(self):
        User.objects.create_user("jonas", "jonas@example.com", PASSWORD)
        self.client.login(username="jonas", password=PASSWORD)
        self.assertRedirects(self.client.get(self.url), reverse("main:dashboard"))
