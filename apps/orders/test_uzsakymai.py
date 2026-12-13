"""PA „Sukurti užsakymą“ ir „Priskirti meistrą užsakymui“ (Kristupas Paulauskas)."""

import datetime as dt
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.inventory.models import Dalis
from apps.orders import priskyrimas
from apps.orders.models import Uzsakymas, UzsakymoDalis
from apps.services.models import Paslauga
from apps.vehicles.models import Automobilis, Vizitas

PASSWORD = "pass"
SIANDIEN = dt.date.today()


class UzsakymuTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.vadybininkas = Vadybininkas.objects.create_user(
            "vad",
            password=PASSWORD,
            idarbinimo_data="2021-01-01",
            atlyginimas=2000,
            darbo_telefonas="+37060000000",
        )
        cls.klientas = Klientas.objects.create_user(
            "kl", password=PASSWORD, adresas="Vilnius"
        )
        cls.automobilis = Automobilis.objects.create(
            savininkas=cls.klientas,
            vin="WVWZZZ1KZ6W000001",
            valstybinis_nr="ABC123",
            marke="VW",
            modelis="Golf",
        )
        cls.tepalai = Paslauga.objects.create(
            vadybininkas=cls.vadybininkas,
            pavadinimas="Tepalų keitimas",
            kaina=Decimal("40.00"),
            trukme_valandomis=Decimal("1"),
        )
        cls.stabdziai = Paslauga.objects.create(
            vadybininkas=cls.vadybininkas,
            pavadinimas="Stabdžių remontas",
            kaina=Decimal("80.00"),
            trukme_valandomis=Decimal("2"),
        )
        cls.filtras = Dalis.objects.create(
            vadybininkas=cls.vadybininkas,
            pavadinimas="Tepalo filtras",
            katalogo_nr="W712",
            kaina=Decimal("8.50"),
            likutis=10,
        )

    @classmethod
    def vizitas(cls, dienos=0):
        return Vizitas.objects.create(
            automobilis=cls.automobilis,
            data=SIANDIEN + dt.timedelta(days=dienos),
            laikas=dt.time(9),
        )

    @classmethod
    def meistras(cls, username, *, ikainis=30, maks=3):
        return Meistras.objects.create_user(
            username,
            password=PASSWORD,
            first_name=username.capitalize(),
            kvalifikacija="Bendras remontas",
            valandinis_ikainis=ikainis,
            idarbinimo_data="2022-01-01",
            max_uzsakymu_skaicius=maks,
        )

    @classmethod
    def uzsakymas(
        cls,
        *,
        meistras=None,
        busena=Uzsakymas.Busena.NAUJAS,
        paslaugos=(),
        sukurta=SIANDIEN,
    ):
        o = Uzsakymas.objects.create(
            vizitas=cls.vizitas(),
            vadybininkas=cls.vadybininkas,
            meistras=meistras,
            busena=busena,
            sukurimo_data=sukurta,
        )
        o.paslaugos.add(*paslaugos)
        return o

    def login(self, user):
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))


class SukurtiUzsakymaTests(UzsakymuTestBase):
    url = reverse("orders:order_create")

    def setUp(self):
        self.login(self.vadybininkas)
        self.laisvas_vizitas = self.vizitas(1)

    def duomenys(self, **overrides):
        data = {
            "vizitas": str(self.laisvas_vizitas.pk),
            "paslaugos": [str(self.tepalai.pk), str(self.stabdziai.pk)],
            "planuojama_pabaigos_data": str(SIANDIEN + dt.timedelta(days=3)),
            "pastaba": "Skubu",
        }
        data.update(overrides)
        return data

    def test_tik_vadybininkas(self):
        meistras = self.meistras("m1")
        self.login(meistras)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_formoje_nera_busenos(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'name="busena"')
        self.assertContains(response, f'name="dalis_{self.filtras.pk}"')

    def test_sukuriamas_su_dalimis(self):
        response = self.client.post(
            self.url, self.duomenys(**{f"dalis_{self.filtras.pk}": "2"})
        )
        order = Uzsakymas.objects.get(vizitas=self.laisvas_vizitas)
        self.assertRedirects(response, reverse("orders:order_detail", args=[order.pk]))
        self.assertEqual(order.busena, Uzsakymas.Busena.NAUJAS)
        self.assertEqual(order.vadybininkas_id, self.vadybininkas.pk)
        # 40 + 80 + 2 × 8.50
        self.assertEqual(order.bendra_kaina, Decimal("137.00"))
        self.assertEqual(
            set(order.paslaugos.values_list("pk", flat=True)),
            {self.tepalai.pk, self.stabdziai.pk},
        )
        irasas = UzsakymoDalis.objects.get(uzsakymas=order)
        self.assertEqual((irasas.dalis_id, irasas.kiekis), (self.filtras.pk, 2))
        response = self.client.get(reverse("orders:order_detail", args=[order.pk]))
        self.assertContains(response, "Tepalo filtras × 2")

    def test_busena_visada_naujas(self):
        self.client.post(self.url, self.duomenys(busena="atliktas"))
        order = Uzsakymas.objects.get(vizitas=self.laisvas_vizitas)
        self.assertEqual(order.busena, Uzsakymas.Busena.NAUJAS)

    def test_be_daliu(self):
        self.client.post(self.url, self.duomenys())
        order = Uzsakymas.objects.get(vizitas=self.laisvas_vizitas)
        self.assertEqual(order.bendra_kaina, Decimal("120.00"))
        self.assertFalse(UzsakymoDalis.objects.filter(uzsakymas=order).exists())

    def test_reikia_bent_vienos_paslaugos(self):
        response = self.client.post(self.url, self.duomenys(paslaugos=[]))
        self.assertContains(response, "Pasirinkite bent vieną paslaugą")
        self.assertFalse(Uzsakymas.objects.exists())

    def test_vizitas_su_uzsakymu_nesiulomas(self):
        uzimtas = self.uzsakymas()
        response = self.client.get(self.url)
        vizitai = list(response.context["form"].fields["vizitas"].queryset)
        self.assertIn(self.laisvas_vizitas, vizitai)
        self.assertNotIn(uzimtas.vizitas, vizitai)
        response = self.client.post(
            self.url, self.duomenys(vizitas=str(uzimtas.vizitas.pk))
        )
        self.assertContains(response, "Užsakymas nesukurtas")
        self.assertEqual(Uzsakymas.objects.count(), 1)

    def test_neigiamas_kiekis(self):
        response = self.client.post(
            self.url, self.duomenys(**{f"dalis_{self.filtras.pk}": "-1"})
        )
        self.assertContains(response, "Užsakymas nesukurtas")
        self.assertFalse(Uzsakymas.objects.exists())

    def test_is_vizito(self):
        response = self.client.get(f"{self.url}?vizitas={self.laisvas_vizitas.pk}")
        self.assertEqual(
            response.context["form"].initial["vizitas"], self.laisvas_vizitas
        )


class PriskyrimoAlgoritmoTests(UzsakymuTestBase):
    def test_laisvas_tik_kol_nepasiektas_maksimumas(self):
        m = self.meistras("m1", maks=1)
        self.uzsakymas(meistras=m)
        self.assertEqual(priskyrimas.meistru_uzimtumas(), [])
        # Atlikti užsakymai neužima vietos
        m2 = self.meistras("m2", maks=1)
        self.uzsakymas(meistras=m2, busena=Uzsakymas.Busena.ATLIKTAS)
        self.assertEqual(
            [u.meistras.pk for u in priskyrimas.meistru_uzimtumas()], [m2.pk]
        )

    def test_maziau_aktyviu_uzsakymu_pirmas(self):
        m1, m2 = self.meistras("m1"), self.meistras("m2")
        self.uzsakymas(meistras=m1)
        self.assertEqual(priskyrimas.meistru_uzimtumas()[0].meistras.pk, m2.pk)

    def test_maziau_dirbes_ir_uzdirbes_pirmas(self):
        m1, m2 = self.meistras("m1"), self.meistras("m2")
        # Abu be aktyvių užsakymų, bet m1 per 30 d. atliko daugiau darbo
        self.uzsakymas(meistras=m1, busena="atliktas", paslaugos=[self.stabdziai])
        self.uzsakymas(meistras=m2, busena="atliktas", paslaugos=[self.tepalai])
        laisvi = priskyrimas.meistru_uzimtumas()
        self.assertEqual([u.meistras.pk for u in laisvi], [m2.pk, m1.pk])
        self.assertEqual(laisvi[1].valandos, Decimal("2"))
        self.assertEqual(laisvi[1].uzdarbis, Decimal("60"))

    def test_uzdarbis_lemia_esant_vienodam_kruviui(self):
        brangus = self.meistras("brangus", ikainis=50)
        pigus = self.meistras("pigus", ikainis=20)
        self.uzsakymas(meistras=brangus, busena="atliktas", paslaugos=[self.tepalai])
        self.uzsakymas(meistras=pigus, busena="atliktas", paslaugos=[self.tepalai])
        self.assertEqual(priskyrimas.meistru_uzimtumas()[0].meistras.pk, pigus.pk)

    def test_senas_darbas_neskaiciuojamas(self):
        m1, m2 = self.meistras("m1"), self.meistras("m2")
        senai = SIANDIEN - dt.timedelta(days=priskyrimas.LAIKOTARPIS_DIENOMIS + 5)
        self.uzsakymas(
            meistras=m1, busena="atliktas", paslaugos=[self.stabdziai], sukurta=senai
        )
        self.uzsakymas(meistras=m2, busena="atliktas", paslaugos=[self.tepalai])
        self.assertEqual(priskyrimas.meistru_uzimtumas()[0].meistras.pk, m1.pk)

    def test_perskyrimas_neskaiciuoja_paties_uzsakymo(self):
        m = self.meistras("m1", maks=1)
        order = self.uzsakymas(meistras=m)
        self.assertEqual(
            [u.meistras.pk for u in priskyrimas.meistru_uzimtumas(order)], [m.pk]
        )


class PriskirtiMeistraTests(UzsakymuTestBase):
    def setUp(self):
        self.login(self.vadybininkas)
        self.order = self.uzsakymas()
        self.url = reverse("orders:assign_master", args=[self.order.pk])

    def test_tik_vadybininkas(self):
        self.login(self.meistras("m1"))
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_siulomas_maziausiai_uzimtas(self):
        m1, m2 = self.meistras("m1"), self.meistras("m2")
        self.uzsakymas(meistras=m1)
        response = self.client.get(self.url)
        self.assertEqual(response.context["siulomas"].meistras.pk, m2.pk)
        self.assertContains(response, "Siūlomas meistras")
        self.assertContains(response, "Pasirinkti kitą meistrą")

    def test_patvirtinti_siuloma(self):
        m = self.meistras("m1", maks=1)
        response = self.client.post(self.url, {"meistras": m.pk})
        self.assertRedirects(
            response, reverse("orders:order_detail", args=[self.order.pk])
        )
        self.order.refresh_from_db()
        m.refresh_from_db()
        self.assertEqual(self.order.meistras_id, m.pk)
        self.assertTrue(m.uzimtas)  # pasiektas maksimumas

    def test_pasirinkti_kita(self):
        m1, m2 = self.meistras("m1"), self.meistras("m2")
        response = self.client.get(self.url + "?kitas=1")
        self.assertContains(response, f'value="{m1.pk}"')
        self.assertContains(response, f'value="{m2.pk}"')
        self.client.post(self.url, {"meistras": m2.pk})
        self.order.refresh_from_db()
        self.assertEqual(self.order.meistras_id, m2.pk)

    def test_uzimto_priskirti_negalima(self):
        m = self.meistras("m1", maks=1)
        self.uzsakymas(meistras=m)
        response = self.client.post(self.url, {"meistras": m.pk})
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertIsNone(self.order.meistras_id)

    def test_nera_laisvu(self):
        response = self.client.get(self.url)
        self.assertContains(response, "laisvų meistrų nėra")
        self.assertIsNone(response.context["siulomas"])

    def test_perskyrimas_atlaisvina_ankstesni(self):
        m1, m2 = self.meistras("m1", maks=1), self.meistras("m2")
        priskyrimas.priskirti(self.order, m1)
        m1.refresh_from_db()
        self.assertTrue(m1.uzimtas)
        self.client.post(self.url, {"meistras": m2.pk})
        m1.refresh_from_db()
        self.assertFalse(m1.uzimtas)
