# Front-end prototipo pažeidimai (nukrypimai nuo projekto)

Tikrinta: 2026-12-12, `master` šaka (paskutinis commit `38ada7f`). Lyginta su `projektavimo_failai/`
ir `DB/script.ddl` (taisyklės – šio aplanko `01`–`06` failuose).

Svarba: 🔴 – pažeidžia teises arba privalomą PA eigą / duomenų modelį; 🟠 – trūksta suprojektuoto elemento
arba pridėta nesuprojektuota funkcija; 🟡 – smulkus nukrypimas (pavadinimai, navigacija, prielaidos).

Pastaba: prototipas sąmoningai neišsaugo duomenų (`prototype_submit`) – tai **nėra** pažeidimas.
Vertinama, ką UI, URL, teisės, formos ir modeliai jau dabar daro ar žada (`full implementation goes here` komentarai).

## Ištaisyta (2026-12-12, Martyno Matučio funkcijos ir modeliai)

| ID | Kas padaryta |
|---|---|
| D1, D2 | Sukurti `Mokejimas` ir `DaliesPrognoze` modeliai |
| D3, D4, D5 | `Uzsakymas.vizitas` – privalomas OneToOne; `automobilis` – savybė per vizitą; `vadybininkas` privalomas |
| D6, D7, D8 | Sąskaita be `saskaitos_nr`; pridėta `stripe_mokejimo_id`, `vadybininkas`, numatyta `israsymo_data`; būsenos tik Neapmokėta/Apmokėta |
| D9 | Vizito numatyta būsena „Suplanuotas“ |
| D11–D16 | Privalomi/neprivalomi laukai pagal DDL; „valdo“ FK pridėti (`editable=False`, žr. `06_…` P12) |
| E2, E3, E4 | Sąskaitos kūrimas iš užsakymų sąrašo su sumomis iš užsakymo; redaguoti tik neapmokėtą; būsena neredaguojama; Stripe atnaujinimas |
| E9 | Registracijoje paskyros tipas, el. pašto unikalumas, „paskyra jau egzistuoja“ |
| E13 | Dalies paieška pagal kodą, „dalies nėra sistemoje“ |
| E14 | Sąskaitų filtravimas pagal kriterijus |
| E16 | Sąskaitos kūrimas → sąskaitos peržiūros langas |
| E17 | Prognozavimą paleidžia **tik Laikmatis** (`prognozuoti_dalis --laikmatis`, compose servisas `laikmatis`); rankinis mygtukas „Prognozuoti poreikį“ pašalintas. Prognozės išsaugojimas, pranešimas vadybininkui, „trūksta duomenų“ |
| N8, N9 | Pašalinti „Užsakyti iš tiekėjo“ ir „Atsisiųsti PDF“ |
| V4 | Formų etiketės „Prisijungimo vardas“, „Vardas“ |

## Martyno Matučio funkcijų atitikties patikra (2026-12-12)

Tikrinta pagal PA diagramą, sekų, analizės klasių, duomenų srautų diagramas ir navigavimo planą.

| Funkcija | Atitinka | Pataisyta patikros metu | Lieka suderinti su komanda |
|---|---|---|---|
| Registracija (PA5) | Tipo pasirinkimas, patikra, 3 alternatyvūs scenarijai, rašo į Naudotojas | – | `06_…` P1: bet kas gali registruotis vadybininku. Po sėkmės nukreipiama į prisijungimo langą (diagramoje – tik pranešimas) |
| Sąskaitos peržiūra (PA10) | Sąrašas → *opt* filtras → sąskaita; Klientas mato tik savo | Pašalintas mokėjimų sąrašas (DSD „Sąskaitos peržiūra“ skaito tik Sąskaita) ir nuoroda į užsakymą (navigavimo plane jos nėra) | `06_…` P2 (sekų diagramoje aktorius tik Vadybininkas) |
| Sąskaitos sukūrimas (PA13) | Užsakymų sąrašas → užsakymas → forma su užsakymo duomenimis → patvirtinimas → peržiūros langas | – | Užsakymų sąraše – visi užsakymai be sąskaitos (diagrama būsenos neriboja). Nuoroda „Išrašyti sąskaitą“ užsakymo lange yra kito nario šablone (V3) |
| Sąskaitos redagavimas (PA14) | Tik neapmokėta; patikra; išsaugojimas + Stripe; analizės klasės (sąrašas, peržiūra, redagavimas, Stripe sąsaja) | Mygtukas „Redaguoti“ rodomas tik neapmokėtai | DSD siunčia naujus duomenis į Stripe visada; įgyvendinta – tik jei sąskaitai jau sukurtas Stripe mokėjimas (kitaip nėra ką atnaujinti) |
| Dalies likučių peržiūra (PA24) | Paieška pagal kodą → [rasta] dalies informacija ir likutis / [nerasta] pranešimas; Darbuotojas | Iš dalies peržiūros lango pašalintos prognozių detalės (DSD „Dalies likučių peržiūra“ skaito tik Dalis) | – |
| Dalies poreikio prognozavimas (PA12) | Inicijuoja tik Laikmatis kas savaitę; loop → alt pakanka/nepakanka duomenų → opt pranešimas; rašo Dalies prognozė, skaito Dalis ir Užsakymas | **Pašalintas mygtukas „Prognozuoti poreikį“** (sekų diagramoje inicijuoja tik Laikmatis). Rezultatai vadybininkui rodomi Dalių sąrašo lange (analizės klasės: Vadybininkas → Dalių sąrašo langas → Prognozavimo valdiklis) | `06_…` P5 (`UzsakymoDalis`); „pranešimas vadybininkui“ neturi esybės – rodomas Dalių sąrašo lange |

Kitų narių funkcijos nekeistos (tik pritaikytos prie modelio: `orders/views.py` select_related, `orders/forms.py` be `automobilis`).

---

## 1. Teisės ir rolės

| # | Svarba | Vieta | Pažeidimas | Ką daryti |
|---|:-:|---|---|---|
| T1 | 🔴 | `apps/vehicles/views.py` (`car_list`, `car_detail` – `CLIENT_OR_MANAGER`) | PA2 „Peržiūrėti automobilį“ priklauso *IS naudotojui* – **Meistras** turi matyti automobilius, bet gauna 403. | `car_list`, `car_detail`: `role_required()` (visos rolės); Klientui filtruoti savus. |
| T2 | 🔴 | `apps/main/context_processors.py:11` (`"Automobiliai" … (K,)`) | Meniu punktas „Automobiliai“ rodomas tik Klientui, nors navigavimo plane Pagrindinis langas → Automobilių sąrašo langas, o PA2/PA9 turi ir Vadybininkas (PA9), ir Meistras (PA2). | Rolės `(K, M, V)`. |
| T3 | 🔴 | `apps/accounts/views.py:44,59` (`profile_edit`, `profile_delete` su `role_required()`) ir `templates/accounts/profile_detail.html:6-7` | PA3 „Redaguoti paskyrą“ ir PA4 „Šalinti paskyrą“ priklauso *Vizitų naudotojui* (Klientas, Vadybininkas). **Meistras** dabar gali redaguoti ir šalinti paskyrą. | `role_required(Role.KLIENTAS, Role.VADYBININKAS)`; mygtukus rodyti tik joms. |
| T4 | 🔴 | `templates/vehicles/car_list.html:6`, `apps/vehicles/forms.py` (`AutomobilisForm` be savininko) | PA9 „Sukurti automobilį“ priklauso ir **Vadybininkui**, bet mygtukas rodomas tik Klientui, o forma neturi galimybės pasirinkti kliento (TODO: `savininkas=request.user.klientas`). | Rodyti mygtuką Vadybininkui; jam pridėti kliento (savininko) pasirinkimą. |
| T5 | 🟡 | `templates/main/dashboard.html:5`, `partials/header.html:29` (`default:"Administratorius"`) | Projekte **nėra administratoriaus rolės**. | Nerodyti „Administratorius“; vartotojui be profilio – 403 arba „rolė nepriskirta“. |
| T6 | 🟡 | `apps/orders/views.py::_orders_for` (meistras mato tik savo), `apps/orders/forms.py::MeistroUzsakymasForm` (tik būsena, pastaba), `apps/inventory/forms.py::LikutisForm` | Apribojimai, kurių projekte nėra (PA26/PA27/PA25 – *Darbuotojas* be papildomų sąlygų). Logiški, bet tai **prielaidos**. | Suderinti su komanda; palikus – pažymėti `# PRIELAIDA:` ir įrašyti į `01_aktoriai_ir_teises.md`. |

## 2. Nesuprojektuotos funkcijos (reikia pašalinti arba suderinti su komanda)

| # | Svarba | Vieta | Funkcija | Kodėl pažeidimas |
|---|:-:|---|---|---|
| N1 | 🟠 | `templates/accounts/login.html:14-15` | „Pamiršote slaptažodį?“ (slaptažodžio atkūrimas) | Nėra PA nei funkcijų hierarchijoje. |
| N2 | 🟠 | `templates/accounts/register.html:10` | El. pašto patvirtinimas prieš aktyvuojant paskyrą (TODO) | PA5 baigiasi pranešimu apie sėkmingą registraciją; patvirtinimo nėra. |
| N3 | 🟠 | `templates/accounts/employee_form.html:13` | Prisijungimo duomenų siuntimas darbuotojui el. paštu (TODO) | PA22 el. pašto nenumato. |
| N4 | 🟠 | `templates/vehicles/visit_detail.html:7-8` | „Atšaukti vizitą“ (`busena=ATSAUKTAS`) | Nėra PA „atšaukti vizitą“. |
| N5 | 🟠 | `templates/vehicles/visit_form.html:12` | Patvirtinimo el. laiškas sukūrus vizitą (TODO) | PA6/PA8 el. pašto nenumato; el. paštas tik PA26. |
| N6 | 🟠 | `templates/vehicles/car_detail.html:28-30` | „Tikrinti VIN“ mygtukas automobilio peržiūros lange | PA9: VIN tikrinamas **kuriant**; nepatikrintas automobilis neišsaugomas. Pakartotinio tikrinimo funkcijos nėra. |
| N7 | 🟠 | `templates/services/service_detail.html:7-8` | „Šalinti“ paslaugą | Nėra paslaugos šalinimo PA. |
| N8 | 🟠 | `templates/inventory/part_detail.html:24-26` | „Užsakyti iš tiekėjo“ | Tiekėjų / užsakymų iš tiekėjo projekte nėra. PA12 numato tik **pranešimą vadybininkui**. |
| N9 | 🟠 | `templates/billing/invoice_detail.html:7-8` | „Atsisiųsti PDF“ | Nėra PA / funkcijos. |
| N10 | 🟠 | `templates/orders/order_detail.html:54-56` | „Informuoti klientą“ (rankinis el. laiškas) | PA26: laiškas klientui siunčiamas **automatiškai** po sėkmingo užsakymo redagavimo, ne atskiru mygtuku. |
| N11 | 🟡 | `templates/orders/order_detail.html:51-53` | „Pridėti dalį“ jau sukurtam užsakymui (TODO `UzsakymoDalis`, mažinti likutį) | PA17 dalis leidžia rinktis tik kuriant; modelyje nėra Užsakymas–Dalis ryšio (`06_…` P5). Likučio mažinimo automatiškai projekte nėra. |
| N12 | 🟡 | `apps/orders/views.py::assign_master` TODO, `assign_master.html:7` | Meistro kvalifikacijos tikrinimas priskiriant | DSD naudoja tik „Meistrų užimtumo duomenis“. Logiška, bet nesuprojektuota – suderinti. |
| N13 | 🟡 | `templates/accounts/login.html:19` | Demo naudotojų užuomina | Tik prototipui – pašalinti prieš atsiskaitymą. |

## 3. Panaudojimo atvejų eigos pažeidimai

| # | Svarba | PA | Vieta | Pažeidimas | Ką daryti |
|---|:-:|---|---|---|---|
| E1 | 🔴 | PA15 Priskirti meistrą | `apps/orders/views.py::assign_master`, `templates/orders/assign_master.html` | Nėra **automatinio** mažiausiai užimto meistro parinkimo ir „siūlomo meistro“ – rodomas tik sąrašas su radijo mygtukais (`uzimtas=False`). Tai pagrindinė funkcija „Automatinis mechaniko priskyrimas užsakymui“. Taip pat nėra „laisvų meistrų nėra“ pranešimo kaip atskiro scenarijaus (yra tik tuščio sąrašo tekstas). | Sistema apskaičiuoja užimtumą (aktyvių užsakymų sk. vs `max_uzsakymu_skaicius`, `uzimtas`), pateikia siūlomą meistrą su „Patvirtinti“; *opt* – „Pasirinkti kitą“ atveria laisvų meistrų sąrašą. |
| E2 | 🔴 | PA14 Redaguoti sąskaitą | `apps/billing/views.py::invoice_edit`, `templates/billing/invoice_detail.html:11` | Leidžiama redaguoti **apmokėtą** sąskaitą; mygtukas „Redaguoti“ rodomas visada. | Apmokėtai – pranešimas „apmokėtos sąskaitos redaguoti negalima“, mygtuko nerodyti. |
| E3 | 🔴 | PA11 / PA13 / PA14 | `apps/billing/forms.py:10` (`exclude=("apmokejimo_data",)`) | Vadybininkas formoje gali ranka keisti `busena` (pvz. pažymėti „Apmokėta“), `suma`, `pvm_suma`, `uzsakymas`. Projekte būseną „Apmokėta“ nustato tik sėkmingas Stripe mokėjimas, sumos imamos iš užsakymo. | Kūrimo formoje: tik užsakymo pasirinkimas + `apmokejimo_terminas` (sumos iš užsakymo, būsena „Neapmokėta“). Redagavime `busena` neredaguojama. |
| E4 | 🟠 | PA13 Sukurti sąskaitą | `apps/billing/views.py::invoice_create`, `invoice_form.html` | Eiga turi būti: sistema pateikia **užsakymų sąrašą** → pasirenkamas užsakymas → forma **su užsakymo duomenimis**. Dabar – bendra forma su visais laukais. Sąraše turi būti tik užsakymai be sąskaitos. | Pirmas žingsnis – užsakymų (be sąskaitos) pasirinkimas; po to užpildyta forma. |
| E5 | 🔴 | PA17 Sukurti užsakymą | `apps/orders/forms.py:15` (`"busena"` `UzsakymasForm`) | Kuriant vadybininkas renkasi būseną; projekte nauja būsena visada „Naujas“. | Iš kūrimo formos pašalinti `busena`. |
| E6 | 🟠 | PA17 | `apps/orders/forms.py` (`paslaugos` – `blank=True` modelyje) | Užsakymas turi turėti **≥ 1 paslaugą** (kardinalumas 1..*). | Formoje `paslaugos` privalomas. |
| E7 | 🟠 | PA26 Redaguoti užsakymą | `apps/orders/views.py:65-66` TODO, `order_form.html:12` | TODO siunčia laišką tik „when busena changes“; projekte laiškas klientui siunčiamas **po kiekvieno sėkmingo** redagavimo (prieš išsaugant). | Siųsti po kiekvienos sėkmingos validacijos (`El. pašto sąsaja`). |
| E8 | 🔴 | PA4 Šalinti paskyrą | `templates/accounts/profile_delete.html` | Nėra **slaptažodžio įvedimo** ir tikrinimo; neteisingo slaptažodžio scenarijaus nėra. | Forma su slaptažodžio lauku; neteisingas – klaidos pranešimas. |
| E9 | 🔴 | PA5 Registruotis | `apps/accounts/forms.py::RegisterForm` | Nėra **paskyros tipo pasirinkimo (vadybininkas / klientas)** – visada kuriamas Klientas (žr. `06_…` P1). Nėra el. pašto unikalumo tikrinimo („el. paštas neužimtas“). | Pridėti tipo pasirinkimą (arba užfiksuoti komandos sprendimą P1); tikrinti `email` unikalumą. |
| E10 | 🔴 | PA22 Sukurti darbuotoją | `apps/accounts/views.py::employee_create`, `employee_form.html` | Visada kuriamas **Meistras**; negalima sukurti Vadybininko (nėra pareigų pasirinkimo; meistro laukai turi būti *opt*). Nėra slaptažodžio lauko – naudotojas negalės prisijungti. | Pareigų pasirinkimas; meistro laukai tik pasirinkus „Meistras“, vadybininko (`idarbinimo_data`, `atlyginimas`, `darbo_telefonas`) – pasirinkus „Vadybininkas“. Po sėkmės – **darbuotojo peržiūros langas** (dabar redirect į sąrašą). |
| E11 | 🔴 | PA21 Redaguoti darbuotoją | `apps/accounts/views.py::employee_edit` | Nėra *opt* „pasirinkti naujas darbuotojo pareigas“. Redaguoti galima tik meistrus. | Pridėti pareigų keitimą; leisti redaguoti ir vadybininkus. |
| E12 | 🔴 | PA23 Peržiūrėti darbuotoją | `apps/accounts/views.py::employee_list`, `employee_list.html` | Sąraše tik **meistrai** (vadybininkai – irgi darbuotojai). Nėra **paieškos pagal kriterijus**. | Rodyti visus darbuotojus su pareigomis; pridėti paieškos formą. |
| E13 | 🟠 | PA24 Peržiūrėti dalies likutį | `templates/inventory/part_list.html`, `apps/inventory/views.py::part_list` | Nėra **paieškos pagal dalies kodą** ir „dalies nėra sistemoje“ pranešimo. | Pridėti paiešką pagal `katalogo_nr`. |
| E14 | 🟠 | PA10 Peržiūrėti sąskaitą | `templates/billing/invoice_list.html` | Nėra *opt* filtravimo pagal paieškos kriterijus. | Pridėti filtrą. |
| E15 | 🟠 | PA9 Sukurti automobilį | `templates/vehicles/car_form.html:6`, `apps/vehicles/views.py::car_create` | Atskiras „Patikrinti VIN“ mygtukas formoje; po sėkmės redirect į **sąrašą**. PA9: VIN tikrinamas pateikus formą, po sėkmės rodomas **automobilio peržiūros langas**. | Tikrinti VIN `POST` metu; redirect į `car_detail`. |
| E16 | 🟠 | Visi kūrimo PA | `prototype_submit(...)` kvietiniai: `employee_create`, `service_create`, `part_create`, `order_create`, `invoice_create`, `visit_create`, `car_create` → `*_list` | Projekte po sėkmingo kūrimo rodomas **naujo įrašo peržiūros langas** (PA6, PA9, PA16, PA17, PA20, PA22), o ne sąrašas. | Įgyvendinant – redirect į `*_detail`. |
| E17 | 🟠 | PA12 Prognozuoti dalies poreikį | `templates/inventory/part_list.html:8-9` | Pagrindinis paleidimas – **Laikmatis kas savaitę**; prototipe tik rankinis mygtukas. Nėra pranešimo vadybininkui ir „trūksta duomenų“ žymos. | Management command + planuoklis; mygtukas gali likti (Vadybininkas → Dalių sąrašo langas → Prognozavimo valdiklis yra analizės diagramoje). |
| E18 | 🟡 | PA11 Apmokėti sąskaitą | `apps/billing/views.py::invoice_pay` TODO, `invoice_pay.html:17` | TODO planuoja Stripe Checkout (nukreipimas į Stripe puslapį). Sekų diagramoje klientas mokėjimo duomenis įveda **sistemos lange**, sistema siunčia nurašymo užklausą. Taip pat būtina sukurti **Mokėjimas** įrašą. | Stripe Elements / PaymentIntent arba suderinti; kurti `Mokejimas`. |

## 4. Duomenų modelio pažeidimai

| # | Svarba | Vieta | Pažeidimas | Ką daryti |
|---|:-:|---|---|---|
| D1 | 🔴 | `apps/billing/models.py` | Nėra esybės **Mokėjimas** (data, suma, budas, stripeId; Sąskaita 1 — 0..* Mokėjimas). | Sukurti modelį. |
| D2 | 🔴 | `apps/inventory/models.py` | Nėra esybės **DaliesPrognozė** (data, kiekis, patikimumas; Dalis 1 — 0..*). | Sukurti modelį. |
| D3 | 🔴 | `apps/orders/models.py:20` | `Uzsakymas.vizitas` – `ForeignKey(null=True)`, `related_name="uzsakymai"`. Projekte: **privalomas ir unikalus** (Vizitas 1 — 0..1 Užsakymas). | `OneToOneField(Vizitas, on_delete=PROTECT, related_name="uzsakymas")`. |
| D4 | 🔴 | `apps/orders/models.py:17` | `Uzsakymas.automobilis` – laukas, kurio **nėra** modelyje (automobilis pasiekiamas per vizitą). | Pašalinti; naudoti `uzsakymas.vizitas.automobilis` (žr. `06_…` P4). |
| D5 | 🟠 | `apps/orders/models.py:27` | `Uzsakymas.vadybininkas` – `null=True`; DDL `NOT NULL`. | Privalomas, nustatomas iš prisijungusio vadybininko. |
| D6 | 🟠 | `apps/billing/models.py:12` | `Saskaita.saskaitos_nr` – laukas, kurio **nėra** projekte. | Pašalinti arba suderinti ir įrašyti į `03_…`. Rodyti `pk`. |
| D7 | 🟠 | `apps/billing/models.py` | Trūksta `stripe_mokejimo_id` ir `vadybininkas` (FK NOT NULL); `israsymo_data` be numatytosios (DDL `CURRENT_DATE`). | Pridėti. |
| D8 | 🟠 | `apps/billing/models.py:10` | Būsena `ATSAUKTA` – projekte tik „Neapmokėta“ / „Apmokėta“. | Pašalinti arba suderinti (`06_…` P11). |
| D9 | 🟠 | `apps/vehicles/models.py:37-42` | Vizito būsenos `registruotas/patvirtintas/atliktas/atsauktas`, numatyta „Registruotas“. Projekte numatyta **„Suplanuotas“**. | Numatyta reikšmė „Suplanuotas“; kitas būsenas suderinti. |
| D10 | 🟡 | `apps/orders/models.py:11-15` | Užsakymo būsenos „Vykdomas“, „Laukia dalių“, „Atliktas“ projekte neapibrėžtos (yra tik „Naujas“). | Suderinti ir įrašyti į `03_…`. |
| D11 | 🟠 | `apps/accounts/models.py:18`, `forms.py:36` | `Klientas.adresas` – `blank=True`, registracijoje `required=False`. DDL CHECK: Klientui **privalomas**. | Padaryti privalomu. |
| D12 | 🟠 | `apps/accounts/models.py:35-40` | `Vadybininkas.idarbinimo_data` (`null=True`), `darbo_telefonas` (`blank=True`), `atlyginimas` (default 0) – DDL CHECK reikalauja reikšmių. | Privalomi. |
| D13 | 🟠 | `apps/accounts/models.py:53,58` | `Meistras.kvalifikacija` (`blank=True`), `idarbinimo_data` (`null=True`) – projekte privalomi. | Privalomi. |
| D14 | 🟠 | `apps/accounts/models.py` | Nėra ryšio **Vadybininkas valdo Meistras** (`fk_Vadybininkas`). | Pridėti `Meistras.vadybininkas` FK (arba užfiksuoti sprendimą `06_…` P12). |
| D15 | 🟡 | `apps/vehicles/models.py`, `services/models.py`, `inventory/models.py` | Nėra „valdo“ FK: Automobilis→Vadybininkas (NOT NULL), Vizitas→Vadybininkas (NULL), Paslauga→Vadybininkas, Dalis→Vadybininkas, Dalis→Meistras. | Pridėti arba užfiksuoti sprendimą `06_…` P12. |
| D16 | 🟡 | `apps/vehicles/models.py:21` | `pagaminimo_metai` privalomas; projekte **neprivalomas**. `kuro_tipas` privalomas su fiksuotu sąrašu; projekte – neprivalomas String. | `null=True, blank=True`; sąrašą suderinti. |
| D17 | 🟡 | `apps/inventory/models.py:7` | `katalogo_nr` – privalomas, unikalus `CharField`; projekte `int`, neprivalomas. | Suderinti (`06_…` P8). |
| D18 | 🟡 | `apps/vehicles/models.py` | Nėra tikrinimo, kad `vizitas.klientas == vizitas.automobilis.savininkas`. | Pridėti validaciją (`06_…` P10). |

## 5. Navigacija ir pavadinimai

| # | Svarba | Vieta | Pažeidimas | Ką daryti |
|---|:-:|---|---|---|
| V1 | 🟡 | `templates/vehicles/car_detail.html:6-8` | Automobilio peržiūra → Vizito kūrimas („Registruoti vizitą“) – perėjimo plane nėra. | Leistina kaip patogumas, bet pažymėti; arba pašalinti. |
| V2 | 🟡 | `templates/vehicles/visit_detail.html:9` | Vizitas → Užsakymo kūrimas – perėjimo plane nėra (bet atitinka ryšį Vizitas–Užsakymas, `06_…` P4). | Palikti ir įrašyti į `04_…` kaip suderintą. |
| V3 | 🟡 | `templates/orders/order_detail.html:8-12`, `billing/invoice_detail.html:10` | Užsakymas ↔ Sąskaita nuorodos – plane nėra. | Palikti, jei komanda sutinka (PA13 prasideda nuo užsakymo), įrašyti į `04_…`. |
| V4 | 🟡 | `apps/accounts/forms.py:13-14` (`USER_LABELS`) | `username` pavadintas „Pavadinimas“, `first_name` – „Tikrasis vardas“. Projekte: **prisijungimo vardas**, **vardas**. | „Prisijungimo vardas“, „Vardas“. |
| V5 | 🟡 | `templates/main/dashboard.html:5` | „UserRole:“ – angliškas tekstas. | „Rolė:“. |
| V6 | 🟡 | `templates/partials/not_implemented_modal.html:6` | Modalo antraštė „Notimplemented“. | „Funkcija neįgyvendinta“ (arba pašalinti kartu su N1–N10). |

---

## Kas atitinka projektą (nekeisti)

- Langų rinkinys ir URL struktūra atitinka navigavimo planą (visi 35 langai yra, papildomų puslapių nėra).
- Rolių nustatymas per profilius (`Klientas`/`Vadybininkas`/`Meistras`) ir `role_required` dekoratorius.
- Klientas mato tik savo automobilius, vizitus ir sąskaitas.
- Paslaugos, Darbuotojai – tik Vadybininkui; Dalys ir Užsakymai – Vadybininkui ir Meistrui; Vizitai – Klientui ir Vadybininkui.
- Klientui „Apmokėti“ rodomas tik neapmokėtai sąskaitai.
- `Paslauga`, `Dalis` (išskyrus D17), `Saskaita`–`Uzsakymas` OneToOne, `Uzsakymas`–`Paslauga` M2M atitinka modelį.
