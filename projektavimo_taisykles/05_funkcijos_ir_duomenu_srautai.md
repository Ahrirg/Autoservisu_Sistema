# 05. Funkcijų hierarchija ir duomenų srautai

Šaltiniai: modelio „Funkcijų hierarchija“ (paketas „1 …“) ir duomenų srautų diagramos (paketas „4 Duomenų srautai“):
5 asmeninės (Martyno, Kristupo, Luko, Viltės, Gusto) ir 4 posistemių (Vizitų ir IS naudotojo, Vadybininko,
Darbuotojo, Automatinių funkcijų ir kliento).

**Taisyklė:** tai **visas** sistemos funkcijų sąrašas. Funkcija, kurios čia nėra, nekuriama. Kode procesas skaito
ir rašo tik tas saugyklas (esybes), kurios nurodytos jo srautuose.

## Funkcijų hierarchija

**Autoserviso valdymo sistema**

| Grupė | Funkcija | Atsakingas | Atitinka PA |
|---|---|---|---|
| Naudotojų dalies valdymas | Registracija | Martynas | Registruotis |
| | Prisijungimas | Kristupas | Prisijungti |
| | Darbuotojo sukūrimas | Kristupas | Sukurti darbuotoją |
| | Paskyros redagavimas | Lukas | Redaguoti paskyrą |
| | Paskyros šalinimas | Lukas | Šalinti paskyrą |
| | Darbuotojo duomenų redagavimas | Kristupas | Redaguoti darbuotoją |
| | Darbuotojo duomenų peržiūra | Kristupas | Peržiūrėti darbuotoją |
| | El. laiškų siuntimas kliento informavimui | Viltė | (Redaguoti užsakymą dalis – P21, P39) |
| Darbų dalies valdymas | Vizito sukūrimas / redagavimas / peržiūra | Lukas | Sukurti / Redaguoti / Peržiūrėti vizitą |
| | Užsakymo sukūrimas | Kristupas | Sukurti užsakymą |
| | Užsakymo peržiūra / redagavimas | Gustas | Peržiūrėti / Redaguoti užsakymą |
| | Paslaugos sukūrimas / redagavimas / peržiūra | Gustas | Sukurti / Redaguoti / Peržiūrėti paslaugą |
| | Automatinis mechaniko priskyrimas užsakymui | Kristupas | Priskirti meistrą užsakymui |
| Automobilių ir inventoriaus dalies valdymas | Dalies įvedimas į dalių likučių sąrašą | Viltė | Įvesti dalį |
| | Dalies likučių peržiūra | Martynas | Peržiūrėti dalies likutį |
| | Dalies likučio redagavimas | Viltė | Redaguoti dalies likutį |
| | Dalies poreikio prognozavimas | Martynas | Prognozuoti dalies poreikį |
| | Automobilio sukūrimas / peržiūra | Viltė | Sukurti / Peržiūrėti automobilį |
| | Automobilio VIN patikrinimas išorinėje sistemoje | Gustas | (Sukurti automobilį dalis – P21) |
| Finansų dalies valdymas | Sąskaitos sukūrimas / peržiūra / redagavimas | Martynas | Sukurti / Peržiūrėti / Redaguoti sąskaitą |
| | Sąskaitos apmokėjimas | Lukas | Apmokėti sąskaitą |

## Duomenų srautai pagal funkcijas

Formatas: **skaito** (iš saugyklos / išorinio subjekto) · **rašo** (į saugyklą / išorinį subjektą). Duomenys – kabutėse.
Kur asmeninė ir posistemės DSD skiriasi – nurodyta.

### Martynas Matutis
| Funkcija | Skaito | Rašo / siunčia |
|---|---|---|
| Registracija | Vizitų naudotojas: „Naudotojo duomenys“ | Naudotojas: „Naudotojo duomenys“ (Klientas / Vadybininkas – P40) |
| Sąskaitos peržiūra | Sąskaita: „Sąskaitos duomenys“ | Vizitų naudotojas: „Sąskaitos duomenys“ |
| Sąskaitos sukūrimas | Vadybininkas: „Sąskaitos duomenys“ (+ Užsakymas – P32) | Sąskaita: „Sąskaitos duomenys“ |
| Sąskaitos redagavimas | Sąskaita: „Pradiniai sąskaitos duomenys“; Vadybininkas: „Nauji sąskaitos duomenys“ | Sąskaita: „Nauji sąskaitos duomenys“; Vadybininkas: pradiniai; **Stripe**: „Sąskaitos duomenys“ |
| Dalies likučių peržiūra | Dalis: „Dalies duomenys“ | Darbuotojas: „Dalies duomenys“ |
| Dalies poreikio prognozavimas | **Laikmatis**: „Paleidimo signalas“; Dalis: „Dalies likučio duomenys“; Užsakymas: „Užsakymų istorija“ | Dalis: „Prognozuojamas kiekis“; **Dalies prognozė**: „Dalies poreikio prognozė“ (asmeninėje DSD – tik Dalis, P35) |

### Kristupas Paulauskas
| Funkcija | Skaito | Rašo / siunčia |
|---|---|---|
| Prisijungimas | IS naudotojas: „Prisijungimo duomenys“; Naudotojas: „Naudotojo duomenys“ | IS naudotojas: „Prisijungimo rezultatas“ |
| Užsakymo sukūrimas | Vadybininkas: „Užsakymo duomenys“; Automobilis, Paslauga, Dalis (+ Vizitas – P4) | Užsakymas: „Užsakymo duomenys“; Vadybininkas: „Užsakymo duomenys“ |
| Automatinis mechaniko priskyrimas | Užsakymas: „Užsakymo duomenys“; Meistras: „Meistrų užimtumo duomenys“; Vadybininkas: „Pasirinktas meistras“ | Vadybininkas: „Siūlomas meistras“, „Laisvų meistrų sąrašas“, „Užsakymo duomenys“; Užsakymas: „Priskirto meistro duomenys“ |
| Darbuotojo sukūrimas | Vadybininkas: „Darbuotojo duomenys“ | Naudotojas: „Naudotojo duomenys“; Meistras: „Meistro duomenys“ (Vadybininkas – P34) |
| Darbuotojo duomenų redagavimas | Naudotojas, Meistras: pradiniai; Vadybininkas: „Nauji darbuotojo duomenys“ | Naudotojas, Meistras: nauji; Vadybininkas: „Pradiniai darbuotojo duomenys“ |
| Darbuotojo duomenų peržiūra | Vadybininkas: „Paieškos kriterijai“, „Pasirinktas darbuotojas“; Naudotojas, Meistras | Vadybininkas: „Darbuotojų sąrašas“, „Darbuotojo duomenys“ |

### Lukas Dargevičius
| Funkcija | Skaito | Rašo / siunčia |
|---|---|---|
| Paskyros redagavimas | Naudotojas: pradiniai; Vizitų naudotojas: „Nauji paskyros duomenys“ | Naudotojas: nauji; Vizitų naudotojas: pradiniai |
| Paskyros šalinimas | Vizitų naudotojas: „Paskyros duomenys“ | Naudotojas: „Paskyros duomenys“ (pašalinimas) |
| Vizito sukūrimas | Vizitų naudotojas: „Vizito duomenys“ (+ Automobilis – P55) | Vizitas: „Vizito duomenys“ |
| Vizito peržiūra | Vizitas: „Vizito duomenys“ | Vizitų naudotojas |
| Vizito redagavimas | Vizitas: pradiniai; Vizitų naudotojas: nauji | Vizitas: nauji; Vizitų naudotojas: pradiniai |
| Sąskaitos apmokėjimas | Klientas: „Apmokėjimo duomenys“ | Sąskaita; **Mokėjimas** (asmeninėje DSD nėra – P37); **Stripe**: „Apmokėjimo duomenys“ |

### Viltė Gluoksnytė
| Funkcija | Skaito | Rašo / siunčia |
|---|---|---|
| Automobilio sukūrimas | Vizitų naudotojas: „Automobilio duomenys“, „VIN“; **VIN išorinė sistema**: „Automobilio duomenys“ (asmeninėje DSD nėra – P38) | Automobilis; VIN išorinė sistema: „VIN“ |
| Automobilio peržiūra | Automobilis: „Automobilio duomenys“ | IS naudotojas |
| Dalies įvedimas | Vadybininkas: „Dalies duomenys“ | Dalis |
| Dalies likučio redagavimas | Dalis: pradiniai; Darbuotojas: „Nauji dalies duomenys“ | Dalis: nauji; Darbuotojas: pradiniai |
| El. laiškų siuntimas kliento informavimui | Užsakymas (asociacija be srauto – P39) | **El. pašto serveris**: „Pranešimo laiškas“ |

### Gustas Šadbaras
| Funkcija | Skaito | Rašo / siunčia |
|---|---|---|
| Paslaugos sukūrimas | Vadybininkas: „Paslaugos duomenys“ | Paslauga |
| Paslaugos redagavimas | Paslauga: pradiniai; Vadybininkas: nauji | Paslauga: nauji; Vadybininkas: pradiniai |
| Paslaugos peržiūra | Paslauga | Vadybininkas |
| Užsakymo peržiūra | Užsakymas: „Užsakymo duomenys“ | Darbuotojas |
| Užsakymo redagavimas | Užsakymas: pradiniai; Darbuotojas: „Nauji užsakymo duomenys“ | Užsakymas: nauji; Darbuotojas: pradiniai; **El. pašto serveris**: „Pranešimo laiškas“ (tik posistemės DSD – P39) |
| Automobilio VIN patikrinimas | – (DSD procese „Automobilio sukūrimas“) | – |

## Išorinių sistemų integracijos (vienintelės leidžiamos)

| Sistema | Kada kviečiama | Ką siunčia / gauna | Atsakingas | Kodas |
|---|---|---|---|---|
| VIN išorinė sistema | „Sukurti automobilį“ pateikus formą | VIN → automobilio duomenys arba klaida | Viltė + Gustas | `apps/vehicles/vin_client.py` (NHTSA vPIC, `VIN_SISTEMOS_URL`) |
| Stripe | „Apmokėti sąskaitą“ (lėšų nurašymas), „Redaguoti sąskaitą“ (sumos atnaujinimas) | mokėjimo duomenys → patvirtinimas / klaida | Lukas, Martynas | `apps/billing/stripe_client.py` |
| El. pašto serveris | „Redaguoti užsakymą“ po sėkmingo išsaugojimo | pranešimo laiškas automobilio savininkui | Gustas + Viltė | `apps/orders/notifications.py` (`informuoti_klienta`); SMTP per `EMAIL_HOST` |
| Laikmatis | kas valandą (sprendimas 2026-12-13; MagicDraw dar „kas savaitę“) | paleidimo signalas prognozavimui | Martynas | `manage.py prognozuoti_dalis --laikmatis` (compose `laikmatis`) |

Integracijas kapsuliuoti atskiruose moduliuose, kad testuose jas būtų galima pakeisti netikromis (mock).
