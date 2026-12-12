# 04. Langai ir navigacija

Šaltiniai: modelio „Naudotojo sąsajos navigavimo planas“ (paketas „6 …“) ir analizės klasių diagramos
(paketas „5 Analizės klasių diagramos“). Navigavimo plane langai sujungti ryšiais – programuojant tai reiškia,
kad iš vieno lango į kitą turi būti nuoroda / mygtukas / nukreipimas.

**Taisyklė:** naujų puslapių nekurti, jei lango nėra šioje lentelėje.

## Langai → URL ir atsakingi

| Langas (modelyje) | URL name | Atsakingas | Naudoja PA |
|---|---|---|---|
| Prisijungimo langas | `accounts:login` | Kristupas | Prisijungti |
| Registracijos langas | `accounts:register` | Martynas | Registruotis |
| Pagrindinis langas | `main:dashboard` | Visi | – |
| Naudotojo peržiūros langas („Nadotojo…“ – P44) | `accounts:profile` | Lukas | Redaguoti / Šalinti paskyrą |
| Naudotojo redagavimo langas | `accounts:profile_edit` | Lukas | Redaguoti paskyrą |
| Naudotojo šalinimo langas | `accounts:profile_delete` | Lukas | Šalinti paskyrą |
| Automobilių sąrašo langas („Automobilų…“) | `vehicles:car_list` | Viltė | Peržiūrėti / Sukurti automobilį |
| Automobilio peržiūros langas | `vehicles:car_detail` | Viltė | Peržiūrėti / Sukurti automobilį |
| Automobilio sukūrimo langas | `vehicles:car_create` | Viltė | Sukurti automobilį |
| Vizitų sąrašo langas | `vehicles:visit_list` | Lukas | Sukurti / Peržiūrėti vizitą |
| Vizito peržiūros langas | `vehicles:visit_detail` | Lukas | Sukurti / Peržiūrėti / Redaguoti vizitą |
| Vizito sukūrimo langas | `vehicles:visit_create` | Lukas | Sukurti vizitą |
| Vizito redagavimo langas | `vehicles:visit_edit` | Lukas | Redaguoti vizitą |
| Darbuotojų sąrašo langas | `accounts:employee_list` | Kristupas | Darbuotojų PA |
| Darbuotojo peržiūros langas | `accounts:employee_detail` | Kristupas | Darbuotojų PA |
| Darbuotojo kūrimo langas | `accounts:employee_create` | Kristupas | Sukurti darbuotoją |
| Darbuotojo redagavimo langas | `accounts:employee_edit` | Kristupas | Redaguoti darbuotoją |
| Užsakymų sąrašo langas | `orders:order_list` | Gustas / Kristupas | Peržiūrėti užsakymą, Sukurti užsakymą, Priskirti meistrą |
| Užsakymo peržiūros langas | `orders:order_detail` | Gustas | Peržiūrėti / Redaguoti užsakymą, Priskirti meistrą |
| Užsakymo kūrimo langas | `orders:order_create` | Kristupas | Sukurti užsakymą |
| Užsakymų redagavimo langas | `orders:order_edit` | Gustas | Redaguoti užsakymą |
| Laisvų meistrų sąrašo langas | `orders:assign_master` | Kristupas | Priskirti meistrą |
| Dalių sąrašo langas | `inventory:part_list` | Martynas / Viltė | Peržiūrėti dalies likutį (paieška), Įvesti dalį, Prognozuoti (rezultatai) |
| Dalies peržiūros langas | `inventory:part_detail` | Martynas | Peržiūrėti dalies likutį, Įvesti dalį, Redaguoti likutį |
| Dalies įvedimo langas | `inventory:part_create` | Viltė | Įvesti dalį |
| Dalies redagavimo langas | `inventory:part_edit` | Viltė | Redaguoti dalies likutį |
| Paslaugų sąrašo langas | `services:service_list` | Gustas | Paslaugų PA |
| Paslaugos peržiūros langas | `services:service_detail` | Gustas | Paslaugų PA |
| Paslaugų kūrimo langas („Paslagų…“) | `services:service_create` | Gustas | Sukurti paslaugą |
| Paslaugų redagavimo langas | `services:service_edit` | Gustas | Redaguoti paslaugą |
| Sąskaitų sąrašo langas | `billing:invoice_list` | Martynas | Sąskaitų PA |
| Sąskaitos peržiūros langas | `billing:invoice_detail` | Martynas | Sąskaitų PA, Apmokėti |
| Sąskaitos kūrimo langas | `billing:invoice_create` | Martynas | Sukurti sąskaitą |
| Sąskaitos redagavimo langas | `billing:invoice_edit` | Martynas | Redaguoti sąskaitą |
| Sąskaitos apmokėjimo langas | `billing:invoice_pay` | Lukas | Apmokėti sąskaitą |

**Ne-UI sąsajos** (boundary klasės analizės diagramose): VIN išorinės sistemos sąsaja (Sukurti automobilį),
Stripe sąsaja (Redaguoti sąskaitą; trūksta „Apmokėti sąskaitą“ – P31), El. pašto sąsaja (Redaguoti užsakymą),
Laikmačio sąsaja (Prognozuoti dalies poreikį).

## Navigavimo plano ryšiai (iš modelio)

- **Prisijungimas:** Prisijungimo langas — Pagrindinis langas; Prisijungimo langas — Registracijos langas.
- **Pagrindinis langas —** Naudotojo peržiūros, Automobilių sąrašo, Vizitų sąrašo, Darbuotojų sąrašo, Užsakymų sąrašo,
  Dalių sąrašo, Paslaugų sąrašo, Sąskaitų sąrašo langai (meniu; rodyti tik rolėms su atitinkamu PA – `01_…`).
- **Paskyra:** Naudotojo peržiūros — Naudotojo redagavimo; Naudotojo peržiūros — Naudotojo šalinimo.
- **Automobiliai:** Automobilių sąrašo — Automobilio sukūrimo; Automobilių sąrašo — Automobilio peržiūros;
  Automobilio sukūrimo — Automobilio peržiūros.
- **Vizitai:** Vizitų sąrašo — Vizito sukūrimo; Vizitų sąrašo — Vizito peržiūros; Vizito sukūrimo — Vizito peržiūros;
  Vizito peržiūros — Vizito redagavimo.
- **Darbuotojai:** Darbuotojų sąrašo — Darbuotojo kūrimo; Darbuotojų sąrašo — Darbuotojo peržiūros;
  Darbuotojo kūrimo — Darbuotojo peržiūros; Darbuotojo peržiūros — Darbuotojo redagavimo.
- **Užsakymai:** Užsakymų sąrašo — Užsakymo kūrimo; Užsakymų sąrašo — Užsakymo peržiūros; Užsakymo kūrimo — Užsakymo peržiūros;
  Užsakymo peržiūros — Užsakymų redagavimo; Užsakymo peržiūros — Laisvų meistrų sąrašo.
- **Dalys:** Dalių sąrašo — Dalies įvedimo; Dalių sąrašo — Dalies peržiūros; Dalių sąrašo — Dalies redagavimo;
  Dalies įvedimo — Dalies peržiūros; Dalies peržiūros — Dalies redagavimo.
- **Paslaugos:** Paslaugų sąrašo — Paslaugų kūrimo; Paslaugų sąrašo — Paslaugos peržiūros; Paslaugų sąrašo — Paslaugų redagavimo;
  Paslaugų redagavimo — Paslaugos peržiūros.
- **Sąskaitos:** Sąskaitų sąrašo — Sąskaitos kūrimo; Sąskaitų sąrašo — Sąskaitos peržiūros; Sąskaitos kūrimo — Sąskaitos peržiūros;
  Sąskaitos peržiūros — Sąskaitos redagavimo; Sąskaitos peržiūros — Sąskaitos apmokėjimo.

**Perėjimai, kurių plane nėra, bet reikia PA eigai** (P45) – leidžiami, pažymėti komentaru šablone:
Registracijos langas → Pagrindinis langas (P46), Vizito peržiūros langas → Užsakymo kūrimo langas (užsakymas iš vizito, P4),
Automobilio peržiūros langas → Vizito sukūrimo langas, Užsakymo peržiūros langas → Sąskaitos kūrimo langas (P32).

## Analizės klasės: valdikliai

| Valdiklis | Atsakingi | PA | Esybės |
|---|---|---|---|
| Prisijungimo valdiklis | Kristupas | Prisijungti | Naudotojas |
| Registracijos valdiklis | Martynas | Registruotis | Naudotojas |
| Naudotojų valdiklis | Lukas | Redaguoti / Šalinti paskyrą | Naudotojas |
| Vizitų valdiklis | Lukas | Vizitų PA | Vizitas |
| Automobilių valdiklis | Viltė | Automobilių PA | Automobilis (+ VIN sąsaja) |
| Sąskaitos valdiklis | Martynas, Lukas | Sąskaitų PA, Apmokėti | Sąskaita, Mokėjimas (+ Stripe sąsaja) |
| Prognozavimo valdiklis | Martynas | Prognozuoti | Dalis, Užsakymas, Dalies prognozė (+ Laikmačio sąsaja) |
| Užsakymų valdiklis | Kristupas, Gustas | Užsakymų PA, Priskirti meistrą | Užsakymas, Automobilis, Paslauga, Dalis, Meistras (+ El. pašto sąsaja) |
| Darbuotojų valdiklis | Kristupas | Darbuotojų PA | Naudotojas, Meistras |
| Paslaugų valdiklis | Gustas | Paslaugų PA | Paslauga |
| Dalių valdiklis | Viltė, Martynas | Dalių PA | Dalis |

Django atitikmuo: valdiklis = programėlės `views.py` + sudėtingesnė logika atskirame modulyje
(pvz. `apps/inventory/prognozavimas.py`, `apps/billing/stripe_client.py`).
