# 01. Aktoriai ir teisės

Šaltinis: MagicDraw modelio „Panaudojimo atvejų diagrama“ (paketas „3 Panaudojimo atvejai“).

## Aktorių hierarchija

PA diagramoje yra trys **abstraktūs aktoriai** – tai rolių grupės, ne atskiri naudotojai. Realios rolės juos paveldi:

| Abstraktus aktorius | Jį paveldi | Reikšmė |
|---|---|---|
| **IS naudotojas** | Klientas, Vadybininkas, Meistras | bet kuris prisijungęs naudotojas |
| **Vizitų naudotojas** | Klientas, Vadybininkas | tie, kas tvarko vizitus, automobilius, paskyrą |
| **Darbuotojas** | Vadybininkas, Meistras | autoserviso darbuotojai |

Sistemoje yra **trys rolės**: Klientas, Vadybininkas, Meistras. **Administratoriaus rolės projekte nėra** –
Django `/admin/` yra tik kūrėjų įrankis.

**Išoriniai aktoriai** (kitos sistemos):

| Aktorius | PA | Kodas |
|---|---|---|
| VIN išorinė sistema | Sukurti automobilį | siūloma `apps/vehicles/vin_client.py` (Gustas) |
| Stripe | Apmokėti sąskaitą, Redaguoti sąskaitą | `apps/billing/stripe_client.py` |
| El. pašto serveris | Redaguoti užsakymą | Django `MAILERS` (SMTP per `EMAIL_HOST`) |
| Laikmatis | Prognozuoti dalies poreikį | `manage.py prognozuoti_dalis --laikmatis` |

## Teisių matrica

✅ – leidžiama pagal projektą · ❌ – neleidžiama. Atsakingas – kas kuria PA (spalva diagramose).

| PA | Atsakingas | Posistemė | Aktorius diagramoje | Klientas | Vadybininkas | Meistras |
|---|---|---|---|:-:|:-:|:-:|
| Prisijungti | Kristupas | Vizitų ir IS naud. | IS naudotojas | ✅ | ✅ | ✅ |
| Registruotis | Martynas | Vizitų ir IS naud. | Vizitų naudotojas¹ | ✅ | ✅ | ❌ |
| Redaguoti paskyrą | Lukas | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| Šalinti paskyrą | Lukas | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| Sukurti vizitą | Lukas | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| Peržiūrėti vizitą | Lukas | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| Redaguoti vizitą | Lukas | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| Peržiūrėti automobilį | Viltė | Vizitų ir IS naud. | IS naudotojas | ✅ | ✅ | ✅ |
| Sukurti automobilį | Viltė | Vizitų ir IS naud. | Vizitų naudotojas + VIN sistema | ✅ | ✅ | ❌ |
| Peržiūrėti sąskaitą | Martynas | Vizitų ir IS naud. | Vizitų naudotojas² | ✅ | ✅ | ❌ |
| Apmokėti sąskaitą | Lukas | Autom. funkcijų ir kliento | Klientas + Stripe | ✅ | ❌ | ❌ |
| Prognozuoti dalies poreikį | Martynas | Autom. funkcijų ir kliento | Laikmatis + Vadybininkas³ | ❌ | ✅ rezultatai | ❌ |
| Sukurti sąskaitą | Martynas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Redaguoti sąskaitą | Martynas | Vadybininko | Vadybininkas + Stripe | ❌ | ✅ | ❌ |
| Priskirti meistrą užsakymui | Kristupas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Įvesti dalį | Viltė | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Sukurti užsakymą | Kristupas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Sukurti paslaugą | Gustas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Redaguoti paslaugą | Gustas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Peržiūrėti paslaugą | Gustas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Sukurti darbuotoją | Kristupas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Redaguoti darbuotoją | Kristupas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Peržiūrėti darbuotoją | Kristupas | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| Peržiūrėti dalies likutį | Martynas | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |
| Redaguoti dalies likutį | Viltė | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |
| Peržiūrėti užsakymą | Gustas | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |
| Redaguoti užsakymą | Gustas | Darbuotojo | Darbuotojas + El. pašto serveris | ❌ | ✅ | ✅ |

¹ Registruojasi dar neprisijungęs asmuo; sekų diagramoje aktorius – IS naudotojas (`06_…` P1).
² Sekų diagramoje tik Vadybininkas (P2) – kode leidžiama abiem, klientas mato tik savo sąskaitas.
³ PA diagramoje Vadybininkas susietas su „Prognozuoti dalies poreikį“, bet sekų diagramoje jo nėra (P19) – kode
vadybininkas tik mato rezultatus Dalių sąrašo lange; prognozavimą paleidžia Laikmatis.

## Ką mato kiekviena rolė (meniu)

| Meniu punktas | Klientas | Vadybininkas | Meistras | Kodėl |
|---|:-:|:-:|:-:|---|
| Pagrindinis | ✅ | ✅ | ✅ | visi |
| Vizitai | ✅ | ✅ | ❌ | Vizitų naudotojas |
| Automobiliai | ✅ | ✅ | ✅ | Peržiūrėti automobilį – IS naudotojas |
| Užsakymai | ❌ | ✅ | ✅ | Darbuotojas |
| Darbuotojai | ❌ | ✅ | ❌ | Vadybininkas |
| Paslaugos | ❌ | ✅ | ❌ | Vadybininkas |
| Dalys | ❌ | ✅ | ✅ | Darbuotojas |
| Sąskaitos | ✅ | ✅ | ❌ | Vizitų naudotojas |
| Mano paskyra | ✅ | ✅ | ✅ | peržiūra visiems; redaguoti / šalinti – tik Klientas ir Vadybininkas |

## Duomenų matomumas

Iš esybių ryšių (Klientas *valdo* Automobilis, Vizitas): **Klientas mato tik savo** automobilius, vizitus,
sąskaitas. Vadybininkas mato visus. Meistras – užsakymus ir dalis.

## Taisyklės kodui

- Kiekvienas view saugomas `apps/main/roles.py::role_required(...)` pagal šią lentelę. `role_required()` be argumentų
  (bet kuri rolė) – tik PA, kurių aktorius IS naudotojas, pagrindiniam langui ir savo paskyros peržiūrai.
- Meniu – `apps/main/context_processors.py::NAV_ITEMS`; mygtukai šablonuose – tik rolėms, turinčioms tą PA.
- Apribojimai, kurių projekte nėra (pvz. „meistras mato tik jam priskirtus užsakymus“), yra **prielaidos** – žymėti
  `# PRIELAIDA:` ir suderinti su komanda.
