# Prototipo nukrypimai nuo projekto (pagal atsakingus narius)

Tikrinta: 2026-12-12, lyginant kodą su MagicDraw modeliu ir `01`–`06` taisyklių failais.
Čia – **kodo** problemos (ką taisyti programuojant). Pačių diagramų problemos – `06_projekto_priestaravimai.md`.

Svarba: 🔴 pažeidžia teises arba privalomą PA eigą / duomenų modelį · 🟠 trūksta suprojektuoto elemento arba pridėta
nesuprojektuota funkcija · 🟡 smulkmena. Būsena: ✅ ištaisyta · ⏳ liko.

Pastaba: prototipo formos sąmoningai neišsaugo duomenų (`prototype_submit`) – tai **nėra** pažeidimas; vertinama, ką
UI, URL, teisės, formos ir modeliai daro ar žada.

## Suvestinė

| Atsakingas | Liko 🔴 | Liko 🟠 | Liko 🟡 | Ištaisyta |
|---|:-:|:-:|:-:|:-:|
| [Martynas Matutis](#martynas-matutis) | 0 | 0 | 0 | 15 |
| [Kristupas Paulauskas](#kristupas-paulauskas) | 5 | 5 | 2 | 0 |
| [Lukas Dargevičius](#lukas-dargevičius) | 2 | 4 | 1 | 2 |
| [Viltė Gluoksnytė](#viltė-gluoksnytė) | 0 | 0 | 0 | 7 |
| [Gustas Šadbaras](#gustas-šadbaras) | 0 | 4 | 1 | 0 |
| [Bendri](#bendri) | 0 | 0 | 3 | 1 |

---

## Martynas Matutis

Registracija, sąskaitos (sukūrimas, peržiūra, redagavimas), dalies likučių peržiūra, dalies poreikio prognozavimas –
**visa įgyvendinta pagal projektą** (`02_…`). Ištaisyta:

| ID | Kas padaryta |
|---|---|
| ✅ E9 | Registracija: paskyros tipas, el. pašto unikalumas, „paskyra jau egzistuoja“; po sėkmės – Prisijungimo langas (P46), prisijungus – Pagrindinis langas |
| ✅ N2 | Pašalintas nesuprojektuotas el. pašto patvirtinimas registruojantis |
| ✅ V4 | Formų etiketės „Prisijungimo vardas“, „Vardas“ |
| ✅ E2 | Redaguoti galima tik neapmokėtą sąskaitą |
| ✅ E3 | Sąskaitos būsena neredaguojama (keičia tik apmokėjimas); sumos – iš užsakymo |
| ✅ E4 | Sąskaitos kūrimas: užsakymų sąrašas → forma su užsakymo duomenimis |
| ✅ E14 | Sąskaitų filtravimas pagal kriterijus |
| ✅ N9 | Pašalintas „Atsisiųsti PDF“ |
| ✅ V3 (dalis) | Sąskaitos peržiūroje pašalinta nuoroda į užsakymą ir mokėjimų sąrašas (nėra navigavimo plane / DSD) |
| ✅ E13 | Dalies paieška pagal kodą, „dalies nėra sistemoje“ |
| ✅ N8 | Pašalintas „Užsakyti iš tiekėjo“ |
| ✅ E17 | Prognozavimą paleidžia tik Laikmatis (kas valandą), prognozė išsaugoma, pranešimas vadybininkui, „trūksta duomenų“; rankinis mygtukas pašalintas |
| ✅ D1, D2, D6–D8 | Sukurti `Mokejimas`, `DaliesPrognoze`; sąskaita be `saskaitos_nr`, su `stripe_mokejimo_id`, `vadybininkas`, tik 2 būsenos |
| ✅ D3–D5 | `Uzsakymas.vizitas` – privalomas OneToOne, `automobilis` per vizitą, `vadybininkas` privalomas |
| ✅ D9, D11–D16 | Privalomi / neprivalomi laukai pagal DDL, „valdo“ FK (`editable=False`) |

---

## Kristupas Paulauskas

| ID | Svarba | Vieta | Problema | Ką daryti | Būsena |
|---|:-:|---|---|---|:-:|
| E1 | 🔴 | `orders/views.py::assign_master`, `orders/assign_master.html` | Nėra **automatinio** mažiausiai užimto meistro parinkimo ir „siūlomo meistro“ – tik radijo mygtukų sąrašas. Tai pagrindinė funkcija „Automatinis mechaniko priskyrimas“. | Apskaičiuoti užimtumą (aktyvūs užsakymai vs `max_uzsakymu_skaicius`), rodyti siūlomą meistrą su „Patvirtinti“; *opt* „Pasirinkti kitą“ → laisvų meistrų sąrašas; jei nėra – pranešimas. | ⏳ |
| E5 | 🔴 | `orders/forms.py::UzsakymasForm` (`busena`) | Kuriant užsakymą galima pasirinkti būseną; projekte nauja būsena visada „Naujas“. | Iš kūrimo formos pašalinti `busena`. | ⏳ |
| E10 | 🔴 | `accounts/views.py::employee_create` | Visada kuriamas Meistras; nėra pareigų pasirinkimo; nėra slaptažodžio lauko; po sėkmės – sąrašas (turi būti darbuotojo peržiūros langas). | Pareigų pasirinkimas (Meistras / Vadybininkas) su atitinkamais laukais; redirect į `employee_detail`. | ⏳ |
| E11 | 🔴 | `accounts/views.py::employee_edit` | Nėra *opt* „pasirinkti naujas pareigas“; redaguoti galima tik meistrus. | Pridėti pareigų keitimą, leisti redaguoti ir vadybininkus. | ⏳ |
| E12 | 🔴 | `accounts/views.py::employee_list` | Sąraše tik meistrai; nėra paieškos pagal kriterijus. | Rodyti visus darbuotojus su pareigomis; paieškos forma. | ⏳ |
| E6 | 🟠 | `orders/forms.py` | Užsakymas turi turėti ≥ 1 paslaugą (kardinalumas 1..*). | Forma: `paslaugos` privalomas. | ⏳ |
| K1 | 🟠 | `orders/forms.py::UzsakymasForm` (`vizitas`) | Vizito sąraše rodomi ir vizitai, kurie jau turi užsakymą (OneToOne – išsaugoti nepavyks). Dalių pasirinkimas (`UzsakymoDalis`) dar neįgyvendintas – mygtukas „Pridėti dalis“. | Rodyti tik vizitus be užsakymo; įgyvendinti dalių + kiekio pasirinkimą (rašyti į `UzsakymoDalis`). | ⏳ |
| E16 | 🟠 | `employee_create`, `order_create` | Po sėkmingo kūrimo turi būti rodomas naujo įrašo peržiūros langas, ne sąrašas. | Redirect į `*_detail`. | ⏳ |
| N1 | 🟠 | `templates/accounts/login.html` | „Pamiršote slaptažodį?“ – nėra PA. | Pašalinti. | ⏳ |
| N3 | 🟠 | `templates/accounts/employee_form.html` | TODO: prisijungimo duomenų siuntimas el. paštu – nėra PA. | Pašalinti TODO. | ⏳ |
| N12 | 🟡 | `orders/views.py::assign_master` TODO | Kvalifikacijos tikrinimas priskiriant – DSD naudoja tik užimtumą. | Suderinti arba nedaryti. | ⏳ |
| N13 | 🟡 | `templates/accounts/login.html` | Demo naudotojų užuomina. | Pašalinti prieš atsiskaitymą. | ⏳ |

## Lukas Dargevičius

| ID | Svarba | Vieta | Problema | Ką daryti | Būsena |
|---|:-:|---|---|---|:-:|
| T3 | 🔴 | `accounts/views.py::profile_edit`, `profile_delete`, `profile_detail.html` | Redaguoti / šalinti paskyrą gali ir **Meistras** (PA – tik Vizitų naudotojas). | `role_required(Role.KLIENTAS, Role.VADYBININKAS)`; mygtukus rodyti tik joms. | ⏳ |
| E8 | 🔴 | `templates/accounts/profile_delete.html` | Nėra **slaptažodžio** įvedimo ir tikrinimo. | Slaptažodžio laukas; neteisingas – klaida; teisingas – pašalinti, atjungti, pranešimas. | ⏳ |
| N4 | 🟠 | `templates/vehicles/visit_detail.html` | „Atšaukti vizitą“ – nėra PA. | Pašalinti. | ⏳ |
| N5 | 🟠 | `templates/vehicles/visit_form.html` | TODO: patvirtinimo laiškas sukūrus vizitą – nėra PA. | Pašalinti TODO. | ⏳ |
| E18 | 🟠 | `billing/views.py::invoice_pay` | Sekų diagramoje klientas mokėjimo duomenis įveda **sistemos lange** (ne Stripe Checkout nukreipimas); po sėkmės reikia sukurti `Mokejimas`, nustatyti `apmokejimo_data`. | Stripe Elements / PaymentIntent; `stripe_client.nurasyti_lesas` (dabar tuščia). | ⏳ |
| E16 | 🟠 | `vehicles/views.py::visit_create` | Po sukūrimo – naujo vizito peržiūros langas, ne sąrašas. | Redirect į `visit_detail`. | ⏳ |
| D18 | 🟡 | `vehicles` | Nėra tikrinimo `vizitas.klientas == vizitas.automobilis.savininkas` (`06_…` P10). | Pridėti validaciją arba klientą imti iš automobilio. | ⏳ |
| ✅ D9 | | `vehicles/models.py` | Vizito numatyta būsena „Suplanuotas“. | | ✅ |
| ✅ D12 | | `accounts/models.py` | Vadybininko laukai privalomi. | | ✅ |

## Viltė Gluoksnytė

| ID | Svarba | Vieta | Problema | Ką daryti | Būsena |
|---|:-:|---|---|---|:-:|
| T1 | 🔴 | `vehicles/views.py::car_list`, `car_detail` | „Peržiūrėti automobilį“ – IS naudotojas, bet **Meistras** gauna 403. | `role_required()`; klientui – tik savi. | ✅ |
| T2 | 🔴 | `main/context_processors.py` (`"Automobiliai" … (K,)`) | Meniu „Automobiliai“ rodomas tik Klientui. | Rolės `(K, M, V)`. | ✅ |
| T4 | 🔴 | `templates/vehicles/car_list.html`, `vehicles/forms.py` | „Sukurti automobilį“ gali ir Vadybininkas, bet mygtukas tik Klientui, formoje nėra kliento pasirinkimo (`06_…` P20). | Rodyti mygtuką Vadybininkui; pridėti savininko pasirinkimą. | ✅ |
| N6 | 🟠 | `templates/vehicles/car_detail.html` | „Tikrinti VIN“ peržiūros lange – VIN tikrinamas tik kuriant. | Pašalinti. | ✅ |
| E15 | 🟠 | `vehicles/car_form.html`, `views.py::car_create` | Atskiras „Patikrinti VIN“ mygtukas; po sėkmės – sąrašas. VIN turi būti tikrinamas pateikus formą, po sėkmės – automobilio peržiūros langas. | Tikrinti VIN `POST` metu (per VIN sąsają); redirect į `car_detail`. | ✅ |
| E16 | 🟠 | `inventory/views.py::part_create` | Po įvedimo – dalies peržiūros langas, ne sąrašas. | Redirect į `part_detail`. | ✅ |
| ✅ D16 | | `vehicles/models.py` | `pagaminimo_metai`, `kuro_tipas` neprivalomi. | | ✅ |

## Gustas Šadbaras

| ID | Svarba | Vieta | Problema | Ką daryti | Būsena |
|---|:-:|---|---|---|:-:|
| E7 | 🟠 | `orders/views.py::order_edit` TODO | Laiškas siunčiamas tik „kai keičiasi būsena“; projekte – po **kiekvieno** sėkmingo redagavimo (po išsaugojimo – `06_…` P25). | Siųsti po kiekvieno sėkmingo išsaugojimo per El. pašto sąsają. | ⏳ |
| N10 | 🟠 | `templates/orders/order_detail.html` | Rankinis „Informuoti klientą“ – laiškas turi būti automatinis. | Pašalinti. | ⏳ |
| N7 | 🟠 | `templates/services/service_detail.html` | „Šalinti“ paslaugą – nėra PA. | Pašalinti. | ⏳ |
| E16 | 🟠 | `services/views.py::service_create` | Po sukūrimo – naujos paslaugos peržiūros langas, ne sąrašas. | Redirect į `service_detail`. | ⏳ |
| N11 | 🟡 | `templates/orders/order_detail.html` | „Pridėti dalį“ jau sukurtam užsakymui – PA dalis renkasi tik kuriant (K1). | Suderinti su Kristupu; arba įtraukti į redagavimą. | ⏳ |

Prielaidos (suderinti, `01_…`): meistras mato tik jam priskirtus užsakymus, redaguoja tik būseną ir pastabą
(`orders/views.py`, `MeistroUzsakymasForm`); meistras redaguoja tik dalies likutį (`LikutisForm`, Viltė).

## Bendri

| ID | Svarba | Vieta | Problema | Ką daryti | Būsena |
|---|:-:|---|---|---|:-:|
| T5 | 🟡 | `main/dashboard.html`, `partials/header.html` | Rodoma rolė „Administratorius“ – tokios rolės nėra. | Nerodyti; naudotojui be profilio – „rolė nepriskirta“. | ⏳ |
| V5 | 🟡 | `main/dashboard.html` | „UserRole:“ – angliškai. | „Rolė:“. | ⏳ |
| V6 | 🟡 | `partials/not_implemented_modal.html` | Antraštė „Notimplemented“. | „Funkcija neįgyvendinta“. | ⏳ |
| ✅ D10/P11 | | modeliai | Sąskaitos būsenos sutvarkytos; vizito / užsakymo papildomos būsenos – derinti. | | ✅ dalinai |
