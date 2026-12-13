"""PA „Apmokėti sąskaitą“ (Lukas Dargevičius)."""

import datetime as dt
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.billing import stripe_client
from apps.billing.models import Mokejimas, Saskaita

STRIPE = {"STRIPE_SECRET_KEY": "sk_test_x", "STRIPE_PUBLIC_KEY": "pk_test_x"}


def payment_intent(saskaita, status="succeeded", **extra):
    return {
        "id": "pi_123",
        "status": status,
        "amount": int(saskaita.suma_su_pvm * 100),
        "metadata": {"saskaita": str(saskaita.pk)},
        "client_secret": "pi_123_secret",
        **extra,
    }


class ApmoketiSaskaitaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.saskaita = Saskaita.objects.filter(busena="neapmoketa")[0]
        cls.klientas = cls.saskaita.klientas

    def setUp(self):
        self.client.force_login(self.klientas)
        self.url = reverse("billing:invoice_pay", args=[self.saskaita.pk])

    def assert_apmoketa(self, stripe_id):
        self.saskaita.refresh_from_db()
        self.assertEqual(self.saskaita.busena, Saskaita.Busena.APMOKETA)
        self.assertEqual(self.saskaita.apmokejimo_data, dt.date.today())
        mokejimas = Mokejimas.objects.get(saskaita=self.saskaita)
        self.assertEqual(mokejimas.suma, self.saskaita.suma_su_pvm)
        self.assertEqual(mokejimas.stripe_id, stripe_id)

    @override_settings(**STRIPE)
    def test_langas_su_stripe_elements(self):
        response = self.client.get(self.url)
        self.assertContains(response, "js.stripe.com/v3")
        for laukas in ("cardNumber", "cardExpiry", "cardCvc"):
            self.assertContains(response, f'data-stripe-laukas="{laukas}"')

    @override_settings(**STRIPE)
    def test_sekmingas_mokejimas(self):
        with mock.patch.object(
            stripe_client, "_uzklausa", return_value=payment_intent(self.saskaita)
        ) as uzklausa:
            response = self.client.post(self.url, {"payment_method": "pm_card_visa"})
        self.assertRedirects(
            response, reverse("billing:invoice_detail", args=[self.saskaita.pk])
        )
        data = uzklausa.call_args.args[1]
        self.assertEqual(data["payment_method"], "pm_card_visa")
        self.assertEqual(data["confirm"], "true")
        self.assert_apmoketa("pi_123")

    @override_settings(**STRIPE)
    def test_atmestas_mokejimas(self):
        klaida = stripe_client.StripeKlaida("Your card was declined.")
        with mock.patch.object(stripe_client, "_uzklausa", side_effect=klaida):
            response = self.client.post(self.url, {"payment_method": "pm_x"})
        self.assertContains(response, "Mokėjimas atmestas: Your card was declined.")
        self.saskaita.refresh_from_db()
        self.assertFalse(self.saskaita.apmoketa)
        self.assertFalse(Mokejimas.objects.filter(saskaita=self.saskaita).exists())

    @override_settings(**STRIPE)
    def test_3d_secure_patvirtinimas(self):
        reikia = payment_intent(self.saskaita, status="requires_action")
        with mock.patch.object(stripe_client, "_uzklausa", return_value=reikia):
            response = self.client.post(self.url, {"payment_method": "pm_x"})
        self.assertContains(response, 'data-client-secret="pi_123_secret"')
        self.assertFalse(Mokejimas.objects.filter(saskaita=self.saskaita).exists())
        with mock.patch.object(
            stripe_client, "_uzklausa", return_value=payment_intent(self.saskaita)
        ) as uzklausa:
            self.client.post(self.url, {"payment_intent": "pi_123"})
        self.assertEqual(uzklausa.call_args.kwargs["method"], "GET")
        self.assert_apmoketa("pi_123")

    @override_settings(**STRIPE)
    def test_svetimas_mokejimas_neprimamas(self):
        svetimas = payment_intent(self.saskaita, metadata={"saskaita": "999999"})
        with mock.patch.object(stripe_client, "_uzklausa", return_value=svetimas):
            response = self.client.post(self.url, {"payment_intent": "pi_123"})
        self.assertContains(response, "neatitinka sąskaitos")
        self.saskaita.refresh_from_db()
        self.assertFalse(self.saskaita.apmoketa)

    @override_settings(STRIPE_SECRET_KEY="", STRIPE_PUBLIC_KEY="", DEBUG=True)
    def test_bandomasis_rezimas_be_stripe(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Bandomasis režimas")
        self.client.post(self.url)
        self.assert_apmoketa(None)

    @override_settings(STRIPE_SECRET_KEY="", STRIPE_PUBLIC_KEY="", DEBUG=False)
    def test_be_stripe_produkcijoje_neapmokama(self):
        self.client.post(self.url)
        self.saskaita.refresh_from_db()
        self.assertFalse(self.saskaita.apmoketa)

    def test_apmoketos_dar_kart_apmoketi_negalima(self):
        apmoketa = (
            Saskaita.objects.filter(
                busena="apmoketa",
                uzsakymas__vizitas__automobilis__savininkas=self.klientas,
            ).first()
            or Saskaita.objects.filter(busena="apmoketa")[0]
        )
        self.client.force_login(apmoketa.klientas)
        url = reverse("billing:invoice_pay", args=[apmoketa.pk])
        self.assertRedirects(
            self.client.get(url), reverse("billing:invoice_detail", args=[apmoketa.pk])
        )

    def test_vadybininkas_neapmoka(self):
        self.client.login(username="vadybininkas", password="pass")
        self.assertEqual(self.client.get(self.url).status_code, 403)


class ApmokejimoTestoSaskaitosTests(TestCase):
    def test_user1_turi_5_neapmoketas_testo_saskaitas(self):
        call_command("seed_demo", stdout=StringIO())
        call_command("seed_demo", stdout=StringIO())  # kartojant nedubliuojama
        testo = Saskaita.objects.filter(
            uzsakymas__vizitas__problemos_aprasymas__startswith="Sąskaitos apmokėjimo",
            uzsakymas__vizitas__automobilis__savininkas__username="user1",
            busena=Saskaita.Busena.NEAPMOKETA,
        )
        self.assertEqual(testo.count(), 5)
        self.assertEqual(len({s.suma_su_pvm for s in testo}), 5)
