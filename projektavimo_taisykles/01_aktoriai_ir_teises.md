# 01. Aktoriai ir teisės

Šaltinis: `panaudojimo_atveju_diagrama1.png`, `panaudojimo_atveju_diagrama2.png`.

## Aktorių hierarchija (paveldėjimas)

Abstraktūs aktoriai (grupės) – realios rolės juos paveldi:

| Abstraktus aktorius | Jį paveldi (realios rolės) |
|---|---|
| **IS naudotojas** | Klientas, Vadybininkas, Meistras |
| **Vizitų naudotojas** | Klientas, Vadybininkas |
| **Darbuotojas** | Vadybininkas, Meistras |

Realios rolės sistemoje: **Klientas**, **Vadybininkas**, **Meistras**.
**Administratoriaus rolės projekte nėra** (Django `/admin/` – tik kūrėjų įrankis, ne sistemos funkcija;
UI neturi rodyti „Administratorius“ kaip rolės).

Išoriniai aktoriai (sistemos, ne žmonės):

| Išorinis aktorius | Kur dalyvauja |
|---|---|
| VIN išorinė sistema | Sukurti automobilį |
| Stripe | Apmokėti sąskaitą, Redaguoti sąskaitą |
| El. pašto serveris | Redaguoti užsakymą (pranešimo laiškas klientui) |
| Laikmatis | Prognozuoti dalies poreikį (kas savaitę) |

## Posistemės

1. **Vizitų ir IS naudotojo posistemė**
2. **Automatinių funkcijų ir kliento posistemė**
3. **Vadybininko posistemė**
4. **Darbuotojo posistemė**

## Teisių matrica

✅ – leidžiama pagal projektą, ❌ – neleidžiama (nėra projekte).

| # | Panaudojimo atvejis | Posistemė | Aktorius diagramoje | Klientas | Vadybininkas | Meistras |
|---|---|---|---|:-:|:-:|:-:|
| 1 | Prisijungti | Vizitų ir IS naud. | IS naudotojas | ✅ | ✅ | ✅ |
| 2 | Peržiūrėti automobilį | Vizitų ir IS naud. | IS naudotojas | ✅ | ✅ | ✅ |
| 3 | Redaguoti paskyrą | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| 4 | Šalinti paskyrą | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| 5 | Registruotis | Vizitų ir IS naud. | Vizitų naudotojas* | ✅ | ✅ | ❌ |
| 6 | Sukurti vizitą | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| 7 | Peržiūrėti vizitą | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| 8 | Redaguoti vizitą | Vizitų ir IS naud. | Vizitų naudotojas | ✅ | ✅ | ❌ |
| 9 | Sukurti automobilį | Vizitų ir IS naud. | Vizitų naudotojas (+VIN sistema) | ✅ | ✅ | ❌ |
| 10 | Peržiūrėti sąskaitą | Vizitų ir IS naud. | Vizitų naudotojas* | ✅ | ✅ | ❌ |
| 11 | Apmokėti sąskaitą | Autom. f. ir kliento | Klientas (+Stripe) | ✅ | ❌ | ❌ |
| 12 | Prognozuoti dalies poreikį | Autom. f. ir kliento | Laikmatis (+Vadybininkas analizės diagramoje) | ❌ | ✅ (rezultatų matymas) | ❌ |
| 13 | Redaguoti sąskaitą | Vadybininko | Vadybininkas (+Stripe) | ❌ | ✅ | ❌ |
| 14 | Sukurti sąskaitą | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 15 | Priskirti meistrą užsakymui | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 16 | Įvesti dalį | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 17 | Sukurti užsakymą | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 18 | Peržiūrėti paslaugą | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 19 | Redaguoti paslaugą | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 20 | Sukurti paslaugą | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 21 | Redaguoti darbuotoją | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 22 | Sukurti darbuotoją | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 23 | Peržiūrėti darbuotoją | Vadybininko | Vadybininkas | ❌ | ✅ | ❌ |
| 24 | Peržiūrėti dalies likutį | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |
| 25 | Redaguoti dalies likutį | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |
| 26 | Redaguoti užsakymą | Darbuotojo | Darbuotojas (+El. pašto serveris) | ❌ | ✅ | ✅ |
| 27 | Peržiūrėti užsakymą | Darbuotojo | Darbuotojas | ❌ | ✅ | ✅ |

\* žr. `06_projekto_priestaravimai.md` (Registruotis – paskyros tipo pasirinkimas; Peržiūrėti sąskaitą – sekų diagramoje tik Vadybininkas).

Papildomai (iš PA turinio, ne naujos teisės):
- „Naudotojo peržiūros langas“ (savo paskyros peržiūra) navigacijos plane pasiekiamas iš pagrindinio lango
  – rodyti visiems prisijungusiems; redagavimo/šalinimo veiksmai – tik Klientui ir Vadybininkui.
- Klientas mato **tik savo** automobilius, vizitus ir sąskaitas (esybių ryšiai *Klientas valdo Automobilis / Vizitas*).

## Taisyklės kodui

- Teisės tikrinamos `apps/main/roles.py::role_required(...)` dekoratoriumi **kiekviename view** pagal šią lentelę.
  `role_required()` be argumentų (= bet kuri rolė) naudoti tik PA 1, 2 ir pagrindiniam langui / savo paskyros peržiūrai.
- Navigacijos meniu (`apps/main/context_processors.py::NAV_ITEMS`) turi rodyti punktą tik toms rolėms, kurios turi
  bent vieną to skyriaus PA. Mygtukai šablonuose – tik rolėms, kurios turi atitinkamą PA.
- Apribojimai, kurių projekte nėra (pvz. „meistras mato tik jam priskirtus užsakymus“, „meistras gali keisti tik būseną“)
  yra **prielaidos** – jei jas paliekate, pažymėkite `# PRIELAIDA:` komentaru ir suderinkite su komanda.
