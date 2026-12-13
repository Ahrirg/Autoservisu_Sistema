"""Smoke tests: every prototype screen renders for the roles allowed to see it."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Meistras
from apps.billing.models import Saskaita
from apps.inventory.models import Dalis
from apps.orders.models import Uzsakymas
from apps.services.models import Paslauga
from apps.vehicles.models import Automobilis, Vizitas


class PrototypeScreensTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def login(self, username):
        self.assertTrue(self.client.login(username=username, password="pass"))

    def assert_pages_ok(self, urls):
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("main:dashboard"))
        self.assertRedirects(response, reverse("accounts:login") + "?next=/")

    def test_auth_pages(self):
        self.assert_pages_ok([reverse("accounts:login"), reverse("accounts:register")])

    def test_login_has_no_unplanned_links(self):
        # PROTOTIPO_PAZEIDIMAI N1, N13: nėra slaptažodžio atkūrimo ir demo užuominos
        response = self.client.get(reverse("accounts:login"))
        self.assertNotContains(response, "Pamiršote slaptažodį")
        self.assertNotContains(response, "Demo naudotojai")

    def test_register_has_no_notifications_consent(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertNotContains(response, "sutinka_gauti_pranesimus")

    def test_forms_have_no_english_labels(self):
        # Visible text only (">" prefix), so attributes like type="password" pass
        english = [">Username", ">Password", ">First name", ">Last name", "Select an"]
        for url in [reverse("accounts:login"), reverse("accounts:register")]:
            for text in english:
                with self.subTest(url=url, text=text):
                    self.assertNotContains(self.client.get(url), text)
        self.login("user1")
        for url in [reverse("accounts:profile_edit"), reverse("vehicles:car_create")]:
            for text in english:
                with self.subTest(url=url, text=text):
                    self.assertNotContains(self.client.get(url), text)

    def test_register_creates_klientas(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "paskyros_tipas": "klientas",
                "adresas": "Gedimino pr. 2, Vilnius",
                "username": "naujas",
                "first_name": "Naujas",
                "last_name": "Klientas",
                "email": "naujas@example.com",
                "password1": "Sudetingas-Slaptazodis-42",
                "password2": "Sudetingas-Slaptazodis-42",
            },
        )
        self.assertRedirects(response, reverse("accounts:login"))
        self.login_as("naujas", "Sudetingas-Slaptazodis-42")
        self.assertEqual(self.client.get(reverse("main:dashboard")).status_code, 200)

    def login_as(self, username, password):
        self.assertTrue(self.client.login(username=username, password=password))

    def test_invalid_form_marks_invalid_fields(self):
        response = self.client.post(reverse("accounts:register"), {"username": ""})
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'class="form-error"')

    def test_dashboard_only_greets(self):
        self.login("user1")
        response = self.client.get(reverse("main:dashboard"))
        self.assertContains(response, "Sveiki, Jonas Jonaitis!")
        self.assertContains(response, "Rolė: Klientas")

    def test_klientas_screens(self):
        self.login("user1")
        car = Automobilis.objects.filter(savininkas__username="user1")[0]
        visit = Vizitas.objects.filter(automobilis__savininkas__username="user1")[0]
        invoice = Saskaita.objects.filter(
            uzsakymas__vizitas__automobilis__savininkas__username="user1",
            busena=Saskaita.Busena.NEAPMOKETA,
        )[0]
        self.assert_pages_ok(
            [
                reverse("main:dashboard"),
                reverse("accounts:profile"),
                reverse("accounts:profile_edit"),
                reverse("accounts:profile_delete"),
                reverse("vehicles:car_list"),
                reverse("vehicles:car_create"),
                reverse("vehicles:car_detail", args=[car.pk]),
                reverse("vehicles:visit_list"),
                reverse("vehicles:visit_create"),
                reverse("vehicles:visit_detail", args=[visit.pk]),
                reverse("vehicles:visit_edit", args=[visit.pk]),
                reverse("billing:invoice_list"),
                reverse("billing:invoice_detail", args=[invoice.pk]),
                reverse("billing:invoice_pay", args=[invoice.pk]),
            ]
        )
        # Role restrictions
        self.assertEqual(self.client.get(reverse("orders:order_list")).status_code, 403)
        other_car = Automobilis.objects.exclude(savininkas__username="user1")[0]
        response = self.client.get(reverse("vehicles:car_detail", args=[other_car.pk]))
        self.assertEqual(response.status_code, 404)

    def test_meistras_screens(self):
        self.login("meistras")
        order = Uzsakymas.objects.filter(meistras__username="meistras")[0]
        part = Dalis.objects.all()[0]
        self.assert_pages_ok(
            [
                reverse("main:dashboard"),
                reverse("orders:order_list"),
                reverse("orders:order_detail", args=[order.pk]),
                reverse("orders:order_edit", args=[order.pk]),
                reverse("inventory:part_list"),
                reverse("inventory:part_detail", args=[part.pk]),
                reverse("inventory:part_edit", args=[part.pk]),
            ]
        )
        self.assertEqual(
            self.client.get(reverse("accounts:employee_list")).status_code, 403
        )

    def test_vadybininkas_screens(self):
        self.login("vadybininkas")
        order = Uzsakymas.objects.filter(vizitas__isnull=False)[0]
        meistras = Meistras.objects.get(username="meistras")
        assert order.vizitas is not None
        self.assert_pages_ok(
            [
                reverse("main:dashboard"),
                reverse("accounts:employee_list"),
                reverse("accounts:employee_create"),
                reverse("accounts:employee_detail", args=[meistras.pk]),
                reverse("accounts:employee_edit", args=[meistras.pk]),
                reverse("vehicles:visit_list"),
                reverse("vehicles:visit_detail", args=[Vizitas.objects.all()[0].pk]),
                reverse("vehicles:car_list"),
                reverse("orders:order_list"),
                reverse("orders:order_create"),
                reverse("orders:order_create") + f"?vizitas={order.vizitas.pk}",
                reverse("orders:order_detail", args=[order.pk]),
                reverse("orders:order_edit", args=[order.pk]),
                reverse("orders:assign_master", args=[order.pk]),
                reverse("services:service_list"),
                reverse("services:service_create"),
                reverse("services:service_detail", args=[Paslauga.objects.all()[0].pk]),
                reverse("services:service_edit", args=[Paslauga.objects.all()[0].pk]),
                reverse("inventory:part_list"),
                reverse("inventory:part_create"),
                reverse("billing:invoice_list"),
                reverse("billing:invoice_create"),
                reverse("billing:invoice_detail", args=[Saskaita.objects.all()[0].pk]),
                reverse(
                    "billing:invoice_edit",
                    args=[Saskaita.objects.filter(busena="neapmoketa")[0].pk],
                ),
            ]
        )

    def test_prototype_form_submit_redirects(self):
        self.login("vadybininkas")
        order = Uzsakymas.objects.all()[0]
        data = {
            "vizitas": order.vizitas_id,
            "paslaugos": [p.pk for p in order.paslaugos.all()],
            "planuojama_pabaigos_data": order.planuojama_pabaigos_data or "",
            "busena": order.busena,
            "pastaba": order.pastaba or "",
        }
        response = self.client.post(reverse("orders:order_edit", args=[order.pk]), data)
        self.assertRedirects(response, reverse("orders:order_detail", args=[order.pk]))


class DdlSchemaTests(TestCase):
    """Domeno lentelės kuriamos iš DB/script.ddl, ne Django migracijomis."""

    def test_domeno_modeliai_nevaldomi_django(self):
        from django.apps import apps

        projekto = [
            m
            for m in apps.get_models()
            if m.__module__.startswith("apps.") and not m._meta.proxy
        ]
        self.assertTrue(projekto)
        for model in projekto:
            with self.subTest(model=model.__name__):
                self.assertFalse(model._meta.managed)

    def test_ddl_sakiniai(self):
        from apps.main import db_schema

        ddl = db_schema.nuskaityti_ddl()
        self.assertEqual(db_schema.schemos_vardas(ddl), "esybiuklases")
        postgres = db_schema.postgresql_sakiniai(ddl)
        self.assertIn(
            "ALTER TABLE EsybiuKlases.Vizitas ALTER COLUMN id_Vizitas "
            "ADD GENERATED BY DEFAULT AS IDENTITY",
            postgres,
        )
        sqlite = db_schema.sqlite_sakiniai(ddl)
        self.assertFalse(any("EsybiuKlases." in s for s in sqlite))
        self.assertFalse(any(s.upper().startswith("CREATE SCHEMA") for s in sqlite))

    def test_schema_sukurta_ir_neperkuriama(self):
        from apps.main import db_schema

        self.assertTrue(db_schema.schema_sukurta())
        self.assertFalse(db_schema.sukurti_schema(verbosity=0))

    def test_ddl_check_apribojimai_galioja(self):
        from django.db import IntegrityError, transaction

        from apps.accounts.models import Vadybininkas

        # DDL CHECK: vadybininkui privalomas atlyginimas, įdarbinimo data, telefonas
        with self.assertRaises(IntegrityError), transaction.atomic():
            Vadybininkas.objects.create_user("be_duomenu", password="x")

    def test_roles_pagal_type_selector(self):
        from apps.accounts.models import Klientas, Naudotojas, Tipas

        Klientas.objects.create_user("kl", password="x", adresas="Vilnius")
        naudotojas = Naudotojas.objects.get(username="kl")
        self.assertEqual(naudotojas.tipas, Tipas.KLIENTAS)
        self.assertIsInstance(naudotojas.klientas, Klientas)
        self.assertFalse(hasattr(naudotojas, "vadybininkas"))
        self.assertFalse(hasattr(naudotojas, "meistras"))
