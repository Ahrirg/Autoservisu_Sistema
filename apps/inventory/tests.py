"""Dalies likučių peržiūra ir Dalies poreikio prognozavimas (Martynas Matutis)."""

import datetime as dt
import itertools
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Klientas, Vadybininkas
from apps.inventory import prognozavimas
from apps.inventory import prognozes_modeliai as pm
from apps.inventory.models import DaliesPrognoze, Dalis
from apps.inventory.prognozes_modeliai import PoreikioKlase
from apps.orders.models import Uzsakymas, UzsakymoDalis
from apps.vehicles.models import Automobilis, Vizitas


class DaliesLikucioPerziuraTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.dalis = Dalis.objects.get(katalogo_nr="W712/95")

    def login(self, username):
        self.assertTrue(self.client.login(username=username, password="pass"))

    def test_rasta_pagal_koda(self):
        for username in ("meistras", "vadybininkas"):
            with self.subTest(username=username):
                self.login(username)
                response = self.client.get(
                    reverse("inventory:part_list"), {"kodas": "w712/95"}
                )
                self.assertRedirects(
                    response, reverse("inventory:part_detail", args=[self.dalis.pk])
                )

    def test_informacija_apie_dali_ir_likuti(self):
        self.login("meistras")
        response = self.client.get(
            reverse("inventory:part_detail", args=[self.dalis.pk])
        )
        self.assertContains(response, self.dalis.pavadinimas)
        self.assertContains(response, f"{self.dalis.likutis} <span")

    def test_meistras_nemato_prognoziu_suvestines(self):
        self.login("meistras")
        response = self.client.get(reverse("inventory:part_list"))
        self.assertNotContains(response, "Dalių poreikio prognozės")

    def test_nerasta(self):
        self.login("meistras")
        response = self.client.get(
            reverse("inventory:part_list"), {"kodas": "NERA-123"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dalies su kodu „NERA-123“ sistemoje nėra.")

    def test_klientui_draudziama(self):
        self.login("user1")
        self.assertEqual(
            self.client.get(reverse("inventory:part_list")).status_code, 403
        )


def sukurti_uzsakyma(dalis, kiekis, kada: dt.date, vadybininkas, automobilis):
    vizitas = Vizitas.objects.create(
        automobilis=automobilis,
        data=kada,
        laikas=dt.time(9, 0),
    )
    uzsakymas = Uzsakymas.objects.create(
        vizitas=vizitas, vadybininkas=vadybininkas, sukurimo_data=kada
    )
    UzsakymoDalis.objects.create(uzsakymas=uzsakymas, dalis=dalis, kiekis=kiekis)


class PrognozavimasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.vad = Vadybininkas.objects.create_user(
            "vad",
            password="pass",
            idarbinimo_data=dt.date(2020, 1, 1),
            atlyginimas=Decimal("2000"),
            darbo_telefonas="+37060000000",
        )
        klientas = Klientas.objects.create_user(
            "kl", password="pass", adresas="Vilnius"
        )
        cls.auto = Automobilis.objects.create(
            savininkas=klientas,
            vin="VIN00000000000001",
            valstybinis_nr="AAA111",
            marke="VW",
            modelis="Golf",
        )
        cls.siandien = timezone.localdate()

    def dalis(self, likutis, katalogo_nr="X-1"):
        return Dalis.objects.create(
            vadybininkas=self.vad,
            pavadinimas="Filtras",
            katalogo_nr=katalogo_nr,
            kaina=Decimal("5"),
            likutis=likutis,
        )

    def naudoti(self, dalis, savaites_kiekiai):
        """savaites_kiekiai: {kiek savaičių atgal (1 = praeita): kiekis}."""
        for savaite, kiekis in savaites_kiekiai.items():
            kada = self.siandien - dt.timedelta(days=7 * savaite - 3)
            sukurti_uzsakyma(dalis, kiekis, kada, self.vad, self.auto)

    # --- skaičiavimas -------------------------------------------------------

    def test_savaitinis_sunaudojimas(self):
        dalis = self.dalis(10)
        self.naudoti(dalis, {1: 3, 2: 1, 12: 5, 13: 9})  # 13 sav. – už lango
        savaites = prognozavimas.savaitinis_sunaudojimas(dalis, self.siandien)
        self.assertEqual(len(savaites), prognozavimas.ISTORIJOS_SAVAITES)
        self.assertEqual(savaites[-1], 3)
        self.assertEqual(savaites[-2], 1)
        self.assertEqual(savaites[0], 5)
        self.assertEqual(sum(savaites), 9)

    def test_pastovus_sunaudojimas(self):
        rezultatas = prognozavimas.apskaiciuoti_prognoze([2] * 12)
        assert rezultatas is not None
        self.assertEqual(rezultatas.kiekis, 2 * prognozavimas.HORIZONTAS_SAVAITEMIS)
        self.assertEqual(rezultatas.patikimumas, 1.0)
        self.assertEqual(rezultatas.klase, PoreikioKlase.TOLYGUS)

    def test_naujesnes_savaites_svarbesnes(self):
        auga = prognozavimas.apskaiciuoti_prognoze([0] * 6 + [4] * 6)
        mazeja = prognozavimas.apskaiciuoti_prognoze([4] * 6 + [0] * 6)
        assert auga is not None and mazeja is not None
        self.assertGreater(auga.kiekis, mazeja.kiekis)

    def test_nepakanka_duomenu(self):
        self.assertIsNone(prognozavimas.apskaiciuoti_prognoze([0] * 10 + [5, 5]))

    # --- PA eiga --------------------------------------------------------------

    def test_issaugoma_prognoze_ir_pranesimas(self):
        dalis = self.dalis(likutis=3)
        self.naudoti(dalis, {w: 2 for w in range(1, 13)})
        santrauka = prognozavimas.prognozuoti_visas(self.siandien)
        dalis.refresh_from_db()
        self.assertEqual(dalis.prognozuojamas_poreikis, 8)
        prognoze = DaliesPrognoze.objects.get(dalis=dalis)
        self.assertEqual((prognoze.data, prognoze.kiekis), (self.siandien, 8))
        self.assertGreater(prognoze.patikimumas, 0)
        self.assertEqual([r.dalis for r in santrauka.pranesimai], [dalis])
        self.assertIn(dalis, prognozavimas.pranesimai_vadybininkui())

    def test_be_pranesimo_kai_likutis_pakankamas(self):
        dalis = self.dalis(likutis=50)
        self.naudoti(dalis, {w: 2 for w in range(1, 13)})
        santrauka = prognozavimas.prognozuoti_visas(self.siandien)
        self.assertEqual(santrauka.pranesimai, [])

    def test_pazymima_kad_truksta_duomenu(self):
        dalis = self.dalis(likutis=1)
        dalis.prognozuojamas_poreikis = 4
        dalis.save()
        self.naudoti(dalis, {1: 5})
        santrauka = prognozavimas.prognozuoti_visas(self.siandien)
        dalis.refresh_from_db()
        self.assertIsNone(dalis.prognozuojamas_poreikis)
        prognoze = DaliesPrognoze.objects.get(dalis=dalis)
        self.assertTrue(prognoze.truksta_duomenu)
        self.assertEqual(len(santrauka.truksta_duomenu), 1)
        self.assertEqual(santrauka.pranesimai, [])

    def test_laikmatis_kas_valanda_viena_prognoze_per_diena(self):
        self.assertEqual(prognozavimas.LAIKMACIO_INTERVALAS, dt.timedelta(hours=1))
        dalis = self.dalis(likutis=1)
        self.naudoti(dalis, {w: 1 for w in range(1, 13)})
        vakar = self.siandien - dt.timedelta(days=1)
        prognozavimas.prognozuoti_visas(vakar)
        # keli valandiniai paleidimai tą pačią dieną atnaujina tą patį įrašą
        prognozavimas.prognozuoti_visas(self.siandien)
        prognozavimas.prognozuoti_visas(self.siandien)
        self.assertEqual(DaliesPrognoze.objects.filter(dalis=dalis).count(), 2)
        self.assertEqual(
            DaliesPrognoze.objects.filter(dalis=dalis)[0].data, self.siandien
        )

    def test_komanda(self):
        dalis = self.dalis(likutis=1)
        self.naudoti(dalis, {w: 1 for w in range(1, 13)})
        out = StringIO()
        call_command("prognozuoti_dalis", stdout=out)
        self.assertIn("prognozuota 1", out.getvalue())
        self.assertEqual(
            DaliesPrognoze.objects.filter(data=timezone.localdate()).count(), 1
        )

    # --- langai -----------------------------------------------------------------

    def test_vadybininkas_mato_rezultatus_daliu_sarase(self):
        dalis = self.dalis(likutis=1)
        self.naudoti(dalis, {w: 1 for w in range(1, 13)})
        call_command("prognozuoti_dalis", stdout=StringIO())
        self.client.login(username="vad", password="pass")
        response = self.client.get(reverse("inventory:part_list"))
        self.assertContains(response, "Likutis mažesnis už prognozuojamą poreikį")
        self.assertContains(response, "Dalių poreikio prognozės")
        eilute = response.context["prognozes"][0]
        self.assertEqual(eilute.prognoze.kiekis, eilute.skaiciavimas.kiekis)

    def test_prognozavimo_neina_paleisti_is_naudotojo_sasajos(self):
        """Pagal sekų diagramą prognozavimą inicijuoja tik Laikmatis."""
        self.client.login(username="vad", password="pass")
        response = self.client.get(reverse("inventory:part_list"))
        self.assertNotContains(response, "Prognozuoti poreikį")
        self.client.post("/dalys/prognozuoti/")
        self.assertFalse(DaliesPrognoze.objects.exists())


class SeedPrognozeTests(TestCase):
    """Demo duomenys leidžia išbandyti visus prognozės scenarijus."""

    def test_demo_duomenys(self):
        call_command("seed_demo", stdout=StringIO())
        santrauka = prognozavimas.prognozuoti_visas()
        kodai = {r.dalis.katalogo_nr: r for r in santrauka.rezultatai}
        self.assertFalse(kodai["W712/95"].truksta_duomenu)
        self.assertTrue(kodai["EDGE-5W30-5L"].pranesti)
        self.assertTrue(kodai["P85020"].truksta_duomenu)


class PrognozesModeliaiTests(TestCase):
    """Algoritmo dalys: klasifikacija, Holt, TSB, regresija, ansamblis."""

    def test_klasifikacija(self):
        self.assertEqual(pm.klasifikuoti([2] * 12)[0], PoreikioKlase.TOLYGUS)
        self.assertEqual(pm.klasifikuoti([1, 9] * 6)[0], PoreikioKlase.NEPASTOVUS)
        self.assertEqual(pm.klasifikuoti([0, 0, 3] * 4)[0], PoreikioKlase.PROTARPINIS)
        self.assertEqual(
            pm.klasifikuoti([0, 0, 1, 0, 9, 0] * 2)[0], PoreikioKlase.GABALINIS
        )
        _, adi, cv2 = pm.klasifikuoti([0, 0, 3] * 4)
        self.assertAlmostEqual(adi, 3.0)
        self.assertAlmostEqual(cv2, 0.0)

    def test_holt_seka_trenda(self):
        y = [float(v) for v in range(1, 13)]
        prognoze = pm.holt_slopinamas(y)(4)
        self.assertGreater(prognoze[0], 12)
        self.assertTrue(all(b >= a for a, b in itertools.pairwise(prognoze)))

    def test_regresija(self):
        self.assertEqual(pm.tiesine_regresija([1, 2, 3, 4])(2), [5, 6])
        self.assertEqual(pm.tiesine_regresija([4, 3, 2, 1])(5)[-1], 0.0)  # ne < 0

    def test_tsb_mazeja_be_sunaudojimo(self):
        aktyvi = pm.tsb([0, 3, 0, 3, 0, 3, 0, 3, 0, 3, 0, 3])(1)[0]
        pasenusi = pm.tsb([3, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0])(1)[0]
        self.assertGreater(aktyvi, pasenusi)

    def test_atgalinis_testas(self):
        prognozes = pm.atgalinis_testas([2] * 12, pm.svertinis_slankusis_vidurkis)
        self.assertEqual(len(prognozes), 12 - pm.MIN_MOKYMO_SAVAICIU)
        self.assertTrue(all(p == 2 for p in prognozes))

    def test_ansamblio_svoriai(self):
        rezultatas = pm.prognozuoti([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 4)
        self.assertAlmostEqual(sum(m.svoris for m in rezultatas.modeliai), 1.0)
        svoriai = {m.pavadinimas: m.svoris for m in rezultatas.modeliai}
        # trendą seka Holt ir regresija, o SVV atsilieka -> mažesnis svoris
        self.assertLess(svoriai["SVV"], svoriai["Regresija"])
        self.assertLess(svoriai["SVV"], svoriai["Holt"])
        self.assertGreater(rezultatas.kiekis, 4 * 12)

    def test_protarpiniam_naudojamas_tsb(self):
        rezultatas = pm.prognozuoti([0, 0, 3] * 4, 4)
        self.assertEqual({m.pavadinimas for m in rezultatas.modeliai}, {"TSB", "SVV"})
        self.assertIn("protarpinis", rezultatas.aprasymas())
