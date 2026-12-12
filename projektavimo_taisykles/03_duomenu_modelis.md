# 03. Duomenų modelis

Šaltiniai: `esybiu_klases.png` (esybių klasių diagrama) ir `DB/script.ddl`.
Modeliai (Django) turi atitikti šias esybes. **Naujų esybių ar laukų nepridėti** be komandos sprendimo;
suprojektuotų – neišmesti.

Tipų atitikmenys Django: `String/varchar` → `CharField`/`TextField`, `int` → `IntegerField`/`PositiveIntegerField`,
`float/Real` → `DecimalField` (pinigams) arba `FloatField`, `date` → `DateField`, `boolean` → `BooleanField`.
„Privalomas“ = DDL `NOT NULL` arba `CHECK` (Django: be `null=True, blank=True`).

## Naudotojas (abstrakti bazė) ir jo poklasiai

`Naudotojas` = Django `User` + profilis pagal rolę (OneToOne). Toks įgyvendinimas leidžiamas.

| Atributas | Tipas | Privalomas | Pastaba / Django |
|---|---|:-:|---|
| vardas | String | ✅ | `User.first_name` |
| pavarde | String | ✅ | `User.last_name` |
| elPastas | String | ✅ | `User.email` (registruojant – unikalus, žr. PA5) |
| prisijungimoVardas | String | ✅ | `User.username` |
| slaptazodis | String | ✅ | `User.password` (hash) |
| role | String | ✅ | Išvedama iš profilio (`apps/main/roles.py`) |
| sukurimoData | date, default CURRENT_DATE | ✅ | `User.date_joined` |

### Klientas (paveldi Naudotojas)
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| adresas | String | ✅ (CHECK) | – |
| sutinkaGautiPranesimus | Boolean | ✅ | false |

### Vadybininkas (paveldi Naudotojas)
| Atributas | Tipas | Privalomas |
|---|---|:-:|
| idarbinimoData | date | ✅ (CHECK) |
| atlyginimas | float | ✅ (CHECK) |
| darboTelefonas | String | ✅ (CHECK) |

### Meistras (paveldi Naudotojas)
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| kvalifikacija | String | ✅ (CHECK) | – |
| darboStazas | int | ✅ | – |
| valandinisIkainis | Real | ✅ | – |
| idarbinimoData | date | ✅ (klasių diagr.) | – |
| maxUzsakymuSkaicius | int | ✅ | – |
| uzimtas | Boolean | ✅ | false |

## Automobilis
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| vin | String | ✅ | – (praktiškai unikalus) |
| valstybinisNr | String | ✅ | – |
| marke | String | ✅ | – |
| modelis | String | ✅ | – |
| pagaminimoMetai | date | ❌ | – |
| rida | int | ❌ | – |
| kuroTipas | String | ❌ | – |
| vinPatikrintas | boolean | ✅ | false |

## Vizitas
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| data | date | ✅ | – |
| laikas | date (logiškai laikas → `TimeField`) | ✅ | – |
| problemosAprasymas | String | ❌ | – |
| busena | String | ✅ | **'Suplanuotas'** |
| sukurimoData | date | ✅ | CURRENT_DATE |

## Užsakymas
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| sukurimoData | date | ✅ | CURRENT_DATE |
| planuojamaPabaigosData | date | ❌ | – |
| busena | String | ✅ | **'Naujas'** |
| bendraKaina | float | ✅ | 0.0 (apskaičiuoja sistema) |
| pastaba | String | ❌ | – |

## Paslauga
| Atributas | Tipas | Privalomas |
|---|---|:-:|
| pavadinimas | String | (DDL leidžia NULL) |
| aprasymas | String | ❌ |
| kaina | float | (DDL leidžia NULL) |
| trukmeValandomis | float | (DDL leidžia NULL) |
| reikalingaKvalifikacija | String | ❌ |

## Dalis
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| pavadinimas | String | ✅ | – |
| gamintojas | String | ❌ | – |
| katalogoNr | int | ❌ | – („dalies kodas“ PA24 paieškai) |
| kaina | float | ✅ | – |
| likutis | int | ✅ | 0 |
| minimalusLikutis | int | ✅ | 0 |
| prognozuojamasPoreikis | int | ❌ | – (rašo tik PA12) |
| vieta | String | ❌ | – |

## DaliesPrognozė
| Atributas | Tipas | Privalomas |
|---|---|:-:|
| data | date | ✅ |
| kiekis | int | ✅ |
| patikimumas | float | ✅ |

## Sąskaita
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| israsymoData | date | ✅ | CURRENT_DATE |
| apmokejimoTerminas | date | ✅ | – |
| suma | float | ✅ | – (iš užsakymo) |
| pvmSuma | float | ✅ | – |
| busena | String | ✅ | **'Neapmoketa'** → 'Apmokėta' po sėkmingo mokėjimo |
| stripeMokejimoId | (DDL integer, realiai Stripe ID – tekstas) | ❌ | – |
| apmokejimoData | date | ❌ | – |

## Mokėjimas
| Atributas | Tipas | Privalomas |
|---|---|:-:|
| data | date | ✅ |
| suma | float | ✅ |
| budas | String | ✅ |
| stripeId | (DDL int, realiai Stripe ID – tekstas) | ❌ |

## UzsakymoDalis (pridėta, žr. `06_...` P5)
| Atributas | Tipas | Privalomas | Numatyta |
|---|---|:-:|---|
| kiekis | int (≥ 1) | ✅ | 1 |

Ryšiai: Užsakymas 1 — 0..* UzsakymoDalis, Dalis 1 — 0..* UzsakymoDalis (unikali pora užsakymas+dalis).
Naudoja: PA17 (pasirinktos dalys), PA12 (sunaudojimo istorija), PA27 (rodomos dalys).

## Ryšiai ir kardinalumai

| Ryšys | Iš | Į | Kardinalumas | DB (FK) |
|---|---|---|---|---|
| valdo | Klientas | Automobilis | 1 — 0..* | `Automobilis.fk_Klientas` NOT NULL |
| valdo | Klientas | Vizitas | 1 — 0..* | `Vizitas.fk_Klientas` NOT NULL |
| turi | Automobilis | Vizitas | 1 — 0..* | `Vizitas.fk_Automobilis` NOT NULL |
| susietas su | Vizitas | Užsakymas | 1 — 0..1 | `Uzsakymas.fk_Vizitas` NOT NULL **UNIQUE** |
| turi | Paslauga | Užsakymas | 1..* — 0..* | jungtinė lentelė `UzsakymoPaslauga` (užsakymas turi ≥1 paslaugą) |
| valdo | Meistras | Užsakymas | 1 — 0..* | `Uzsakymas.fk_Meistras` NULL (kol nepriskirtas) |
| apmokestinamas | Užsakymas | Sąskaita | 1 — 0..1 | `Saskaita.fk_Uzsakymas` NOT NULL **UNIQUE** |
| apmokama | Sąskaita | Mokėjimas | 1 — 0..* | `Mokejimas.fk_Saskaita` NOT NULL |
| turi | Dalis | DaliesPrognozė | 1 — 0..* | `DaliesPrognoze.fk_Dalis` NOT NULL |
| valdo | Meistras | Dalis | 1 — 0..* | `Dalis.fk_Meistras` NOT NULL |
| valdo | Vadybininkas | Meistras | 1 — 0..* | `Naudotojas.fk_Vadybininkas` (Meistro vadovas) |
| valdo | Vadybininkas | Automobilis | 1 — 0..* | `Automobilis.fk_Vadybininkas` NOT NULL |
| valdo | Vadybininkas | Vizitas | 1 — 0..* | `Vizitas.fk_Vadybininkas` NULL |
| valdo | Vadybininkas | Paslauga | 1 — 0..* | `Paslauga.fk_Vadybininkas` NOT NULL |
| valdo | Vadybininkas | Dalis | 1 — 0..* | `Dalis.fk_Vadybininkas` NOT NULL |
| valdo | Vadybininkas | Užsakymas | 1 — 0..* | `Uzsakymas.fk_Vadybininkas` NOT NULL |
| valdo | Vadybininkas | Sąskaita | 1 — 0..* | `Saskaita.fk_Vadybininkas` NOT NULL |

Pastabos:
- **Automobilis Užsakymui pasiekiamas per Vizitą** (`uzsakymas.vizitas.automobilis`) – tiesioginio ryšio
  Užsakymas → Automobilis modelyje nėra.
- **Ryšio Užsakymas ↔ Dalis modelyje nėra**, nors PA17 leidžia pasirinkti dalis – žr. `06_...` P5.
- „Vadybininkas valdo X“ FK reiškia atsakingą/sukūrusį vadybininką; kuriant įrašą jį nustatyti iš
  `request.user.vadybininkas` (kur NOT NULL – privaloma). Jei komanda nuspręs šių FK neįgyvendinti –
  užfiksuoti `06_...`.
- Būsenų reikšmės projekte apibrėžtos tik kaip numatytosios: Vizitas 'Suplanuotas', Užsakymas 'Naujas',
  Sąskaita 'Neapmoketa'/'Apmokėta'. Kitas būsenas (pvz. „Vykdomas“, „Atliktas“) naudoti galima tik suderinus
  su komanda ir įrašius čia.

## Įgyvendinimo susitarimai

- Užsakymo `bendra_kaina` laikoma **su PVM**; sąskaitos `suma` = bendra kaina / (1 + `PVM_TARIFAS`),
  `pvm_suma` = likutis (`apps/billing/models.py::israsyti_sumas`, `PVM_TARIFAS` = 0.21 nustatymuose).
- Prognozės algoritmas (`apps/inventory/prognozes_modeliai.py`): poreikio klasifikacija (Syntetos–Boylan ADI/CV²),
  modeliai SVV, Holt'o slopinamo trendo glodinimas, tiesinė regresija, TSB (protarpiniam poreikiui),
  parametrų tinklelio paieška, atgalinis testavimas (rolling origin) ir ansamblis su svoriais ∝ 1/MAE;
  patikimumas = 1 − WAPE.
- `Dalis.prognozuojamas_poreikis` – poreikis artimiausioms **4 savaitėms**; `None` = neprognozuota arba trūksta duomenų.
  „Trūksta duomenų“ žyma – `DaliesPrognoze` įrašas su `kiekis = 0`, `patikimumas = 0`.
- „Pranešimas vadybininkui“ (PA12) – atskiros esybės nėra: rodomas Dalių sąrašo lange vadybininkui
  (dalys, kurių `likutis < prognozuojamas_poreikis`) ir išvedamas laikmačio loge.

## Ko modelyje NĖRA (nekurti be sprendimo)
`saskaitos_nr` (sąskaita identifikuojama `#pk`), pranešimų (notification) lentelė, tiekėjai,
automobilio istorija, administratoriaus profilis, slaptažodžio atkūrimo žetonai (išskyrus Django standartą).
