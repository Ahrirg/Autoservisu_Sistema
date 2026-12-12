# 02. Panaudojimo atvejai (PA)

Šaltiniai: `panaudojimo_atvejai/*.png` (sekų diagramos), `analizes_klasiu_diagramos/*.png`,
`*_posisteme.png` ir asmeninės DSD.

Kiekvienam PA: **aktorius**, **pagrindinis srautas**, **alternatyvos**, **langai** (boundary),
**valdiklis**, **esybės**. Kodas turi įgyvendinti būtent šiuos žingsnius. Po sėkmingo
kūrimo/redagavimo rodomas tas langas, kuris nurodytas (dažniausiai *peržiūros langas*).

Bendra taisyklė visiems kūrimo/redagavimo PA: sistema **patikrina įvestus duomenis**;
jei neteisingi – rodomas **klaidos pranešimas** ir niekas neišsaugoma.

---

## A. Vizitų ir IS naudotojo posistemė

### PA1. Prisijungti — *IS naudotojas* (visos rolės)
1. Atidaro prisijungimo langą → sistema pateikia jį.
2. Įveda prisijungimo duomenis (prisijungimo vardas + slaptažodis).
3. Sistema tikrina duomenis.
- **Teisingi:** prijungia naudotoją, pateikia **pagrindinį langą**.
- **Neteisingi:** klaidos pranešimas.
- Langai: Prisijungimo langas → Pagrindinis langas. Valdiklis: Valdiklis. Esybė: Naudotojas.
- Iš prisijungimo lango galima pereiti į Registracijos langą (navigacijos planas).

### PA2. Peržiūrėti automobilį — *IS naudotojas* (Klientas, Vadybininkas, Meistras)
1. Atidaro automobilių sąrašo langą → sistema pateikia sąrašą.
2. Atidaro automobilio peržiūros langą → sistema pateikia automobilio duomenis.
- Tik peržiūra. **Automobilio redagavimo ir šalinimo PA nėra.**
- Klientas mato tik savo automobilius (Klientas *valdo* Automobilis).
- Esybė: Automobilis.

### PA3. Redaguoti paskyrą — *Vizitų naudotojas* (Klientas, Vadybininkas)
1. Atidaro paskyros redagavimo langą → pateikiamas.
2. Redaguoja paskyros duomenis → sistema tikrina.
- **Teisingi:** išsaugo, pateikia **redaguotos paskyros peržiūros langą**.
- **Neteisingi:** klaidos pranešimas.
- DSD: skaito „Pradiniai paskyros duomenys“, rašo „Nauji paskyros duomenys“ į Naudotojas.

### PA4. Šalinti paskyrą — *Vizitų naudotojas* (Klientas, Vadybininkas)
1. Atidaro paskyros šalinimo langą → pateikiamas.
2. **Įveda slaptažodį** → sistema tikrina slaptažodį.
- **Teisingas:** pašalina paskyrą, **atjungia naudotoją**, pateikia pranešimą apie sėkmingą pašalinimą.
- **Neteisingas:** klaidos pranešimas.
- Langas: Naudotojo šalinimo langas (pasiekiamas iš Naudotojo peržiūros lango).

### PA5. Registruotis — *Vizitų naudotojas* (sekų diag. – IS naudotojas)
1. Atidaro registracijos formą → pateikiama.
2. **Pasirenka paskyros tipą (vadybininkas / klientas).**
3. Pateikia registracijos duomenis → sistema patikrina → išsaugo.
- **Duomenys teisingi ir el. paštas neužimtas:** pranešimas apie sėkmingą registraciją.
- **Duomenys neteisingi:** klaidos pranešimas.
- **Paskyra jau egzistuoja:** pranešimas, kad paskyra jau egzistuoja.
- Rašo į Naudotojas (DSD: „Naudotojo duomenys“).
- ⚠ Paskyros tipo pasirinkimas – žr. `06_projekto_priestaravimai.md` P1.
- El. pašto patvirtinimo **nėra** projekte.

### PA6. Sukurti vizitą — *Vizitų naudotojas*
1. Atidaro vizito kūrimo langą → pateikiamas.
2. Įveda naujo vizito duomenis (automobilis, data, laikas, problemos aprašymas) → sistema peržiūri.
- **Laikas laisvas:** išsaugo, pateikia **naujo vizito peržiūros langą**.
- **Laikas užimtas:** klaidos pranešimas.
- Naujo vizito būsena = **„Suplanuotas“** (DDL default). Esybė: Vizitas.

### PA7. Peržiūrėti vizitą — *Vizitų naudotojas*
1. Vizitų sąrašo langas → 2. Vizito peržiūros langas. Klientas mato tik savo vizitus.

### PA8. Redaguoti vizitą — *Vizitų naudotojas*
1. Atidaro vizito redagavimo langą → 2. Redaguoja → sistema tikrina naujus duomenis.
- **Laikas laisvas:** išsaugo, pateikia **redaguoto vizito peržiūros langą**.
- **Laikas užimtas:** klaidos pranešimas.
- Atskiro „atšaukti vizitą“ PA **nėra**.

### PA9. Sukurti automobilį — *Vizitų naudotojas* + *VIN išorinė sistema*
1. Atidaro automobilio kūrimo langą → pateikiamas.
2. Įveda automobilio VIN (DSD: „Automobilio duomenys, VIN“).
3. Sistema siunčia VIN į **VIN išorinę sistemą** tikrinimui; ji patikrina VIN.
- **VIN teisingas:** išorinė sistema grąžina duomenis → sistema išsaugo automobilį
  (`vinPatikrintas = true`) → pateikia **automobilio peržiūros langą**.
- **VIN neteisingas:** išorinė sistema grąžina klaidą → sistema rodo klaidos pranešimą, **automobilis neišsaugomas**.
- VIN tikrinimas yra kūrimo dalis (vyksta pateikus formą), ne atskiras veiksmas peržiūros lange.
- Automobilis visada priskiriamas Klientui (savininkui).

### PA10. Peržiūrėti sąskaitą — *Vizitų naudotojas* (sekų diag. – Vadybininkas)
1. Atidaro sąskaitų sąrašą → sistema grąžina sąrašą.
2. *opt [nori filtruoti]:* įveda **paieškos kriterijus** → sistema pateikia atfiltruotą sąrašą.
3. Pasirenka sąskaitą → sistema pateikia sąskaitą.
- Klientas mato tik savo sąskaitas.

## B. Automatinių funkcijų ir kliento posistemė

### PA11. Apmokėti sąskaitą — *Klientas* + *Stripe*
1. Atidaro sąskaitos langą → pateikiamas.
2. Įveda mokėjimo duomenis.
3. Sistema siunčia **lėšų nurašymo užklausą** į Stripe.
- **Mokėjimas sėkmingas:** Stripe grąžina patvirtinimą → sistema keičia sąskaitos būseną į **„Apmokėta“**
  (ir `apmokejimoData`) → **sukuria Mokėjimas įrašą** (DSD rašo į Mokėjimas) → klientui pateikiamas patvirtinimas.
- **Mokėjimas atmestas:** Stripe klaida → klientui klaidos pranešimas, būsena nesikeičia.
- Langai: Sąskaitų sąrašo, Sąskaitos peržiūros, Sąskaitos apmokėjimo langas. Valdiklis: Sąskaitos valdiklis.
  Esybės: Sąskaita, Mokėjimas.
- Būseną „Apmokėta“ nustato **tik** sėkmingas mokėjimas (ne rankiniu būdu).

### PA12. Prognozuoti dalies poreikį — *Laikmatis* (kas savaitę)
1. Laikmatis inicijuoja dalių poreikio prognozavimą **kas savaitę**.
2. *loop* kiekvienai daliai:
   - **Pakanka istorinių duomenų:** surinkti dalies sunaudojimo istoriją (iš užsakymų) → apskaičiuoti
     poreikio prognozę → **išsaugoti prognozę** (DaliesPrognozė: data, kiekis, patikimumas; atnaujinti
     `Dalis.prognozuojamasPoreikis`).
     *opt [likutis mažesnis už prognozuojamą poreikį]:* **sukurti pranešimą vadybininkui**.
   - **Nepakanka duomenų:** pažymėti, kad prognozei trūksta duomenų.
- Analizės klasės: Laikmatis → Laikmačio sąsaja → Prognozavimo valdiklis; Vadybininkas → Dalių sąrašo langas →
  Prognozavimo valdiklis. Esybės: Dalis, Užsakymas, Dalies prognozė.
- **Prognozavimą inicijuoja tik Laikmatis** – rankinio „paleisti prognozavimą“ mygtuko UI nėra. Vadybininkas Dalių sąrašo
  lange mato rezultatus (prognozes, pranešimus apie mažą likutį).
- DSD: skaito „Dalies likučio duomenys“ (Dalis), „Užsakymų istorija“ (Užsakymas); rašo „Dalies poreikio prognozė“.

## C. Vadybininko posistemė

### PA13. Sukurti sąskaitą — *Vadybininkas*
1. Atidaro sąskaitos kūrimo langą → sistema pateikia **užsakymų sąrašą**.
2. Pasirenka užsakymą → sistema pateikia **sąskaitos formą su užsakymo duomenimis** (suma ir PVM iš užsakymo).
3. Patvirtina sąskaitos duomenis.
- **Teisingi:** sukuria sąskaitą (būsena „Neapmokėta“), pranešimas apie sėkmingai sukurtą sąskaitą.
- **Neteisingi:** klaidos pranešimas.
- Vienam užsakymui – daugiausia viena sąskaita.

### PA14. Redaguoti sąskaitą — *Vadybininkas* (+ Stripe)
1. Atidaro sąskaitų sąrašą → 2. Pasirenka sąskaitą.
- **Sąskaita neapmokėta:** pateikiama redagavimo forma → pateikia pakeistus duomenis →
  teisingi: išsaugo + pranešimas apie sėkmę (DSD: nauji duomenys siunčiami ir į **Stripe**);
  neteisingi: klaidos pranešimas.
- **Sąskaita apmokėta:** pranešimas „apmokėtos sąskaitos redaguoti negalima“.
- ⚠ Diagramoje sargai sukeisti – žr. `06_...` P3. Įgyvendinti: **redaguoti galima tik neapmokėtą**.
- Langai: Pagrindinis, Sąskaitų sąrašo, Sąskaitos peržiūros, Sąskaitos redagavimo langas, Stripe sąsaja.

### PA15. Priskirti meistrą užsakymui (Automatinis mechaniko priskyrimas) — *Vadybininkas*
1. Atidaro užsakymų sąrašą → 2. Pasirenka užsakymą → užsakymo peržiūros langas.
3. Paspaudžia „Priskirti meistrą“ → sistema **ieško laisvų meistrų**.
- **Laisvas meistras rastas:** sistema **automatiškai parenka mažiausiai užimtą meistrą** ir pateikia
  **siūlomą meistrą**.
  - *opt [nori pasirinkti kitą]:* atveria laisvų meistrų sąrašą → pasirenka laisvą meistrą.
  - Patvirtina priskyrimą → sistema išsaugo priskyrimą užsakymui → **užsakymo peržiūros langas**.
- **Laisvų meistrų nėra:** pranešimas apie laisvų meistrų nebuvimą.
- DSD: skaito „Meistrų užimtumo duomenys“ (Meistras: `uzimtas`, `maxUzsakymuSkaicius`), rašo
  „Priskirto meistro duomenys“ į Užsakymas.
- Langai: Pagrindinis, Užsakymų sąrašo, Užsakymo peržiūros, Laisvų meistrų sąrašo langas. Esybės: Meistras, Užsakymas.

### PA16. Įvesti dalį — *Vadybininkas*
1. Atidaro dalies įvedimo langą → 2. Įveda dalies duomenis → patikrina.
- **Teisingi:** išsaugo → **dalies peržiūros langas**. **Neteisingi:** klaidos pranešimas.

### PA17. Sukurti užsakymą — *Vadybininkas*
1. Atidaro užsakymo kūrimo langą → pateikiamas.
2. Pasirenka automobilį. 3. Pasirenka užsakymo paslaugas (bent viena – kardinalumas 1..*).
4. *opt [reikalingos dalys]:* pasirenka reikalingas dalis.
5. Patvirtina užsakymo sukūrimą → sistema tikrina.
- **Teisingi:** **apskaičiuoja užsakymo kainą** (`bendraKaina`) → išsaugo → **užsakymo peržiūros langas**.
- **Neteisingi:** klaidos pranešimas.
- Būsena kuriant = **„Naujas“** (nustato sistema, vartotojas nerenka).
- Užsakymas susietas su Vizitu (žr. `06_...` P4 dėl automobilio/vizito ir P5 dėl dalių).
- Esybės: Automobilis, Paslauga, Dalis, Užsakymas.

### PA18. Peržiūrėti paslaugą — *Vadybininkas*
Paslaugų sąrašo langas → Paslaugos peržiūros langas.

### PA19. Redaguoti paslaugą — *Vadybininkas*
Paslaugos redagavimo langas → redaguoja → tikrina → teisingi: išsaugo → **redaguotos paslaugos peržiūros langas**; neteisingi: klaida.

### PA20. Sukurti paslaugą — *Vadybininkas*
Paslaugos kūrimo langas → įveda → tikrina → teisingi: išsaugo → **naujos paslaugos peržiūros langas**; neteisingi: klaida.
- **Paslaugos šalinimo PA nėra.**

### PA21. Redaguoti darbuotoją — *Vadybininkas*
1. Atidaro darbuotojų sąrašą → 2. Pasirenka darbuotoją → darbuotojo redagavimo langas.
3. Pakeičia duomenis. *opt [nori pakeisti pareigas]:* **pasirenka naujas darbuotojo pareigas** (Vadybininkas ↔ Meistras).
4. Patvirtina → tikrina → teisingi: išsaugo → **darbuotojo peržiūros langas**; neteisingi: klaida.
- DSD: rašo į Naudotojas ir Meistras.

### PA22. Sukurti darbuotoją — *Vadybininkas*
1. Atidaro darbuotojo kūrimo langą → 2. Įveda darbuotojo duomenis.
3. *opt [kuriamas darbuotojas yra meistras]:* nurodo meistro kvalifikaciją (ir kitus meistro atributus).
4. Patvirtina → tikrina → teisingi: išsaugo → **darbuotojo peržiūros langas**; neteisingi: klaida.
- Darbuotojas = Vadybininkas arba Meistras (pareigų pasirinkimas būtinas).
- DSD rašo: „Naudotojo duomenys“ → Naudotojas, „Meistro duomenys“ → Meistras.

### PA23. Peržiūrėti darbuotoją — *Vadybininkas*
1. Atidaro darbuotojų sąrašą.
2. *opt [nori ieškoti]:* įveda **paieškos kriterijus** → sistema atrenka darbuotojus pagal kriterijus.
3. Pasirenka darbuotoją → sistema gauna duomenis: rasti – rodo; nerasti – klaidos pranešimas.
- Sąraše – **visi darbuotojai** (Naudotojas + Meistras duomenys), t.y. ir vadybininkai, ir meistrai.

## D. Darbuotojo posistemė (Vadybininkas ir Meistras)

### PA24. Peržiūrėti dalies likutį — *Darbuotojas*
1. **Įveda dalies kodą** → sistema ieško dalies.
- **Rasta:** grąžina informaciją apie dalį ir jos likutį.
- **Nerasta:** pranešimas, kad dalies nėra sistemoje.
- Analizės klasės: Dalių sąrašo langas, Dalies peržiūros langas (sąrašas leidžiamas, bet paieška pagal kodą privaloma).

### PA25. Redaguoti dalies likutį — *Darbuotojas*
Dalies duomenų redagavimo langas → redaguoja → tikrina → teisingi: išsaugo → **dalies peržiūros langas**; neteisingi: klaida.

### PA26. Redaguoti užsakymą — *Darbuotojas* + *El. pašto serveris*
1. Atidaro užsakymo redagavimo langą → 2. Redaguoja užsakymo duomenis → tikrina.
- **Teisingi:** **išsiunčia el. laišką klientui** (per El. pašto serverį) → išsaugo → **redaguoto užsakymo peržiūros langas**.
- **Neteisingi:** klaidos pranešimas.
- Laiškas siunčiamas automatiškai kaip šio PA dalis (funkcija „El. laiškų siuntimas kliento informavimui“),
  **ne** atskiru mygtuku.

### PA27. Peržiūrėti užsakymą — *Darbuotojas*
Užsakymų sąrašo langas → Užsakymo peržiūros langas. Analizės klasės: Užsakymų valdiklis →
Užsakymas, Paslauga, Dalis, Automobilis (peržiūroje rodomi susiję duomenys).
