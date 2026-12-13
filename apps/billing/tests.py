"""Sąskaitos sukūrimas / peržiūra / redagavimas (Martynas Matutis)."""

import datetime as dt
from decimal import Decimal
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.billing import stripe_client
from apps.billing.models import Mokejimas, Saskaita, israsyti_sumas
from apps.orders.models import Uzsakymas


class SumuSkaiciavimasTests(TestCase):
    def test_bendra_kaina_su_pvm_isskaidoma(self):
        self.assertEqual(
            israsyti_sumas(Decimal("121.00")), (Decimal("100.00"), Decimal("21.00"))
        )
        suma, pvm = israsyti_sumas(Decimal("95.00"))
        self.assertEqual(suma + pvm, Decimal("95.00"))
        self.assertEqual(suma, Decimal("78.51"))


class SaskaitosTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.neapmoketa = Saskaita.objects.filter(busena="neapmoketa")[0]
        cls.apmoketa = Saskaita.objects.filter(busena="apmoketa")[0]
        cls.be_saskaitos = Uzsakymas.objects.filter(saskaita__isnull=True)[0]

    def login(self, username):
        self.assertTrue(self.client.login(username=username, password="pass"))


class SaskaitosPerziuraTests(SaskaitosTestBase):
    def test_vadybininkas_mato_visas(self):
        self.login("vadybininkas")
        response = self.client.get(reverse("billing:invoice_list"))
        self.assertEqual(len(response.context["invoices"]), Saskaita.objects.count())

    def test_klientas_mato_tik_savo(self):
        self.login("user2")
        response = self.client.get(reverse("billing:invoice_list"))
        invoices = list(response.context["invoices"])
        self.assertTrue(invoices)
        self.assertTrue(all(i.klientas.username == "user2" for i in invoices))
        svetima = Saskaita.objects.exclude(
            uzsakymas__vizitas__automobilis__savininkas__username="user2"
        )[0]
        detail = reverse("billing:invoice_detail", args=[svetima.pk])
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_filtravimas_pagal_busena(self):
        self.login("vadybininkas")
        response = self.client.get(
            reverse("billing:invoice_list"), {"busena": "neapmoketa"}
        )
        invoices = list(response.context["invoices"])
        self.assertTrue(invoices)
        self.assertTrue(all(i.busena == "neapmoketa" for i in invoices))

    def test_filtravimas_pagal_nr_ir_klienta(self):
        self.login("vadybininkas")
        url = reverse("billing:invoice_list")
        response = self.client.get(url, {"q": f"#{self.neapmoketa.pk}"})
        self.assertIn(self.neapmoketa, response.context["invoices"])
        response = self.client.get(url, {"q": "Onaitė"})
        self.assertTrue(
            all(i.klientas.last_name == "Onaitė" for i in response.context["invoices"])
        )

    def test_filtravimas_pagal_datas(self):
        self.login("vadybininkas")
        nuo = dt.date.today() - dt.timedelta(days=10)
        response = self.client.get(reverse("billing:invoice_list"), {"data_nuo": nuo})
        self.assertTrue(
            all(i.israsymo_data >= nuo for i in response.context["invoices"])
        )
        response = self.client.get(
            reverse("billing:invoice_list"),
            {"data_nuo": "2026-02-01", "data_iki": "2026-01-01"},
        )
        self.assertContains(response, "negali būti ankstesnė")

    def test_nerasta_pagal_kriterijus(self):
        self.login("vadybininkas")
        response = self.client.get(reverse("billing:invoice_list"), {"q": "nera-tokio"})
        self.assertContains(response, "Pagal paieškos kriterijus sąskaitų nerasta.")

    def test_meistrui_draudziama(self):
        self.login("meistras")
        self.assertEqual(
            self.client.get(reverse("billing:invoice_list")).status_code, 403
        )

    def test_perziuros_langas(self):
        self.login("vadybininkas")
        response = self.client.get(
            reverse("billing:invoice_detail", args=[self.apmoketa.pk])
        )
        self.assertContains(response, str(self.apmoketa.uzsakymas))
        self.assertNotContains(
            response, reverse("billing:invoice_edit", args=[self.apmoketa.pk])
        )


class SaskaitosKurimasTests(SaskaitosTestBase):
    url = reverse("billing:invoice_create")

    def test_pateikiamas_uzsakymu_be_saskaitos_sarasas(self):
        self.login("vadybininkas")
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "billing/invoice_order_select.html")
        orders = list(response.context["orders"])
        self.assertIn(self.be_saskaitos, orders)
        self.assertFalse(any(hasattr(o, "saskaita") for o in orders))

    def test_forma_su_uzsakymo_duomenimis(self):
        self.login("vadybininkas")
        response = self.client.get(self.url, {"uzsakymas": self.be_saskaitos.pk})
        suma, pvm = israsyti_sumas(self.be_saskaitos.bendra_kaina)
        self.assertEqual(response.context["suma"], suma)
        self.assertEqual(response.context["pvm_suma"], pvm)
        self.assertContains(response, str(self.be_saskaitos.vizitas.automobilis))

    def test_sukuriama_saskaita(self):
        self.login("vadybininkas")
        today = dt.date.today()
        response = self.client.post(
            self.url,
            {
                "uzsakymas": self.be_saskaitos.pk,
                "israsymo_data": today,
                "apmokejimo_terminas": today + dt.timedelta(days=14),
            },
            follow=True,
        )
        saskaita = Saskaita.objects.get(uzsakymas=self.be_saskaitos)
        self.assertRedirects(
            response, reverse("billing:invoice_detail", args=[saskaita.pk])
        )
        self.assertContains(response, "sėkmingai sukurta")
        self.assertEqual(saskaita.busena, Saskaita.Busena.NEAPMOKETA)
        self.assertEqual(saskaita.suma_su_pvm, self.be_saskaitos.bendra_kaina)
        self.assertEqual(saskaita.vadybininkas.username, "vadybininkas")

    def test_neteisingi_duomenys(self):
        self.login("vadybininkas")
        today = dt.date.today()
        response = self.client.post(
            self.url,
            {
                "uzsakymas": self.be_saskaitos.pk,
                "israsymo_data": today,
                "apmokejimo_terminas": today - dt.timedelta(days=1),
            },
        )
        self.assertContains(response, "Neteisingi sąskaitos duomenys")
        self.assertFalse(Saskaita.objects.filter(uzsakymas=self.be_saskaitos).exists())

    def test_uzsakymas_jau_turi_saskaita(self):
        self.login("vadybininkas")
        response = self.client.get(
            self.url, {"uzsakymas": self.neapmoketa.uzsakymas_id}
        )
        self.assertRedirects(
            response, reverse("billing:invoice_detail", args=[self.neapmoketa.pk])
        )

    def test_tik_vadybininkui(self):
        self.login("user1")
        self.assertEqual(self.client.get(self.url).status_code, 403)


class SaskaitosRedagavimasTests(SaskaitosTestBase):
    @staticmethod
    def stripe_mokejimas(saskaita, stripe_id):
        """DDL: Stripe mokėjimo ID saugomas Mokėjimo įraše (``stripeId``)."""
        Mokejimas.objects.create(
            saskaita=saskaita,
            data=saskaita.israsymo_data,
            suma=saskaita.suma_su_pvm,
            budas="Stripe",
            stripe_id=stripe_id,
        )

    def url(self, saskaita):
        return reverse("billing:invoice_edit", args=[saskaita.pk])

    def duomenys(self, saskaita, **overrides):
        data = {
            "israsymo_data": saskaita.israsymo_data,
            "apmokejimo_terminas": saskaita.apmokejimo_terminas + dt.timedelta(days=7),
            "suma": "80.00",
            "pvm_suma": "16.80",
        }
        data.update(overrides)
        return data

    def test_neapmoketa_redaguojama(self):
        self.login("vadybininkas")
        response = self.client.post(
            self.url(self.neapmoketa), self.duomenys(self.neapmoketa)
        )
        self.assertRedirects(
            response, reverse("billing:invoice_detail", args=[self.neapmoketa.pk])
        )
        self.neapmoketa.refresh_from_db()
        self.assertEqual(self.neapmoketa.suma, Decimal("80.00"))
        self.assertEqual(self.neapmoketa.busena, Saskaita.Busena.NEAPMOKETA)

    def test_apmoketos_redaguoti_negalima(self):
        self.login("vadybininkas")
        response = self.client.get(self.url(self.apmoketa), follow=True)
        self.assertContains(response, "Apmokėtos sąskaitos redaguoti negalima.")
        response = self.client.post(
            self.url(self.apmoketa), self.duomenys(self.apmoketa)
        )
        self.apmoketa.refresh_from_db()
        self.assertNotEqual(self.apmoketa.suma, Decimal("80.00"))

    def test_busenos_keisti_negalima(self):
        self.login("vadybininkas")
        self.client.post(
            self.url(self.neapmoketa), self.duomenys(self.neapmoketa, busena="apmoketa")
        )
        self.neapmoketa.refresh_from_db()
        self.assertEqual(self.neapmoketa.busena, Saskaita.Busena.NEAPMOKETA)

    def test_neteisingi_duomenys(self):
        self.login("vadybininkas")
        response = self.client.post(
            self.url(self.neapmoketa), self.duomenys(self.neapmoketa, suma="0")
        )
        self.assertContains(response, "Neteisingi sąskaitos duomenys")
        self.assertContains(response, "Suma turi būti didesnė už 0.")

    @override_settings(STRIPE_SECRET_KEY="sk_test_x")
    def test_nauji_duomenys_siunciami_i_stripe(self):
        self.stripe_mokejimas(self.neapmoketa, "pi_123")
        self.login("vadybininkas")
        with mock.patch.object(stripe_client, "_uzklausa", return_value={}) as uzklausa:
            self.client.post(self.url(self.neapmoketa), self.duomenys(self.neapmoketa))
        path, data = uzklausa.call_args.args
        self.assertEqual(path, "payment_intents/pi_123")
        self.assertEqual(data["amount"], "9680")

    @override_settings(STRIPE_SECRET_KEY="sk_test_x")
    def test_stripe_klaida_atsaukia_pakeitimus(self):
        self.stripe_mokejimas(self.neapmoketa, "pi_123")
        self.login("vadybininkas")
        klaida = stripe_client.StripeKlaida("No such payment_intent")
        with mock.patch.object(stripe_client, "_uzklausa", side_effect=klaida):
            response = self.client.post(
                self.url(self.neapmoketa), self.duomenys(self.neapmoketa)
            )
        self.assertContains(response, "Nepavyko atnaujinti Stripe")
        self.neapmoketa.refresh_from_db()
        self.assertNotEqual(self.neapmoketa.suma, Decimal("80.00"))

    def test_be_stripe_rakto_stripe_nekvieciamas(self):
        self.assertFalse(stripe_client.atnaujinti_saskaita(self.neapmoketa))
