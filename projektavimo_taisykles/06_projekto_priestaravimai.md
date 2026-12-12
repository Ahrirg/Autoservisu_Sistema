# 06. Projekto neatitikimai ir prieštaravimai

Visi rasti neatitikimai tarp pačių projektavimo artefaktų (PA diagrama, sekų diagramos, analizės klasių
diagramos, duomenų srautų diagramos, funkcijų hierarchija, esybių klasių diagrama, `DB/script.ddl`,
navigavimo planas). Peržiūrėta 2026-12-12.

**Kaip naudoti programuojant:** kol komanda nepriėmė sprendimo, elgtis pagal stulpelį **„Kaip elgtis dabar“**
ir kode palikti `# TODO(projektas): Pn`. Priėmus sprendimą – įrašyti jį stulpelyje „Sprendimas“ ir pataisyti
diagramą MagicDraw'e.

Svarba: 🔴 – keičia sistemos elgseną arba duomenų modelį; 🟠 – diagramos viena kitai prieštarauja, bet
ketinimas aiškus; 🟡 – kosmetika (pavadinimai, rašybos klaidos, išdėstymas).

Atsakingas – pagal spalvą diagramose: **MM** Martynas Matutis, **VG** Viltė Gluoksnytė,
**KP** Kristupas Paulauskas, **LD** Lukas Dargevičius, **GŠ** Gustas Šadbaras, **Visi** – bendros diagramos.

---

## A. Esybių klasių diagrama ir DDL

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P5 | 🔴 | Visi (KP, MM) | **Nėra ryšio Užsakymas ↔ Dalis**, nors „Sukurti užsakymą“ sekų diagramoje renkamos dalys, DSD „Užsakymo sukūrimas“ skaito Dalis, analizės klasės „Peržiūrėti / Redaguoti užsakymą“ jungiasi su Dalis, o prognozavimas skaito „Užsakymų istoriją“. | `esybiu_klases.png`, DDL vs PA17, PA26, PA27, PA12 | Įgyvendinta `UzsakymoDalis(uzsakymas, dalis, kiekis)`. | Pasiūlyta: esybių diagramoje pridėti asociaciją Užsakymas 0..* — 0..* Dalis su asociacijos klase **UžsakymoDalis** (`kiekis : int`). Laukia komandos patvirtinimo. |
| P4 | 🔴 | KP | „Sukurti užsakymą“: renkamas **automobilis**, bet esybių modelyje Užsakymas privalomai ir unikaliai susietas su **Vizitu**, tiesioginio ryšio su Automobiliu nėra. DSD „Užsakymo sukūrimas“ skaito Automobilis, bet neskaito Vizitas. | `sukurti_uzsakyma.png`, vadybininko DSD vs `esybiu_klases.png`, DDL | Užsakymas kuriamas iš vizito; automobilis – `uzsakymas.vizitas.automobilis`. | |
| P12 | 🟠 | Visi | Ryšių „Vadybininkas **valdo** Automobilis / Vizitas / Paslauga / Dalis / Užsakymas / Sąskaita / Meistras“ ir „Meistras valdo Dalis“ prasmė neaprašyta. `Automobilis.fk_Vadybininkas` ir `Dalis.fk_Meistras` – NOT NULL, nors automobilį kuria ir klientas (PA9), o dalis su meistru niekaip nesusieta jokiame PA. | `esybiu_klases.png`, DDL | FK neprivalomi, `editable=False`; `Uzsakymas.vadybininkas` ir `Saskaita.vadybininkas` – privalomi. | FK sukurti kaip neprivalomi ir `editable=False` (nerodomi formose, nustatomi kode). |
| P10 | 🟠 | LD | Vizitas turi ir `fk_Klientas`, ir `fk_Automobilis`, nors automobilis jau priklauso klientui – galima nesutaptis. | DDL | Tikrinti `vizitas.klientas == vizitas.automobilis.savininkas`. | |
| P11 | 🟠 | Visi | Būsenų sąrašai neapibrėžti: yra tik numatytosios reikšmės (Vizitas „Suplanuotas“, Užsakymas „Naujas“, Sąskaita „Neapmoketa“), sekų diagramoje dar „Apmokėta“. | DDL, `apmoketi_saskaita.png` | Naudoti tik apibrėžtas; kitas derinti. | Sąskaita: tik „Neapmokėta“ / „Apmokėta“. Vizitas: numatyta „Suplanuotas“. Kitos vizito/užsakymo būsenos – dar derinti. |
| P8 | 🟠 | Visi | Netinkami tipai: `Vizitas.laikas` – `date`, `Automobilis.pagaminimoMetai` – `date`, `stripeMokejimoId` / `stripeId` – `int` (Stripe ID tekstas, pvz. `pi_...`), `Dalis.katalogoNr` – `int` (kodai turi raidžių), pinigai – `float`. | DDL | Techninė pataisa, prasmė nekeičiama. | `laikas` – TimeField; `pagaminimo_metai` – neprivalomas skaičius; Stripe ID – CharField; `katalogo_nr` – CharField; pinigai – Decimal. |
| P13 | 🟠 | Visi | DDL nevalidus SQL: lentelių vardai `2 Esybių klasės.X`, FK stulpeliai be tipų (`fk_Vadybininkasid_Naudotojas,`), `typeSelector` be tipo, kelios FK be `CONSTRAINT` (`Vizitas.fk_Klientas`, `Dalis.fk_Meistras`, `Automobilis.fk_Vadybininkas`, `UzsakymoPaslauga.fk_Uzsakymas`). | DDL | DB kuria Django migracijos; DDL – tik nuoroda. | |
| P14 | 🟡 | Visi | `Naudotojas` turi ir `role`, ir `typeSelector` – ta pati informacija dviem stulpeliais. | DDL | Rolė išvedama iš profilio. | |
| P15 | 🟡 | KP | `Meistras.idarbinimoData` klasių diagramoje yra, bet DDL jai nėra CHECK (kitiems meistro atributams yra). | DDL | Laikoma privaloma. | |
| P16 | 🟡 | GŠ | `Paslauga`: visi atributai (ir `pavadinimas`, `kaina`) DDL leidžia NULL. | DDL | Pavadinimas, kaina, trukmė – privalomi. | |
| P17 | 🟡 | LD, MM | Stripe ID saugomas dviejose vietose: `Saskaita.stripeMokejimoId` ir `Mokejimas.stripeId`. | DDL | Abu laukai paliekami. | |
| P18 | 🟡 | MM | „Prognozuoti dalies poreikį“ reikalauja „pažymėti, kad prognozei trūksta duomenų“, bet `DaliesPrognoze` tam lauko neturi. | `prognozuoti_dalies_poreiki.png` vs esybės | Žyma – `DaliesPrognoze(kiekis=0, patikimumas=0)`. | |

## B. Panaudojimo atvejai ir aktoriai

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P1 | 🔴 | MM | **Registracijoje renkamas paskyros tipas (vadybininkas / klientas)** – bet kas gali susikurti vadybininko paskyrą, nors darbuotojus kuria vadybininkas (PA22). Be to, PA diagramoje „Registruotis“ priskirta *Vizitų naudotojui* (jau registruotiems Klientui ir Vadybininkui), o sekų diagramoje aktorius – *IS naudotojas* (įskaitant Meistrą). | `registruotis.png`, PA diagrama | Įgyvendinta kaip sekų diagramoje. | Komandai nuspręsti, ar riboti vadybininko registraciją. |
| P2 | 🟠 | MM | „Peržiūrėti sąskaitą“ PA diagramoje – *Vizitų naudotojas* (Klientas + Vadybininkas), sekų diagramoje – tik *Vadybininkas*. | PA diagrama vs `perziureti_saskaita.png` | Leidžiama abiem (klientas turi matyti sąskaitą, kad galėtų apmokėti). | |
| P19 | 🟠 | MM | „Prognozuoti dalies poreikį“: sekų diagramoje inicijuoja tik *Laikmatis*, analizės klasių diagramoje yra ir *Vadybininkas* → Dalių sąrašo langas → Prognozavimo valdiklis; PA diagramoje ryšys su Vadybininku neaiškus. | PA diagrama, `prognozuoti_dalies_poreiki.png` (sekų ir analizės) | Paleidžia tik Laikmatis; Vadybininkas mato rezultatus Dalių sąrašo lange. | Įgyvendinta: rankinio paleidimo mygtuko nėra. |
| P20 | 🟠 | VG | „Sukurti automobilį“ gali ir Vadybininkas (Vizitų naudotojas), bet nenurodyta, kuriam klientui automobilis priskiriamas (Klientas *valdo* Automobilis). | PA diagrama, `sukurti_automobili.png` | Vadybininkui reikės kliento pasirinkimo. | |
| P21 | 🟡 | Visi | Funkcijų hierarchijoje yra funkcijos be atskiro PA: „Automobilio VIN patikrinimas išorinėje sistemoje“ (GŠ) – PA „Sukurti automobilį“ (VG) dalis; „El. laiškų siuntimas kliento informavimui“ (VG) – PA „Redaguoti užsakymą“ (GŠ) dalis. Atsakomybė persidengia. | `funkciju_hierarchija.png` vs PA diagrama | Įgyvendinti kaip PA dalis; susitarti, kas rašo kodą. | |
| P22 | 🟡 | Visi | Pavadinimai nesutampa: „Automatinis mechaniko priskyrimas užsakymui“ ↔ „Priskirti meistrą užsakymui“, „Dalies įvedimas į dalių likučių sąrašą“ ↔ „Įvesti dalį“, „Dalies likučių peržiūra“ ↔ „Peržiūrėti dalies likutį“, „Registracija“ ↔ „Registruotis“. | funkcijų hierarchija vs PA diagrama | Laikoma tuo pačiu. | |

## C. Sekų diagramos

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P3 | 🔴 | MM | „Redaguoti sąskaitą“: **sargai sukeisti** – `[Sąskaita apmokėta]` → redagavimo forma, `[Sąskaita neapmokėta]` → „apmokėtos sąskaitos redaguoti negalima“. | `redaguoti_saskaita.png` | Redaguoti galima tik neapmokėtą. | Įgyvendinta: redaguoti galima tik neapmokėtą sąskaitą (`billing.views.invoice_edit`). |
| P23 | 🟠 | MM | „Redaguoti sąskaitą“ sekų diagramoje **nėra Stripe**, nors PA diagramoje Stripe prijungtas, analizės klasėse yra „Stripe sąsaja“, o DSD siunčia naujus sąskaitos duomenis į Stripe. | `redaguoti_saskaita.png` vs PA, analizės klasės, DSD | Stripe atnaujinamas, jei sąskaitai jau sukurtas Stripe mokėjimas. | |
| P24 | 🟠 | MM | „Registruotis“: „6: Išsaugoti duomenis“ nubraižyta prieš alt fragmentą – duomenys išsaugomi dar prieš patikrinant, ar jie teisingi ir ar paskyra neegzistuoja. | `registruotis.png` | Išsaugoma tik po sėkmingos patikros. | |
| P25 | 🟠 | GŠ | „Redaguoti užsakymą“: el. laiškas klientui siunčiamas (5) **prieš** išsaugant duomenis (6) – jei išsaugoti nepavyks, laiškas jau išsiųstas. | `redaguoti_uzsakyma.png` | Siųsti po sėkmingo išsaugojimo. | |
| P26 | 🟠 | LD | „Apmokėti sąskaitą“: nėra žingsnio „sukurti Mokėjimas įrašą“, nors DSD rašo į Mokėjimas, o analizės klasėse yra esybė Mokėjimas. | `apmoketi_saskaita.png` vs DSD, analizės klasės | Sėkmingo mokėjimo metu kurti `Mokejimas`. | |
| P6 | 🟠 | MM | „Prognozuoti dalies poreikį“: alt / opt sargų užrašai persidengę („[pakanka istorinių duomenų]“ ir „[likutis mažesnis už prognozuojamą poreikį]“ suklijuoti), neaišku, kur baigiasi fragmentai; „Sukurti pranešimą vadybininkui“ neturi jokio išvesties kanalo (nei esybės, nei DSD srauto). | `prognozuoti_dalies_poreiki.png` | Logika pagal `02_...` PA12; pranešimas rodomas Dalių sąrašo lange. | Įgyvendinta pagal `02_...` PA12 (`apps/inventory/prognozavimas.py`). |
| P7 | 🟠 | VG | „Sukurti automobilį“: naudotojas įveda **tik VIN** (duomenis grąžina VIN sistema), o DSD – „Automobilio duomenys, VIN“. | `sukurti_automobili.png` vs DSD | VIN privalomas, kiti laukai – iš VIN sistemos arba įvedami. | |
| P27 | 🟡 | LD | „Sukurti vizitą“, „Redaguoti vizitą“: alt turi tik „laikas laisvas / užimtas“ – nėra šakos neteisingiems duomenims; patikra pavadinta „Peržiūrėti įvestus duomenis“. | `sukurti_vizita.png`, `redaguoti_vizita.png` | Tikrinti ir duomenis, ir laiką. | |
| P28 | 🟡 | KP | „Peržiūrėti darbuotoją“: opt [nori ieškoti] viduje žinutė „3: Pasirinkti darbuotoją“ (turėtų būti „Įvesti paieškos kriterijus“), grįžtamoji žinutė „8: Patikrinti darbuotojo duomenis“ (turėtų būti „Pateikti darbuotojo duomenis“). | `perziureti_darbuotoja.png` | Pagal prasmę. | |
| P29 | 🟡 | GŠ | „Sukurti paslaugą“: grįžtamoji žinutė „6“ nubraižyta virš alt sargo. | `sukurti_paslauga.png` | – | |

## D. Analizės klasių diagramos

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P30 | 🟠 | MM, LD, VG | **Nėra analizės klasių diagramų** 9 PA: Registruotis (MM), Peržiūrėti sąskaitą (MM), Redaguoti paskyrą, Šalinti paskyrą, Sukurti / Peržiūrėti / Redaguoti vizitą (LD), Sukurti automobilį, Peržiūrėti automobilį (VG). | `analizes_klasiu_diagramos/` | Langus imti iš navigavimo plano. | |
| P9 | 🟠 | KP | „Prisijungti“: yra „Darbuotojų sąrašo langas“ ir esybė „Klientas“ (turėtų būti Naudotojas, o po prisijungimo – Pagrindinis langas). | `analizes_klasiu_diagramos/prisijungti.png` | Tikrinamas Naudotojas, po prisijungimo – Pagrindinis langas. | |
| P31 | 🟠 | LD | „Apmokėti sąskaitą“: nėra „Stripe sąsajos“ ir Stripe aktoriaus, nors PA ir sekų diagramose Stripe yra. | `analizes_klasiu_diagramos/apmoketi_saskaita.png` | Stripe kvietimai per `apps/billing/stripe_client.py`. | |
| P32 | 🟠 | MM | „Sukurti sąskaitą“: Sąskaitos valdiklis jungiasi tik su Sąskaita, nors sekų diagramoje rodomas užsakymų sąrašas ir forma su užsakymo duomenimis (reikia esybės Užsakymas). | `analizes_klasiu_diagramos/sukurti_saskaita.png` | Valdiklis skaito ir Užsakymą. | |
| P33 | 🟠 | KP | „Sukurti užsakymą“: valdiklis jungiasi su Automobilis, Paslauga, Užsakymas, bet ne su **Dalis** (sekų diagramoje renkamos dalys) ir ne su **Vizitas** (P4). | `analizes_klasiu_diagramos/sukurti_uzsakyma.png` | Žr. P4, P5. | |
| P34 | 🟠 | KP | „Sukurti darbuotoją“: tik esybė Meistras (DSD rašo ir į Naudotojas), vadybininko sukurti neįmanoma. „Redaguoti darbuotoją“: nėra nė vienos esybės. | `sukurti_darbuotoja.png`, `redaguoti_darbuotoja.png` | Rašyti į Naudotojas + Meistras / Vadybininkas. | |

## E. Duomenų srautų diagramos

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P35 | 🟠 | MM | Asmeninėje DSD prognozė rašoma į **Dalis** („Dalies poreikio prognozė“), saugyklos „Dalies prognozė“ nėra; posistemės DSD – rašoma į **Dalies prognozė**. | `martyno_duomenu_srautu_diagrama.png` vs `automatiniu_funkciju_ir_kliento_posisteme.png` | Rašoma į abi (`DaliesPrognoze` + `Dalis.prognozuojamas_poreikis`). | |
| P36 | 🟠 | MM | Posistemės DSD srautas „Prognozuojamas kiekis“ nubrėžtas tarp prognozavimo ir saugyklos **Užsakymas** – prognozė į užsakymus nerašoma (turėtų būti tik „Užsakymų istorija“ iš Užsakymas). | `automatiniu_funkciju_ir_kliento_posisteme.png` | Iš Užsakymas tik skaitoma istorija. | |
| P37 | 🟠 | LD | Asmeninėje DSD „Sąskaitos apmokėjimas“ nerašo į **Mokėjimas**, posistemės DSD – rašo. | `luko_duomenu_srautu_diagrama.png` vs posistemės DSD | Rašyti į Mokėjimas. | |
| P38 | 🟠 | VG | Asmeninėje DSD „Automobilio sukūrimas“ nėra **VIN išorinės sistemos**, posistemės DSD – yra. | `viltes_duomenu_srautu_diagrama.png` vs `vizitu_ir_is_naudotojo_posisteme.png` | VIN tikrinamas. | |
| P39 | 🟠 | VG, GŠ | Laiškas klientui nubrėžtas dukart: atskiras procesas „El. laiškų siuntimas kliento informavimui“ (Užsakymas → El. pašto serveris, VG DSD) ir srautas iš „Užsakymo redagavimas“ (darbuotojo posistemės DSD). Gusto asmeninėje DSD „Užsakymo redagavimas“ laiško nesiunčia. | `viltes_…`, `gusto_…`, `darbuotoju_posisteme.png` | Laiškas siunčiamas kaip „Redaguoti užsakymą“ dalis. | |
| P40 | 🟡 | Visi | DSD saugyklos – Naudotojas ir Meistras, bet ne Klientas / Vadybininkas, nors tai atskiros esybės (pvz. Registracija rašo tik į Naudotojas, nors klientui privalomas adresas). | visos DSD | Rašyti ir į profilio esybę. | |
| P41 | 🟡 | LD | „Vizito sukūrimas“ neskaito Automobilis ir Klientas, nors vizitas privalomai su jais susietas. | vizitų DSD | Skaityti. | |

## F. Navigavimo planas

| # | Svarba | Atsakingas | Neatitikimas | Kur | Kaip elgtis dabar | Sprendimas |
|---|:-:|---|---|---|---|---|
| P42 | 🟠 | Visi | „Sukurti sąskaitą“ sekų diagramoje prasideda užsakymų sąrašu, bet navigavimo plane iš Sąskaitos kūrimo lango užsakymų pasirinkimo nėra (ir nėra perėjimo Užsakymo peržiūra → Sąskaitos kūrimas). | `naudotojo_sasajos_navigavimo_planas.png` vs `sukurti_saskaita.png` | Užsakymų pasirinkimas – Sąskaitos kūrimo lango dalis. | |
| P43 | 🟠 | Visi | Galimai nepasiekiamas „Vizito redagavimo langas“ – rodyklė eina iš jo į Vizito peržiūros langą, o ne atvirkščiai (patikrinti MagicDraw'e). | navigavimo planas | Vizito peržiūra → redagavimas. | |
| P44 | 🟡 | Visi | Rašybos klaidos: „Nadotojo peržiūros langas“, „Paslagų kūrimo langas“; „Užsakymų redagavimo langas“ (dgs.) vs kiti vienaskaita. | navigavimo planas | – | |
| P45 | 🟡 | Visi | Kryžminiai perėjimai, kurių reikia PA eigai, nenubrėžti: Vizito peržiūra → Užsakymo kūrimas (užsakymas kuriamas iš vizito, P4), Automobilio peržiūra → Vizito kūrimas. | navigavimo planas | Leidžiami tik jei atitinka PA eigą; pažymėti komentaru. | |

---

## Svarbiausia komandai aptarti

1. **P5** – esybių diagramoje pridėti Užsakymas–Dalis ryšį (UžsakymoDalis su kiekiu).
2. **P4** – ar užsakymas kuriamas iš vizito (ERD), ar renkant automobilį (sekų diagrama).
3. **P1** – ar leisti registruotis vadybininku.
4. **P3, P23, P24, P25** – pataisyti sekų diagramas (sukeisti sargai, trūksta Stripe, išsaugojimo / laiško tvarka).
5. **P30** – nubraižyti trūkstamas 9 analizės klasių diagramas.
6. **P35–P39** – suvienodinti asmenines ir posistemių DSD.
