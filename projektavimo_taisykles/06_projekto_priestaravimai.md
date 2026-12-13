# 06. Projekto neatitikimai (auditas pagal MagicDraw modelį)

**Šaltinis:** `projektavimo_failai/KMEM 01_Autoservisų sistema.mdzip`, analizuotas tiesiogiai iš modelio XML
(2026-12-12): panaudojimo atvejai, sekų diagramų žinutės ir fragmentai, analizės klasių diagramos,
duomenų srautai, esybės, SQL schema, navigavimo planas, sistemos architektūra.
Ankstesnė versija buvo sudaryta iš PNG paveikslėlių – kai kurie jos punktai pasirodė klaidingi
(pažymėti ❎).

## Kaip skaityti

Kiekvienas punktas turi:
- **Kas negerai** – paprastais žodžiais;
- **Kur** – kurioje diagramoje (ir kokia ji modelyje);
- **Kaip pataisyti diagramą** – ką konkrečiai pakeisti MagicDraw'e;
- **Kaip elgtis kode** – ką daryti programuojant, kol diagrama nepataisyta;
- **Būsena** – ar jau išspręsta kode / laukia sprendimo.

Svarba: 🔴 keičia sistemos elgseną arba duomenis · 🟠 diagramos viena kitai prieštarauja · 🟡 kosmetika.

Kode, kur elgiamasi pagal punktą, paliekamas komentaras `# TODO(projektas): Pn` arba nuoroda `(06_… Pn)`.

## Suvestinė

| Atsakingas | 🔴 | 🟠 | 🟡 | Punktai |
|---|:-:|:-:|:-:|---|
| [Martynas Matutis](#martynas-matutis) | 5 | 6 | 4 | P1, P2, P3, P6, P18, P19, P23, P24, P32, P35, P46, P47, P48, P49, P50 |
| [Kristupas Paulauskas](#kristupas-paulauskas) | 1 | 2 | 4 | P4, P14, P15, P28, P33, P34, P53 |
| [Lukas Dargevičius](#lukas-dargevičius) | 0 | 6 | 2 | P10, P26, P27, P31, P37, P54, P55, P56 |
| [Viltė Gluoksnytė](#viltė-gluoksnytė) | 0 | 3 | 1 | P7, P20, P38, P58 |
| [Gustas Šadbaras](#gustas-šadbaras) | 0 | 1 | 3 | P16, P25, P29, P60 |
| [Bendri (visi / keli nariai)](#bendri-visi-arba-keli-nariai) | 1 | 6 | 9 | P5, P8, P9, P11, P12, P13, P17, P21, P22, P39, P40, P44, P45, P61, P62, P63 |

Atšaukti (❎): P30, P36, P43 – žr. [skyriaus pabaigą](#atšaukti-punktai).

---

## Martynas Matutis

Atsakomybė: PA „Registruotis“, „Peržiūrėti sąskaitą“, „Sukurti sąskaitą“, „Redaguoti sąskaitą“,
„Peržiūrėti dalies likutį“, „Prognozuoti dalies poreikį“; esybės Klientas, Sąskaita, Dalies prognozė;
„Martyno duomenų srautų diagrama“.

### P1 🔴 Registracijoje galima pasirinkti „vadybininko“ paskyrą
- **Kas negerai:** sekų diagramoje „Registruotis“ yra žingsnis *„Pasirinkti paskyros tipą (vadybininkas / klientas)“*.
  Vadinasi, bet kas iš interneto gali susikurti vadybininko paskyrą ir matyti visų klientų duomenis, nors
  darbuotojus turėtų kurti vadybininkas (PA „Sukurti darbuotoją“). Be to, aktoriai nesutampa: PA diagramoje
  „Registruotis“ priskirta *Vizitų naudotojui* (tai jau prisiregistravę Klientas ir Vadybininkas), o sekų
  diagramoje gyvavimo linija – *IS naudotojas* (į jį įeina ir Meistras).
- **Kur:** sekų diagrama „Registruotis“; PA diagrama.
- **Kaip pataisyti diagramą:** komandai nuspręsti. Rekomenduojama: pašalinti tipo pasirinkimą (registruojasi tik
  klientai), sekų diagramoje palikti aktorių „IS naudotojas“ arba sukurti aktorių „Neregistruotas naudotojas“.
- **Kaip elgtis kode:** įgyvendinta kaip sekų diagramoje (tipo pasirinkimas yra).
- **Būsena:** laukia komandos sprendimo.

### P24 🟠 „Registruotis“: duomenys išsaugomi prieš patikrą
- **Kas negerai:** žinutė *„Išsaugoti duomenis“* yra **prieš** `alt` fragmentą, tad pagal diagramą duomenys išsaugomi
  net jei jie neteisingi ar paskyra jau egzistuoja.
- **Kur:** sekų diagrama „Registruotis“.
- **Kaip pataisyti diagramą:** perkelti „Išsaugoti duomenis“ į `alt` šaką *[duomenys teisingi ir el. paštas neužimtas]*,
  prieš pranešimą apie sėkmę.
- **Kaip elgtis kode:** išsaugoti tik po sėkmingos patikros. **Būsena:** įgyvendinta kode.

### P46 🟡 Po registracijos – kuris langas?
- **Kas negerai:** sekų diagramoje po sėkmės rodomas tik pranešimas; analizės klasių diagramoje
  *Registracijos valdiklis → Pagrindinis langas*; navigavimo plane Registracijos langas sujungtas tik su Prisijungimo langu.
- **Sprendimas (2026-12-13, komanda):** po registracijos grįžtama į **Prisijungimo langą** (kaip navigavimo plane:
  Prisijungimo langas — Registracijos langas), prisijungus – Pagrindinis langas. Navigavimo plano ir sekų diagramos
  keisti nereikia. Griežtai žiūrint, analizės diagramoje „Registruotis“ ryšį *Registracijos valdiklis → Pagrindinis
  langas* derėtų pakeisti į *→ Prisijungimo langas* (neprivaloma).
- **Kaip elgtis kode:** po sėkmingos registracijos naudotojas **neprijungiamas**: rodomas pranešimas ir Prisijungimo
  langas. **Būsena:** įgyvendinta kode.

### P2 🟠 „Peržiūrėti sąskaitą“: sekų diagramoje tik Vadybininkas
- **Kas negerai:** PA diagramoje ir analizės klasių diagramoje aktorius – *Vizitų naudotojas* (Klientas + Vadybininkas),
  o sekų diagramos gyvavimo linija – *Vadybininkas*. Klientas turi matyti sąskaitą, kad galėtų ją apmokėti.
- **Kaip pataisyti diagramą:** sekų diagramoje gyvavimo liniją pakeisti į „Vizitų naudotojas“.
- **Kaip elgtis kode:** leidžiama abiem; klientas mato tik savo sąskaitas. **Būsena:** įgyvendinta kode.

### P47 🔴 „Sukurti sąskaitą“: sugadintas `alt` fragmentas
- **Kas negerai:** modelyje šaka *[Duomenys neteisingi]* yra **tuščia**, o žinutės *„Sukurti sąskaitą“* ir
  *„Pateikti klaidos pranešimą“* yra **už** `alt` ribų, po jo. Pagal diagramą sąskaita sukuriama ir klaidos
  pranešimas rodomas visada. Taip pat nėra žingsnio „Patikrinti sąskaitos duomenis“.
- **Kur:** sekų diagrama „Sukurti sąskaitą“.
- **Kaip pataisyti diagramą:** po „Patvirtinti sąskaitos duomenis“ pridėti „Patikrinti sąskaitos duomenis“;
  į *[Duomenys teisingi]* perkelti „Sukurti sąskaitą“ ir „Pateikti pranešimą apie sėkmingai sukurtą sąskaitą“;
  į *[Duomenys neteisingi]* – „Pateikti klaidos pranešimą“. (Paveikslėlyje atrodo gerai, bet modelyje žinutės
  nepriklauso fragmentui – reikia jas „įmesti“ į operandus.)
- **Kaip elgtis kode:** sukurti tik po sėkmingos patikros. **Būsena:** įgyvendinta kode.

### P48 🟡 Tuščia diagrama „Sukurti sąskaitą1“
- **Kas negerai:** paketo „Vadybininko posistemė“ viduje yra tuščia sekų diagrama „Sukurti sąskaitą1“ (be gyvavimo linijų).
- **Kaip pataisyti diagramą:** ištrinti.

### P32 🟠 „Sukurti sąskaitą“: analizės ir DSD diagramose nėra Užsakymo
- **Kas negerai:** sekų diagramoje sistema pateikia **užsakymų sąrašą** ir **formą su užsakymo duomenimis**, bet
  analizės klasių diagramoje Sąskaitos valdiklis jungiasi tik su Sąskaita, o DSD procesas „Sąskaitos sukūrimas“
  (Martyno ir Vadybininko posistemės) neskaito saugyklos Užsakymas. Navigavimo plane taip pat nėra kaip pasirinkti
  užsakymą (žr. P45).
- **Kaip pataisyti diagramą:** analizės diagramoje pridėti esybę Užsakymas prie Sąskaitos valdiklio; DSD pridėti
  srautą *Užsakymas → Sąskaitos sukūrimas: „Užsakymo duomenys“*.
- **Kaip elgtis kode:** valdiklis skaito užsakymus be sąskaitos; sumos imamos iš užsakymo. **Būsena:** įgyvendinta kode.

### P3 🔴 „Redaguoti sąskaitą“: sukeisti sargai
- **Kas negerai:** šaka *[Sąskaita apmokėta]* rodo redagavimo formą, o *[Sąskaita neapmokėta]* – pranešimą
  „apmokėtos sąskaitos redaguoti negalima“. Turi būti atvirkščiai.
- **Kaip pataisyti diagramą:** sukeisti sargų tekstus.
- **Kaip elgtis kode:** redaguoti galima tik neapmokėtą sąskaitą. **Būsena:** įgyvendinta kode.

### P49 🔴 „Redaguoti sąskaitą“: žinučių tvarka modelyje sugadinta
- **Kas negerai:** modelyje *„Išsaugoti pakeitimus“* yra **po** vidinio `alt` (t.y. išsaugoma ir kai duomenys neteisingi,
  ir po pranešimo apie sėkmę), o *„Pateikti pakeistus duomenis“* – pačiame diagramos gale, už išorinio `alt`.
  Nėra žingsnio „Patikrinti duomenis“.
- **Kaip pataisyti diagramą:** tvarka turi būti: Pasirinkti sąskaitą → `alt` [neapmokėta]: Pateikti redagavimo formą →
  Pateikti pakeistus duomenis → Patikrinti duomenis → `alt` [teisingi]: Išsaugoti pakeitimus → (Stripe, žr. P23) →
  Pranešimas apie sėkmę / [neteisingi]: Klaidos pranešimas; [apmokėta]: pranešimas, kad redaguoti negalima.
- **Kaip elgtis kode:** kaip aprašyta aukščiau. **Būsena:** įgyvendinta kode.

### P23 🟠 „Redaguoti sąskaitą“: sekų diagramoje nėra Stripe
- **Kas negerai:** PA diagramoje Stripe prijungtas prie „Redaguoti sąskaitą“, analizės diagramoje yra *Stripe sąsaja*,
  DSD siunčia *„Sąskaitos duomenys“* į Stripe, o sekų diagramoje Stripe gyvavimo linijos nėra.
- **Kaip pataisyti diagramą:** pridėti gyvavimo liniją „Stripe“ ir žinutę „Atnaujinti mokėjimo duomenis“ po išsaugojimo.
- **Kaip elgtis kode:** Stripe atnaujinamas, jei sąskaitai jau sukurtas Stripe mokėjimas (`stripe_mokejimo_id`);
  Stripe klaida atšaukia pakeitimus. **Būsena:** įgyvendinta kode.

### P6 🔴 „Prognozuoti dalies poreikį“: fragmentai sudėti ne ten
- **Kas negerai:** modelyje:
  - `opt` *[likutis mažesnis už prognozuojamą poreikį]* apgaubia žinutę *„Surinkti dalies sunaudojimo istoriją“*
    (o turėtų – „Sukurti pranešimą vadybininkui“);
  - *„Sukurti pranešimą vadybininkui“* ir *„Pažymėti, kad prognozei trūksta duomenų“* abi yra šakoje
    *[pakanka istorinių duomenų]*;
  - šaka *[nepakanka istorinių duomenų]* tuščia.
- **Kaip pataisyti diagramą:** `loop` [kiekvienai daliai] → `alt`:
  [pakanka]: Surinkti istoriją → Apskaičiuoti prognozę → Išsaugoti prognozę → `opt` [likutis < poreikis]: Sukurti pranešimą vadybininkui;
  [nepakanka]: Pažymėti, kad prognozei trūksta duomenų.
- **Kaip elgtis kode:** kaip aprašyta. **Būsena:** įgyvendinta (`apps/inventory/prognozavimas.py`).

### P19 🟠 „Prognozuoti dalies poreikį“: ką daro Vadybininkas?
- **Kas negerai:** PA diagramoje „Prognozuoti dalies poreikį“ susietas **ir su Laikmačiu, ir su Vadybininku**;
  analizės diagramoje *Vadybininkas → Dalių sąrašo langas → Prognozavimo valdiklis*. Tačiau sekų diagramoje
  yra tik Laikmatis, o DSD nėra jokio srauto su Vadybininku. Neaišku, ar vadybininkas pats paleidžia prognozavimą,
  ar tik mato rezultatus.
- **Kaip pataisyti diagramą:** pasirinkti vieną:
  (a) vadybininkas tik mato rezultatus – DSD pridėti srautą *Dalies prognozė → Vadybininkas: „Prognozės ir pranešimai“*;
  (b) vadybininkas gali paleisti rankiniu būdu – sekų diagramoje pridėti alternatyvų inicijavimą iš Vadybininko.
- **Kaip elgtis kode:** šiuo metu (a): prognozuoja tik Laikmatis, vadybininkas Dalių sąrašo lange mato prognozes ir
  pranešimus. Pasirinkus (b) – grąžinti mygtuką „Prognozuoti poreikį“.
- **Būsena:** įgyvendintas (a), laukia patvirtinimo.

### P35 🟠 Prognozė rašoma į skirtingas saugyklas
- **Kas negerai:** „Martyno duomenų srautų diagramoje“ prognozė rašoma tik į **Dalis**; „Automatinių funkcijų ir kliento
  posistemės“ DSD – į **Dalis** („Prognozuojamas kiekis“) **ir** į **Dalies prognozė** („Dalies poreikio prognozė“).
- **Kaip pataisyti diagramą:** asmeninėje DSD pridėti saugyklą „Dalies prognozė“ ir srautą į ją (kaip posistemėje).
- **Kaip elgtis kode:** rašoma į abi. **Būsena:** įgyvendinta kode.

### P18 🟡 Kur pažymėti „prognozei trūksta duomenų“?
- **Kas negerai:** sekų diagrama reikalauja pažymėti, kad prognozei trūksta duomenų, bet nei Dalis, nei Dalies prognozė
  tam neturi atributo.
- **Kaip pataisyti diagramą:** pvz. Dalies prognozė: `pakankaDuomenu : boolean` (arba aprašyti, kad `patikimumas = 0` reiškia tai).
- **Kaip elgtis kode:** `DaliesPrognoze(kiekis=0, patikimumas=0)` = trūksta duomenų. **Būsena:** įgyvendinta kode.

### P50 🟡 Klientas turi atributą `vardas`, kuris jau yra Naudotojas
- **Kas negerai:** Klientas paveldi Naudotoją (kuriame yra `vardas`), bet Klientas dar turi savo `vardas : String`.
- **Kaip pataisyti diagramą:** iš Kliento pašalinti `vardas`.
- **Kaip elgtis kode:** naudojamas tik `User.first_name`. **Būsena:** kode problemos nėra.

---

## Kristupas Paulauskas

Atsakomybė: PA „Prisijungti“, „Sukurti užsakymą“, „Priskirti meistrą užsakymui“, „Sukurti / Redaguoti / Peržiūrėti
darbuotoją“; esybės Naudotojas, Meistras; „Kristupo duomenų srautų diagrama“.

### P4 🔴 Užsakymas kuriamas iš automobilio ar iš vizito?
- **Kas negerai:** sekų diagramoje „Sukurti užsakymą“ vadybininkas **renkasi automobilį**; DSD „Užsakymo sukūrimas“
  skaito Automobilis; analizės diagramoje Užsakymų valdiklis jungiasi su Automobilis. Bet esybių modelyje Užsakymas
  **neturi ryšio su Automobiliu** – jis privalomai ir unikaliai susietas su **Vizitu** (`susietas su`: Vizitas 1 — 0..1 Užsakymas).
- **Kaip pataisyti diagramą (rekomenduojama):** sekų diagramoje „3: Pasirinkti automobilį“ → „3: Pasirinkti vizitą“;
  DSD ir analizės diagramoje Automobilis pakeisti į Vizitas (automobilis žinomas per vizitą).
  Alternatyva: esybių modelyje pridėti Užsakymas → Automobilis ir padaryti vizitą neprivalomu.
- **Kaip elgtis kode:** užsakymas kuriamas iš vizito; `uzsakymas.automobilis` = `uzsakymas.vizitas.automobilis`.
- **Būsena:** modelis kode atitinka rekomendaciją; laukia patvirtinimo.

### P33 🟠 „Sukurti užsakymą“ analizės diagramoje nėra Dalis ir Vizitas
- **Kas negerai:** sekų diagramoje renkamos dalys, bet Užsakymų valdiklis nesusietas su Dalis; nėra ir Vizito (žr. P4).
- **Kaip pataisyti diagramą:** pridėti esybes Dalis ir Vizitas prie Užsakymų valdiklio.

### P34 🟠 Darbuotojo kūrimas / redagavimas: vadybininko sukurti negalima
- **Kas negerai:** sekų diagramose yra pareigų pasirinkimas („Kuriamas darbuotojas yra meistras“, „Pasirinkti naujas
  darbuotojo pareigas“), bet: analizės diagramoje „Sukurti darbuotoją“ yra tik esybė Meistras; „Redaguoti darbuotoją“
  analizės diagramoje **nėra nė vienos esybės**; DSD rašo tik į Naudotojas ir Meistras (nėra Vadybininkas).
- **Kaip pataisyti diagramą:** prie Darbuotojų valdiklio pridėti Naudotojas, Meistras, Vadybininkas abiejose analizės
  diagramose; DSD pridėti saugyklą Vadybininkas.
- **Kaip elgtis kode:** ~~kuriant/redaguojant leisti pasirinkti pareigas~~ – **komandos sprendimas (2026-12-13):
  vadybininkas negali sukurti kito vadybininko.** Kuriami ir redaguojami tik meistrai, pareigų keisti negalima;
  sąraše ir peržiūroje rodomi visi darbuotojai. Diagramose pašalinti pareigų pasirinkimą (`opt` „Kuriamas darbuotojas yra
  meistras“, „Pasirinkti naujas darbuotojo pareigas“).
- **Būsena:** išspręsta kode; laukia diagramų pataisymo.

### P28 🟡 „Peržiūrėti darbuotoją“: neteisingi žinučių pavadinimai
- **Kas negerai:** `opt` [nori ieškoti] viduje žinutė „Pasirinkti darbuotoją“ (turi būti „Įvesti paieškos kriterijus“);
  šakoje [rasti] grįžtamoji žinutė „Patikrinti darbuotojo duomenis“ (turi būti „Pateikti darbuotojo duomenis“).
- **Kaip pataisyti diagramą:** pervadinti žinutes.

### P53 🟡 Dvi skirtingos „Priskirti meistrą užsakymui“ versijos
- **Kas negerai:** pakete „3 Panaudojimo atvejai“ – detali versija (Atverti laisvų meistrų sąrašą → Pateikti sąrašą →
  Pasirinkti laisvą meistrą), pakete „5 Analizės klasių diagramos“ – senesnė („Pasirinkti kitą meistrą“).
- **Kaip pataisyti diagramą:** palikti vieną (detalią) – žr. P61.

### P15 🟡 `Meistras.idarbinimoData` be NOT NULL apribojimo
- **Kas negerai:** kitiems meistro atributams DDL turi CHECK, o `idarbinimoData` – ne.
- **Kaip elgtis kode:** laikoma privaloma.

### P14 🟡 Naudotojas turi ir `role`, ir `typeSelector`
- **Kas negerai:** ta pati informacija (rolė) saugoma du kartus.
- **Kaip elgtis kode:** rolė nustatoma pagal profilį (Klientas / Vadybininkas / Meistras).

---

## Lukas Dargevičius

Atsakomybė: PA „Redaguoti paskyrą“, „Šalinti paskyrą“, „Sukurti / Peržiūrėti / Redaguoti vizitą“, „Apmokėti sąskaitą“;
esybės Vadybininkas, Vizitas, Mokėjimas; „Luko duomenų srautų diagrama“.

### P54 🟠 `Vizitas.laikas` tipas `date`
- **Kas negerai:** `date` saugo tik datą – vizito laikas (pvz. 9:30) būtų prarastas.
- **Kaip pataisyti diagramą:** `laikas : time` (arba sujungti `data` + `laikas` į vieną `timestamp`).
- **Kaip elgtis kode:** `TimeField`. **Būsena:** įgyvendinta kode.

### P10 🟠 Vizitas turi ir Klientą, ir Automobilį
- **Kas negerai:** Vizitas susietas su Klientu („valdo“) ir su Automobiliu („turi“), nors automobilis jau priklauso klientui –
  galima nesutaptis (vizito klientas ≠ automobilio savininkas). Klientą galima gauti per automobilį.
- **Kaip pataisyti diagramą (rekomenduojama):** pašalinti ryšį Klientas — Vizitas.
- **Kaip elgtis kode:** abu FK palikti, bet klientas visada = `automobilis.savininkas` (klientas renkasi tik savo automobilius).

### P55 🟠 „Sukurti vizitą“: nėra Automobilio
- **Kas negerai:** vizitas privalomai susietas su automobiliu, bet analizės diagramoje Vizitų valdiklis nesusietas su
  Automobilis, o DSD „Vizito sukūrimas“ neskaito Automobilis.
- **Kaip pataisyti diagramą:** pridėti esybę Automobilis (analizės) ir srautą *Automobilis → Vizito sukūrimas* (DSD).

### P26 🟠 „Apmokėti sąskaitą“: nesukuriamas Mokėjimas
- **Kas negerai:** sekų diagramoje po sėkmingo mokėjimo tik keičiama sąskaitos būsena; Mokėjimo įrašas nesukuriamas,
  nors posistemės DSD rašo į Mokėjimas, o analizės diagramoje yra esybė Mokėjimas. Taip pat nenustatoma `apmokejimoData`.
- **Kaip pataisyti diagramą:** šakoje [sėkmingas] pridėti „Sukurti mokėjimo įrašą“.
- **Kaip elgtis kode:** po sėkmingo Stripe mokėjimo kurti `Mokejimas`, nustatyti `busena=apmoketa`, `apmokejimo_data`.

### P31 🟠 „Apmokėti sąskaitą“ analizės diagramoje nėra Stripe
- **Kas negerai:** PA ir sekų diagramose Stripe yra, analizės diagramoje – nėra nei aktoriaus Stripe, nei Stripe sąsajos
  (pas „Redaguoti sąskaitą“ yra).
- **Kaip pataisyti diagramą:** pridėti *Stripe sąsaja* (boundary) ↔ Sąskaitos valdiklis ir aktorių Stripe.
- **Kaip elgtis kode:** Stripe kvietimai per `apps/billing/stripe_client.py`.

### P37 🟠 Asmeninėje DSD nėra Mokėjimo
- **Kas negerai:** „Luko duomenų srautų diagramoje“ „Sąskaitos apmokėjimas“ rašo tik į Sąskaita; posistemės DSD – ir į Mokėjimas.
- **Kaip pataisyti diagramą:** pridėti saugyklą Mokėjimas ir srautą „Apmokėjimo duomenys“.

### P27 🟡 „Sukurti / Redaguoti vizitą“: nėra šakos neteisingiems duomenims
- **Kas negerai:** `alt` turi tik [Laikas laisvas] / [Laikas užimtas]; nėra šakos, kai duomenys neteisingi. Patikra pavadinta
  „Peržiūrėti įvestus duomenis“.
- **Kaip pataisyti diagramą:** pridėti šaką [Duomenys neteisingi]; žinutę pervadinti „Patikrinti įvestus duomenis“.

### P56 🟡 Naudotojo veiksmai pažymėti kaip asinchroniniai signalai
- **Kas negerai:** „Redaguoti paskyrą“, „Šalinti paskyrą“, „Sukurti / Peržiūrėti / Redaguoti vizitą“, „Apmokėti sąskaitą“
  naudotojo žinutės (pvz. „Atidaryti …“) yra `asynchSignal`, kitų narių – `synchCall`.
- **Kaip pataisyti diagramą:** suvienodinti (naudotojo užklausos – `synchCall`).

---

## Viltė Gluoksnytė

Atsakomybė: PA „Peržiūrėti automobilį“, „Sukurti automobilį“, „Įvesti dalį“, „Redaguoti dalies likutį“;
funkcija „El. laiškų siuntimas kliento informavimui“; esybės Automobilis, Dalis; „Viltės duomenų srautų diagrama“.

### P7 🟠 „Sukurti automobilį“: ką įveda naudotojas?
- **Kas negerai:** sekų diagramoje naudotojas įveda **tik VIN**, o duomenis grąžina VIN išorinė sistema; DSD – naudotojas
  pateikia ir „Automobilio duomenys“, ir „VIN“.
- **Kaip pataisyti diagramą:** suvienodinti (rekomenduojama: naudotojas įveda VIN + valstybinį Nr., kitus duomenis grąžina VIN sistema).
- **Kaip elgtis kode:** VIN privalomas; kiti laukai pildomi iš VIN sistemos arba įvedami.

### P38 🟠 Asmeninėje DSD nėra VIN išorinės sistemos
- **Kas negerai:** „Viltės DSD“ procesas „Automobilio sukūrimas“ nesikreipia į VIN išorinę sistemą; posistemės DSD – kreipiasi.
- **Kaip pataisyti diagramą:** pridėti išorinį subjektą „VIN išorinė sistema“ ir srautus *VIN* / *Automobilio duomenys*.

### P20 🟠 Kuriam klientui priskiriamas vadybininko sukurtas automobilis?
- **Kas negerai:** „Sukurti automobilį“ gali ir Vadybininkas (Vizitų naudotojas), bet automobilis privalo turėti klientą
  (Klientas valdo Automobilis), o sekų diagramoje kliento pasirinkimo nėra.
- **Kaip pataisyti diagramą:** pridėti `opt` [kuria vadybininkas]: „Pasirinkti klientą“.
- **Kaip elgtis kode:** vadybininkui rodyti kliento pasirinkimą.

### P58 🟡 Netinkami tipai: `Automobilis.pagaminimoMetai : date`, `Dalis.katalogoNr : int`
- **Kas negerai:** metai – ne data; katalogo numeriai turi raidžių (pvz. „W712/95“).
- **Kaip pataisyti diagramą:** `pagaminimoMetai : int`, `katalogoNr : String`.
- **Kaip elgtis kode:** `pagaminimo_metai` – sveikas skaičius, neprivalomas; `katalogo_nr` – tekstas. **Būsena:** įgyvendinta kode.

---

## Gustas Šadbaras

Atsakomybė: PA „Sukurti / Redaguoti / Peržiūrėti paslaugą“, „Peržiūrėti užsakymą“, „Redaguoti užsakymą“;
funkcija „Automobilio VIN patikrinimas išorinėje sistemoje“; esybės Paslauga, Užsakymas; „Gusto duomenų srautų diagrama“.

### P25 🟠 „Redaguoti užsakymą“: laiškas siunčiamas prieš išsaugojimą
- **Kas negerai:** šakoje [Įvesti teisingi duomenys] pirma „Išsiųsti el. laišką klientui“, tik po to „išsaugoti naujus
  užsakymo duomenis“. Jei išsaugoti nepavyks, klientas jau gavo laišką apie pakeitimą, kurio nėra.
- **Kaip pataisyti diagramą:** sukeisti žinučių tvarką.
- **Kaip elgtis kode:** laišką siųsti po sėkmingo išsaugojimo.

### P29 🟡 „Sukurti paslaugą“: patikra pavadinta „Peržiūrėti įvestus duomenis“
- **Kaip pataisyti diagramą:** pervadinti į „Patikrinti įvestus duomenis“ (kaip kitose diagramose).

### P16 🟡 Paslaugos atributai DDL neprivalomi
- **Kas negerai:** DDL leidžia NULL net `pavadinimas`, `kaina`, `trukmeValandomis`.
- **Kaip elgtis kode:** pavadinimas, kaina, trukmė – privalomi.

### P60 🟡 Langų pavadinimai
- **Kas negerai:** „Paslagų kūrimo langas“ (rašybos klaida); „Paslaugų redagavimo langas“ (dgs.) vs „Paslaugos peržiūros langas“ (vns.);
  „Užsakymų redagavimo langas“ (dgs.) vs „Užsakymo peržiūros langas“.
- **Kaip pataisyti diagramą:** „Paslaugos kūrimo langas“, „Paslaugos redagavimo langas“, „Užsakymo redagavimo langas“.

---

## Bendri (visi arba keli nariai)

### P5 🔴 Nėra ryšio Užsakymas ↔ Dalis (Kristupas, Martynas, esybių diagrama)
- **Kas negerai:** „Sukurti užsakymą“ renka dalis, DSD „Užsakymo sukūrimas“ skaito Dalis, analizės diagramos
  „Peržiūrėti / Redaguoti užsakymą“ jungiasi su Dalis, prognozavimas skaito „Užsakymų istoriją“ – bet esybių
  diagramoje ir DB schemoje Užsakymas su Dalimi **nesusietas**. Nėra kur įrašyti, kokios dalys ir kiek panaudota.
- **Kaip pataisyti diagramą:** asociacija Užsakymas `0..*` — naudoja — `0..*` Dalis su asociacijos klase
  **UžsakymoDalis** (`kiekis : int`, `{kiekis >= 1}`); DDL lentelė `UzsakymoDalis(fk_Uzsakymas, fk_Dalis, kiekis)`.
- **Kaip elgtis kode:** įgyvendinta `orders.UzsakymoDalis`. **Būsena:** laukia diagramos pataisymo.

### P12 🟠 „valdo“ ryšių prasmė neaprašyta
- **Kas negerai:** Vadybininkas „valdo“ Automobilis, Vizitas, Paslauga, Dalis, Užsakymas, Sąskaita, Meistras;
  Meistras „valdo“ Dalis ir Užsakymas. Neaišku, ką tai reiškia (sukūrė? atsakingas?). `Automobilis.fk_Vadybininkas` ir
  `Dalis.fk_Meistras` – NOT NULL, nors automobilį kuria ir klientas, o dalis su meistru nesusiejama jokiame PA.
- **Kaip pataisyti diagramą:** pervadinti ryšius pagal prasmę („sukūrė“, „atsakingas už“) ir padaryti `0..1`, kur įrašą gali sukurti ne vadybininkas.
- **Kaip elgtis kode:** FK neprivalomi, `editable=False`, nustatomi iš prisijungusio naudotojo; `Uzsakymas.vadybininkas`,
  `Saskaita.vadybininkas`, `Uzsakymas.meistras` (kai priskirtas) – naudojami.

### P11 🟠 Būsenų sąrašai neapibrėžti
- **Kas negerai:** yra tik numatytosios reikšmės: Vizitas „Suplanuotas“, Užsakymas „Naujas“, Sąskaita „Neapmoketa“
  (+ „Apmokėta“ sekų diagramoje). Kitos būsenos niekur neapibrėžtos.
- **Kaip pataisyti diagramą:** sukurti enumeracijas (pvz. `VizitoBusena`, `UzsakymoBusena`, `SaskaitosBusena`) ir naudoti jas kaip tipus.
- **Kaip elgtis kode:** Sąskaita – tik Neapmokėta/Apmokėta; kitos būsenos – suderinti.

### P8 🟠 Netinkami tipai (bendras)
- **Kas negerai:** pinigai – `float` (apvalinimo klaidos); `stripeMokejimoId : Integer`, `stripeId : int` (Stripe ID – tekstas `pi_…`).
  Žr. ir P54 (Lukas), P58 (Viltė).
- **Kaip pataisyti diagramą:** pinigams `decimal(10,2)`, Stripe ID – `String`.
- **Kaip elgtis kode:** `DecimalField`, `CharField`. **Būsena:** įgyvendinta kode.

### P17 🟡 Stripe ID saugomas dviejose vietose (Martynas, Lukas)
- **Kas negerai:** `Sąskaita.stripeMokejimoId` ir `Mokėjimas.stripeId`.
- **Kaip pataisyti diagramą:** palikti tik Mokėjime arba aprašyti skirtumą (pvz. sąskaitoje – PaymentIntent ID, mokėjime – Charge ID).

### P13 🟠 DDL nevalidus SQL
- **Kas negerai:** lentelių vardai „2 Esybių klasės.X“, FK stulpeliai be tipų, `typeSelector` be tipo, dalis FK be `CONSTRAINT`
  (`Vizitas.fk_Klientas`, `Dalis.fk_Meistras`, `Automobilis.fk_Vadybininkas`, `UzsakymoPaslauga.fk_Uzsakymas`).
- **Kaip pataisyti diagramą:** SQL diagramoje nustatyti schemą ir tipus FK stulpeliams, pergeneruoti DDL.
- **Kaip elgtis kode:** DB kuria Django migracijos; DDL – tik nuoroda.

### P39 🟠 Laiškas klientui nubrėžtas dukart (Viltė, Gustas)
- **Kas negerai:** „Viltės DSD“ – atskiras procesas „El. laiškų siuntimas kliento informavimui“ (be srauto iš Užsakymo – tik
  asociacija); „Darbuotojo posistemės“ DSD – laišką siunčia „Užsakymo redagavimas“ (Gusto); „Gusto DSD“ laiško nėra.
  Funkcijų hierarchijoje tai atskira Viltės funkcija, PA diagramoje – „Redaguoti užsakymą“ dalis.
- **Kaip pataisyti diagramą:** susitarti: laišką siunčia „Užsakymo redagavimas“ (Gustas), o Viltės funkcija – jo
  pagalbinis procesas; DSD pridėti srautą *Užsakymas → El. laiškų siuntimas: „Užsakymo duomenys“*.
- **Kaip elgtis kode:** laiškas siunčiamas kaip „Redaguoti užsakymą“ dalis (siūloma vieta: `apps/orders/notifications.py`).

### P21 🟡 Funkcijos be atskiro PA (Viltė, Gustas)
- **Kas negerai:** „Automobilio VIN patikrinimas išorinėje sistemoje“ (Gustas) – tai PA „Sukurti automobilį“ (Viltė) dalis;
  „El. laiškų siuntimas kliento informavimui“ (Viltė) – PA „Redaguoti užsakymą“ (Gustas) dalis.
- **Kaip elgtis kode:** VIN tikrinimo klientas (siūloma vieta: `apps/vehicles/vin_client.py`, Gustas) kviečiamas iš Viltės „Sukurti automobilį“.

### P22 🟡 Funkcijų ir PA pavadinimai nesutampa
- „Automatinis mechaniko priskyrimas užsakymui“ ↔ „Priskirti meistrą užsakymui“; „Dalies įvedimas į dalių likučių sąrašą“ ↔
  „Įvesti dalį“; „Dalies likučių peržiūra“ ↔ „Peržiūrėti dalies likutį“; „Registracija“ ↔ „Registruotis“. Laikoma tuo pačiu.

### P9 🟠 Likę šabloniniai elementai (kurso pavyzdys „Informacinė sistema A“)
- **Kas negerai:** modelyje liko kurso šablono elementai:
  - analizės diagrama **„PA Prisijungti“** (paketas „Informacinė sistema "A"/Posistemė A“) su esybe Klientas ir
    „Darbuotojų sąrašo langu“ – tai **ne** projekto diagrama (tikroji „Prisijungti“ analizės diagrama teisinga);
  - **„Sistemos architektūra“** – paketai „Posistemė A/B/C“, „Posistemės A langai“, „vaizdai“, klasės
    „Administravimo langas“, „Valdiklis“, „Prisijungimo langas“, „Darbuotojų sąrašo langas“ – architektūra
    nepritaikyta projektui (tik nukopijuotos esybės).
- **Kaip pataisyti diagramą:** ištrinti „PA Prisijungti“ ir paketą „Informacinė sistema "A"“; „Sistemos architektūrą“
  perdaryti: 4 posistemės (Vizitų ir IS naudotojo, Vadybininko, Darbuotojo, Automatinių funkcijų ir kliento), jų langai
  ir valdikliai iš analizės diagramų, esybių paketas, išorinės sistemos (VIN, Stripe, El. paštas, Laikmatis).
- **Kaip elgtis kode:** architektūra kode – Django programėlės `accounts`, `vehicles`, `services`, `orders`, `inventory`, `billing`, `main`.

### P61 🟡 Sekų diagramos nukopijuotos du kartus
- **Kas negerai:** visos 27 sekų diagramos yra ir pakete „3 Panaudojimo atvejai“, ir pakete „5 Analizės klasių diagramos“.
  Kopijos identiškos, išskyrus „Priskirti meistrą užsakymui“ (P53). Taisant vieną kopiją, kita lieka sena.
- **Kaip pataisyti diagramą:** ištrinti kopijas iš „5 Analizės klasių diagramos“ (palikti tik analizės klasių diagramas).

### P40 🟡 DSD saugyklos – tik Naudotojas ir Meistras
- **Kas negerai:** Registracija rašo tik į Naudotojas (nors klientui privalomas adresas – Klientas), Darbuotojo sukūrimas –
  į Naudotojas ir Meistras (nėra Vadybininkas).
- **Kaip pataisyti diagramą:** pridėti saugyklas Klientas ir Vadybininkas, kur jos rašomos.

### P44 🟡 Rašybos klaidos langų pavadinimuose
- „Nadotojo peržiūros langas“ (navigavimo plane ir analizės diagramose „Redaguoti / Šalinti paskyrą“), „Automobilų sąrašo
  langas“ (navigavimo plane, „Sukurti / Peržiūrėti automobilį“), „Paslagų kūrimo langas“ (P60), sekų diagramose
  „prisijungimmo“, „Pasirinti sąskaitą“, „pranęšimą“, „naudotoja“, „pranešima“.

### P45 🟡 Navigavimo plane trūksta perėjimų, kurių reikia PA eigai
- Sąskaitos kūrimo langas → užsakymų pasirinkimas (P32); Vizito peržiūros langas → Užsakymo kūrimo langas (P4);
  Automobilio peržiūros langas → Vizito sukūrimo langas.
- **Kaip elgtis kode:** tokie perėjimai leidžiami, jei atitinka PA eigą; pažymėti komentaru.

### P62 🟡 Funkcijų hierarchijoje maišoma notacija
- **Kas negerai:** dalis ryšių – kompozicija (◆, pvz. „Darbų dalies valdymas“ → „Vizito sukūrimas“), dalis – paprasta asociacija.
- **Kaip pataisyti diagramą:** visur naudoti tą patį ryšio tipą (kompoziciją).

### P63 🟡 PNG eksportai pasenę
- **Kas negerai:** `projektavimo_failai/*.png` ne visada atitinka modelį (pvz. `analizes_klasiu_diagramos/prisijungti.png` –
  šabloninė „PA Prisijungti“ diagrama; analizės diagramų PNG yra tik 18 iš 27).
- **Kaip pataisyti:** pergeneruoti visus PNG/SVG iš modelio. Programuojant remtis `.mdzip`.

---

## Atšaukti punktai

Ankstesnėje (PNG pagrindu sudarytoje) versijoje buvę, bet modelyje nepasitvirtinę:

| # | Buvo teigta | Iš tikrųjų |
|---|---|---|
| ❎ P30 | Trūksta 9 analizės klasių diagramų | Modelyje analizės diagramos yra **visiems 27 PA**; jos tiesiog nebuvo eksportuotos į PNG (P63). |
| ❎ P36 | „Prognozuojamas kiekis“ rašomas į Užsakymą | Modelyje srautas eina **į Dalis**; iš Užsakymo tik skaitoma „Užsakymų istorija“. |
| ❎ P43 | Vizito redagavimo langas gali būti nepasiekiamas | Navigavimo plane Vizito peržiūros ir Vizito redagavimo langai sujungti. |
| ❎ P9 (sena) | „Prisijungti“ analizės diagramoje neteisingos esybės | Tai buvo šabloninė „PA Prisijungti“ diagrama; tikroji „Prisijungti“ teisinga (P9 dabar – apie šablono likučius). |
| ❎ P41 | Vizito sukūrimas neskaito Automobilio | Sujungta su P55. |
| ❎ P42 | Sąskaitos kūrimas – nėra užsakymų pasirinkimo navigacijoje | Sujungta su P32 ir P45. |
