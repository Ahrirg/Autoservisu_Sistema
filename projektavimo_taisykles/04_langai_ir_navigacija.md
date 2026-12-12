# 04. Langai ir navigacija

Šaltiniai: `naudotojo_sasajos_navigavimo_planas.png`, `analizes_klasiu_diagramos/*.png`.

## Langų sąrašas → esami URL

| Langas (projekte) | URL name prototipe | PA |
|---|---|---|
| Prisijungimo langas | `accounts:login` | 1 |
| Registracijos langas | `accounts:register` | 5 |
| Pagrindinis langas | `main:dashboard` | – |
| Naudotojo peržiūros langas | `accounts:profile` | 3, 4 |
| Naudotojo redagavimo langas | `accounts:profile_edit` | 3 |
| Naudotojo šalinimo langas | `accounts:profile_delete` | 4 |
| Automobilių sąrašo langas | `vehicles:car_list` | 2 |
| Automobilio peržiūros langas | `vehicles:car_detail` | 2, 9 |
| Automobilio sukūrimo langas | `vehicles:car_create` | 9 |
| Vizitų sąrašo langas | `vehicles:visit_list` | 7 |
| Vizito peržiūros langas | `vehicles:visit_detail` | 6, 7, 8 |
| Vizito sukūrimo langas | `vehicles:visit_create` | 6 |
| Vizito redagavimo langas | `vehicles:visit_edit` | 8 |
| Darbuotojų sąrašo langas | `accounts:employee_list` | 21, 23 |
| Darbuotojo peržiūros langas | `accounts:employee_detail` | 21, 22, 23 |
| Darbuotojo kūrimo langas | `accounts:employee_create` | 22 |
| Darbuotojo redagavimo langas | `accounts:employee_edit` | 21 |
| Užsakymų sąrašo langas | `orders:order_list` | 15, 27 |
| Užsakymo peržiūros langas | `orders:order_detail` | 15, 17, 26, 27 |
| Užsakymo kūrimo langas | `orders:order_create` | 17 |
| Užsakymų redagavimo langas | `orders:order_edit` | 26 |
| Laisvų meistrų sąrašo langas | `orders:assign_master` | 15 |
| Dalių sąrašo langas | `inventory:part_list` | 12, 24 |
| Dalies peržiūros langas | `inventory:part_detail` | 16, 24, 25 |
| Dalies įvedimo langas | `inventory:part_create` | 16 |
| Dalies redagavimo langas | `inventory:part_edit` | 25 |
| Paslaugų sąrašo langas | `services:service_list` | 18 |
| Paslaugos peržiūros langas | `services:service_detail` | 18, 19, 20 |
| Paslaugų kūrimo langas | `services:service_create` | 20 |
| Paslaugų redagavimo langas | `services:service_edit` | 19 |
| Sąskaitų sąrašo langas | `billing:invoice_list` | 10, 13, 14 |
| Sąskaitos peržiūros langas | `billing:invoice_detail` | 10, 11, 14 |
| Sąskaitos kūrimo langas | `billing:invoice_create` | 13 |
| Sąskaitos redagavimo langas | `billing:invoice_edit` | 14 |
| Sąskaitos apmokėjimo langas | `billing:invoice_pay` | 11 |

Ne-UI sąsajos (analizės klasės): **Stripe sąsaja**, **El. pašto sąsaja**, **Laikmačio sąsaja**,
VIN išorinės sistemos sąsaja.

Naujų langų (puslapių) nekurti, jei jų nėra šioje lentelėje.

## Navigavimo planas (perėjimai)

- Prisijungimo langas → Pagrindinis langas; Prisijungimo langas → Registracijos langas.
- **Pagrindinis langas →** Automobilių sąrašo, Vizitų sąrašo, Naudotojo peržiūros, Darbuotojų sąrašo,
  Užsakymų sąrašo, Dalių sąrašo, Paslaugų sąrašo, Sąskaitų sąrašo langai
  (rodyti tik tiems, kurių rolė turi atitinkamą PA – žr. `01_...`).
- Automobilių sąrašo → Automobilio sukūrimo, Automobilio peržiūros; Automobilio sukūrimo → Automobilio peržiūros.
- Vizitų sąrašo → Vizito sukūrimo, Vizito peržiūros; Vizito sukūrimo → Vizito peržiūros;
  Vizito redagavimo ↔ Vizito peržiūros.
- Naudotojo peržiūros → Naudotojo redagavimo, Naudotojo šalinimo.
- Darbuotojų sąrašo → Darbuotojo peržiūros, Darbuotojo kūrimo; Darbuotojo kūrimo → Darbuotojo peržiūros;
  Darbuotojo peržiūros → Darbuotojo redagavimo.
- Užsakymų sąrašo → Užsakymo kūrimo, Užsakymo peržiūros; Užsakymo kūrimo → Užsakymo peržiūros;
  Užsakymo peržiūros → Užsakymų redagavimo, Laisvų meistrų sąrašo.
- Dalių sąrašo → Dalies įvedimo, Dalies peržiūros, Dalies redagavimo; Dalies įvedimo → Dalies peržiūros;
  Dalies peržiūros → Dalies redagavimo.
- Paslaugų sąrašo → Paslaugų kūrimo, Paslaugos peržiūros; Paslaugos peržiūros → Paslaugų redagavimo → Paslaugų sąrašo.
- Sąskaitų sąrašo → Sąskaitos kūrimo, Sąskaitos peržiūros; Sąskaitos kūrimo → Sąskaitos peržiūros;
  Sąskaitos peržiūros → Sąskaitos redagavimo, Sąskaitos apmokėjimo.

Kryžminės nuorodos tarp skyrių (pvz. vizitas → naujas užsakymas, užsakymas → sąskaita) plane **nenubrėžtos**.
Jas leidžiama turėti tik jei jos atitinka PA eigą (pvz. PA13 pradedamas nuo užsakymo pasirinkimo) – pažymėti komentaru.

## Analizės klasės (langas → valdiklis → esybės)

| PA | Langai | Valdiklis | Esybės / sąsajos |
|---|---|---|---|
| Prisijungti | Prisijungimo langas | Valdiklis | Naudotojas |
| Apmokėti sąskaitą | Sąskaitų sąrašo, Sąskaitos peržiūros, Sąskaitos apmokėjimo | Sąskaitos valdiklis | Sąskaita, Mokėjimas |
| Sukurti sąskaitą | Sąskaitų sąrašo, Sąskaitos kūrimo, Sąskaitos peržiūros | Sąskaitos valdiklis | Sąskaita |
| Redaguoti sąskaitą | Pagrindinis, Sąskaitų sąrašo, Sąskaitos peržiūros, Sąskaitos redagavimo | Sąskaitos valdiklis | Sąskaita; Stripe sąsaja |
| Prognozuoti dalies poreikį | Dalių sąrašo; Laikmačio sąsaja | Prognozavimo valdiklis | Dalis, Užsakymas, Dalies prognozė |
| Sukurti užsakymą | Užsakymo kūrimo, Užsakymo peržiūros, Užsakymų sąrašo | Užsakymų valdiklis | Automobilis, Paslauga, Užsakymas |
| Redaguoti užsakymą | Užsakymų redagavimo, Užsakymo peržiūros | Užsakymų valdiklis | Užsakymas, Automobilis, Dalis, Paslauga; El. pašto sąsaja |
| Peržiūrėti užsakymą | Pagrindinis, Užsakymų sąrašo, Užsakymo peržiūros | Užsakymų valdiklis | Užsakymas, Paslauga, Dalis, Automobilis |
| Priskirti meistrą | Pagrindinis, Laisvų meistrų sąrašo, Užsakymų sąrašo, Užsakymo peržiūros | Užsakymų valdiklis | Meistras, Užsakymas |
| Sukurti darbuotoją | Darbuotojo peržiūros, Darbuotojo kūrimo, Darbuotojų sąrašo | Darbuotojų valdiklis | Meistras (+Naudotojas pagal DSD) |
| Redaguoti darbuotoją | Pagrindinis, Darbuotojų sąrašo, Darbuotojo peržiūros, Darbuotojo redagavimo | Darbuotojų valdiklis | (Naudotojas, Meistras) |
| Peržiūrėti darbuotoją | Pagrindinis, Darbuotojų sąrašo, Darbuotojo peržiūros | Darbuotojų valdiklis | Meistras, Naudotojas |
| Sukurti / Redaguoti / Peržiūrėti paslaugą | Paslaugų kūrimo / redagavimo, Paslaugos peržiūros, Paslaugų sąrašo | Paslaugų valdiklis | Paslauga |
| Įvesti dalį | Dalių sąrašo, Dalies įvedimo, Dalies peržiūros | Dalių valdiklis | Dalis |
| Redaguoti dalies likutį | Dalių sąrašo, Dalies peržiūros, Dalies redagavimo | Dalių valdiklis | Dalis |
| Peržiūrėti dalies likutį | Dalių sąrašo, Dalies peržiūros | Dalių valdiklis | Dalis |

Django atitikmuo: valdiklis = view funkcijos + (sudėtingesnei logikai) servisų modulis toje programėlėje,
pvz. `apps/orders/services.py::parinkti_maziausiai_uzimta_meistra()`, `apps/inventory/services.py::prognozuoti()`.
