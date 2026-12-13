# 03. Duomenų modelis

Šaltiniai: modelio „Esybių klasių diagrama“ (paketas „2 Esybių klasės“), SQL diagrama (paketas
„7 Duomenų bazės schema“) ir jos sugeneruotas `DB/script.ddl`. Atsakingas – pagal spalvą esybių diagramoje.

**DB kūrimas:** domeno lentelės kuriamos **iš `DB/script.ddl`**, ne Django migracijomis (`migrate` pirma paleidžia
DDL – `apps/main/db_schema.py`). Visi domeno modeliai – `managed = False` su `db_table` / `db_column` pagal DDL.
Pakeitus DDL: pakeisti `DB/script.ddl`, pataisyti modelius, perkurti DB (`docker compose down -v`).

**Taisyklės:**
- Django modeliai turi atitikti šias esybes. Naujų esybių ar laukų **nepridėti** be komandos sprendimo (išimtis –
  `UzsakymoDalis`, žr. žemiau); suprojektuotų – neišmesti.
- Esybių diagramoje visų atributų kardinalumas `[1]`, todėl **privalomumą nustato DDL** (`NOT NULL` / `CHECK`).
- Tipų atitikmenys: `String` → `CharField`/`TextField`; `int` → `IntegerField`/`PositiveIntegerField`;
  pinigai (`float`) → `DecimalField(max_digits=10, decimal_places=2)`; `date` → `DateField`; `boolean` → `BooleanField`.
- Kur modelio tipas netinkamas, kode taikoma techninė pataisa (žr. stulpelį „Kode“ ir `06_…` P8, P54, P58).

## Esybės pagal atsakingus narius

| Esybė | Atsakingas | Django modelis |
|---|---|---|
| Naudotojas | Kristupas | `accounts.Naudotojas` (`AUTH_USER_MODEL`, DDL lentelė `Naudotojas`) |
| Meistras | Kristupas | `accounts.Meistras` (proxy, `typeSelector = 'Meistras'`) |
| Klientas | Martynas | `accounts.Klientas` (proxy, `typeSelector = 'Klientas'`) |
| Vadybininkas | Lukas | `accounts.Vadybininkas` (proxy, `typeSelector = 'Vadybininkas'`) |
| Automobilis | Viltė | `vehicles.Automobilis` |
| Vizitas | Lukas | `vehicles.Vizitas` |
| Paslauga | Gustas | `services.Paslauga` |
| Užsakymas | Gustas | `orders.Uzsakymas` |
| Dalis | Viltė | `inventory.Dalis` |
| Dalies prognozė | Martynas | `inventory.DaliesPrognoze` |
| Sąskaita | Martynas | `billing.Saskaita` |
| Mokėjimas | Lukas | `billing.Mokejimas` |
| *UžsakymoDalis* (pridėta) | Kristupas / Martynas | `orders.UzsakymoDalis` |

## Atributai

### Naudotojas (abstrakti bazė; paveldi Klientas, Vadybininkas, Meistras)
| Atributas | Modelyje | Privalomas (DDL) | Kode |
|---|---|:-:|---|
| vardas | String | ✅ | `first_name` |
| pavardė | String | ✅ | `last_name` |
| elPastas | String | ✅ | `email` (registruojant – unikalus) |
| prisijungimoVardas | String | ✅ | `username` (unikalus formose) |
| slaptazodis | String | ✅ | `password` (Django hash) |
| typeSelector | String | ✅ | `tipas` – rolė (`Klientas` / `Vadybininkas` / `Meistras`); `apps/main/roles.py` |
| sukurimoData | date | ✅ | `sukurimo_data` |

Visų rolių laukai – toje pačioje lentelėje (DB NULL), rolei privalomus tikrina DDL `CHECK` ir rolės formos.

### Klientas
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| adresas | String | ✅ (CHECK) | `adresas` |
| sutinkaGautiPranesimus | Boolean, default false | ✅ | `sutinka_gauti_pranesimus` |
| ~~vardas~~ | String | – | perteklinis, jau yra Naudotojas (P50) – kode nėra |

### Vadybininkas
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| idarbinimoData | date | ✅ (CHECK) | `idarbinimo_data` |
| atlyginimas | float | ✅ (CHECK) | `atlyginimas` (Decimal) |
| darboTelefonas | String | ✅ (CHECK) | `darbo_telefonas` |

### Meistras
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| kvalifikacija | String | ✅ (CHECK) | `kvalifikacija` |
| darboStazas | int | ✅ | `darbo_stazas` |
| valandinisIkainis | Real | ✅ | `valandinis_ikainis` (Decimal) |
| idarbinimoData | date | ✅ (DDL be CHECK – P15) | `idarbinimo_data` |
| maxUzsakymuSkaicius | int | ✅ | `max_uzsakymu_skaicius` |
| uzimtas | Boolean, default false | ✅ | `uzimtas` |

### Automobilis
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| vin | String | ✅ | `vin` (unikalus, 17 simb.) |
| valstybinisNr | String | ✅ | `valstybinis_nr` |
| marke | String | ✅ | `marke` |
| modelis | String | ✅ | `modelis` |
| pagaminimoMetai | date | ❌ | `pagaminimo_metai` – **sveikas skaičius** (P58) |
| rida | int | ❌ | `rida` |
| kuroTipas | String | ❌ | `kuro_tipas` (pasirinkimai) |
| vinPatikrintas | boolean, default false | ✅ | `vin_patikrintas` |

### Vizitas
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| data | date | ✅ | `data` |
| laikas | date | ✅ | `laikas` – **TimeField** (P54) |
| problemosAprasymas | String | ❌ | `problemos_aprasymas` |
| busena | String, default 'Suplanuotas' | ✅ | `busena`, numatyta `suplanuotas` |
| sukurimoData | date | ✅ | `sukurimo_data` |

### Paslauga
| Atributas | Modelyje | Privalomas (DDL) | Kode |
|---|---|:-:|---|
| pavadinimas | String | ❌ (P16) | privalomas |
| aprasymas | String | ❌ | neprivalomas |
| kaina | float | ❌ (P16) | privalomas (Decimal) |
| trukmeValandomis | float | ❌ (P16) | privalomas |
| reikalingaKvalifikacija | String | ❌ | neprivalomas |

### Užsakymas
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| sukurimoData | date | ✅ | `sukurimo_data` |
| planuojamaPabaigosData | date | ❌ | `planuojama_pabaigos_data` |
| busena | String, default 'Naujas' | ✅ | `busena`, numatyta `naujas` |
| bendraKaina | float, default 0 | ✅ | `bendra_kaina` (Decimal, **su PVM**) |
| pastaba | String | ❌ | `pastaba` |

### Dalis
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| pavadinimas | String | ✅ | `pavadinimas` |
| gamintojas | String | ❌ | `gamintojas` |
| katalogoNr | int | ❌ | `katalogo_nr` – **tekstas, unikalus** („dalies kodas“, P58) |
| kaina | float | ✅ | `kaina` (Decimal) |
| likutis | int, default 0 | ✅ | `likutis` |
| minimalusLikutis | int, default 0 | ✅ | `minimalus_likutis` |
| prognozuojamasPoreikis | int | ❌ | `prognozuojamas_poreikis` – rašo tik prognozavimas; `None` = neprognozuota / trūksta duomenų |
| vieta | String | ❌ | `vieta` |

### Dalies prognozė
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| data | date | ✅ | `data` |
| kiekis | int | ✅ | `kiekis` (poreikis 4 savaitėms) |
| patikimumas | numeric(4,3) | ✅ | `patikimumas` (0–1, Decimal) |
| pakankaDuomenu | boolean, default true | ✅ | `pakanka_duomenu` (`False` = prognozei trūksta duomenų, P18) |

### Sąskaita
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| israsymoData | date, default CURRENT_DATE | ✅ | `israsymo_data` |
| apmokejimoTerminas | date | ✅ | `apmokejimo_terminas` |
| suma | float | ✅ | `suma` (be PVM) |
| pvmSuma | float | ✅ | `pvm_suma` |
| busena | String, default 'Neapmoketa' | ✅ | `busena`: tik `neapmoketa` / `apmoketa` |
| apmokejimoData | date | ❌ | `apmokejimo_data` |

### Mokėjimas
| Atributas | Modelyje | Privalomas | Kode |
|---|---|:-:|---|
| data | date | ✅ | `data` |
| suma | float | ✅ | `suma` |
| budas | String | ✅ | `budas` |
| stripeId | String | ❌ | `stripe_id`; sąskaitos Stripe ID – `Saskaita.stripe_mokejimo_id` (savybė, paskutinis mokėjimas) |

### UžsakymoDalis (pridėta – `06_…` P5)
| Atributas | Tipas | Privalomas | Kode |
|---|---|:-:|---|
| kiekis | int `{>= 1}` | ✅ | `kiekis` |

Užsakymas 0..* — naudoja — 0..* Dalis; pirminis raktas – pora (dalis, užsakymas). Naudoja „Sukurti užsakymą“ (pasirinktos dalys),
„Prognozuoti dalies poreikį“ (sunaudojimo istorija), „Peržiūrėti užsakymą“.

## Ryšiai

| Ryšys (pavadinimas) | Kardinalumas | DB | Kode |
|---|---|---|---|
| Klientas — **valdo** — Automobilis | 1 — 0..* | `fk_Klientas` NOT NULL | `Automobilis.savininkas` |
| Klientas — Vizitas | per automobilį | DDL rakto nėra | `Vizitas.klientas` – savybė (`automobilis.savininkas`) |
| Automobilis — **turi** — Vizitas | 1 — 0..* | `fk_Automobilis` NOT NULL | `Vizitas.automobilis` |
| Vizitas — **susietas su** — Užsakymas | 1 — 0..1 | `fk_Vizitas` NOT NULL UNIQUE | `Uzsakymas.vizitas` (OneToOne) |
| Paslauga — **turi** — Užsakymas | 1..* — 0..* | lentelė `UzsakymoPaslauga` | `Uzsakymas.paslaugos` (M2M; ≥ 1 paslauga) |
| Meistras — **valdo** — Užsakymas | 1 — 0..* | `fk_Meistras` NULL | `Uzsakymas.meistras` (kol nepriskirtas – NULL) |
| Užsakymas — **apmokestinamas** — Sąskaita | 1 — 0..1 | `fk_Uzsakymas` NOT NULL UNIQUE | `Saskaita.uzsakymas` (OneToOne) |
| Sąskaita — **apmokama** — Mokėjimas | 1 — 0..* | `fk_Saskaita` NOT NULL | `Mokejimas.saskaita` |
| Dalis — **turi** — Dalies prognozė | 1 — 0..* | `fk_Dalis` NOT NULL | `DaliesPrognoze.dalis` |
| Užsakymas — *naudoja* — Dalis (pridėta) | 0..* — 0..* | `UzsakymoDalis` | `Uzsakymas.dalys` (through) |
| Vadybininkas — **administruoja** — Naudotojas | 1 — 0..* | `Naudotojas.fk_Vadybininkas` NULL | `Naudotojas.administruojantis_vadybininkas` |
| Vadybininkas — Automobilis / Vizitas | 1 — 0..* | NULL | `vadybininkas`, neprivalomas, `editable=False` |
| Vadybininkas — Paslauga / Dalis | 1 — 0..* | NOT NULL | `vadybininkas`, privalomas, `editable=False` (nustato vaizdas) |
| Vadybininkas — **valdo** — Užsakymas | 1 — 0..* | NOT NULL | `Uzsakymas.vadybininkas` (privalomas) |
| Vadybininkas — **valdo** — Sąskaita | 1 — 0..* | NOT NULL | `Saskaita.vadybininkas` (privalomas) |

Pastabos:
- **Automobilis užsakymui** – per vizitą: `uzsakymas.vizitas.automobilis` (savybė `uzsakymas.automobilis`, P4).
- **Klientas** – per automobilį: `vizitas.klientas` = `vizitas.automobilis.savininkas` (filtruoti
  `automobilis__savininkas=...`).

## Įgyvendinimo susitarimai

- **PVM:** užsakymo `bendra_kaina` – su PVM. Sąskaitos `suma = bendra_kaina / (1 + PVM_TARIFAS)`, `pvm_suma` = skirtumas
  (`apps/billing/models.py::israsyti_sumas`; `PVM_TARIFAS = 0.21` nustatymuose).
- **Prognozė:** `Dalis.prognozuojamas_poreikis` – poreikis artimiausioms 4 savaitėms. Algoritmas – `apps/inventory/prognozes_modeliai.py`:
  poreikio klasifikacija (Syntetos–Boylan ADI / CV²), modeliai SVV, Holt'o slopinamo trendo glodinimas, tiesinė regresija,
  TSB; parametrų tinklelio paieška; atgalinis testavimas; ansamblis su svoriais ∝ 1/MAE; patikimumas = 1 − WAPE.
- **Pranešimas vadybininkui** (prognozavimas) – atskiros esybės nėra: rodomas Dalių sąrašo lange (dalys, kurių
  `likutis < prognozuojamas_poreikis`) ir išvedamas Laikmačio žurnale.
- **Būsenos** (P11): Sąskaita – Neapmokėta / Apmokėta; Vizitas – numatyta Suplanuotas; Užsakymas – numatyta Naujas.
  Kitos vizito / užsakymo būsenos kode (Patvirtintas, Atliktas, Vykdomas …) – dar derinti.

## Ko modelyje NĖRA (nekurti be sprendimo)

Sąskaitos numerio (`saskaitos_nr` – sąskaita identifikuojama `#pk`), pranešimų lentelės, tiekėjų, automobilio istorijos,
administratoriaus profilio, slaptažodžio atkūrimo.
