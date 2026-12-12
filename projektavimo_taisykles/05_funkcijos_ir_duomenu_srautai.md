# 05. Funkcijų hierarchija ir duomenų srautai

Šaltiniai: `funkciju_hierarchija.png`, `*_posisteme.png`, `*_duomenu_srautu_diagrama.png`.

## Funkcijų hierarchija (su atsakingu komandos nariu)

**Autoserviso valdymo sistema**

1. **Naudotojų dalies valdymas**
   - Registracija — Martynas
   - Prisijungimas — Kristupas
   - Darbuotojo sukūrimas — Kristupas
   - Paskyros redagavimas — Lukas
   - Paskyros šalinimas — Lukas
   - Darbuotojo duomenų redagavimas — Kristupas
   - Darbuotojo duomenų peržiūra — Kristupas
   - El. laiškų siuntimas kliento informavimui — Viltė
2. **Darbų dalies valdymas**
   - Vizito sukūrimas / redagavimas / peržiūra — Lukas
   - Užsakymo sukūrimas — Kristupas
   - Užsakymo peržiūra / redagavimas — Gustas
   - Paslaugos sukūrimas / redagavimas / peržiūra — Gustas
   - Automatinis mechaniko priskyrimas užsakymui — Kristupas
3. **Automobilių ir inventoriaus dalies valdymas**
   - Dalies įvedimas į dalių likučių sąrašą — Viltė
   - Dalies likučių peržiūra — Martynas
   - Dalies likučio redagavimas — Viltė
   - Dalies poreikio prognozavimas — Martynas
   - Automobilio sukūrimas / peržiūra — Viltė
   - Automobilio VIN patikrinimas išorinėje sistemoje — Gustas
4. **Finansų dalies valdymas**
   - Sąskaitos sukūrimas / peržiūra / redagavimas — Martynas
   - Sąskaitos apmokėjimas — Lukas

Tai yra **visas** sistemos funkcijų sąrašas. Funkcija, kurios čia nėra, nekuriama.

## Duomenų srautai (kas iš kur skaito / kur rašo)

Formatas: *išorinis subjektas* → **procesas** → duomenų saugykla (esybė).

### Vizitų ir IS naudotojo posistemė
- IS naudotojas —Prisijungimo duomenys→ **Prisijungimas** ↔ Naudotojas; —Prisijungimo rezultatas→ IS naudotojas.
- Automobilis —Automobilio duomenys→ **Automobilio peržiūra** → IS naudotojas.
- Vizitų naudotojas —Automobilio duomenys, VIN→ **Automobilio sukūrimas** ↔ Automobilis;
  **Automobilio sukūrimas** —VIN→ VIN išorinė sistema —Automobilio duomenys→ **Automobilio sukūrimas**.
- **Vizito sukūrimas** ↔ Vizitas (Vizito duomenys). **Vizito redagavimas**: pradiniai ← Vizitas, nauji → Vizitas.
  **Vizito peržiūra**: Vizitas → Vizitų naudotojas.
- **Paskyros redagavimas**: pradiniai ← Naudotojas, nauji → Naudotojas. **Paskyros šalinimas** ↔ Naudotojas.
- Vizitų naudotojas —Naudotojo duomenys→ **Registracija** → Naudotojas.
- Sąskaita —Sąskaitos duomenys→ **Sąskaitos peržiūra** → Vizitų naudotojas.

### Automatinių funkcijų ir kliento posistemė
- Klientas —Apmokėjimo duomenys→ **Sąskaitos apmokėjimas** ↔ Sąskaita; → Mokėjimas; —Apmokėjimo duomenys→ Stripe.
- Laikmatis —Paleidimo signalas→ **Dalies poreikio prognozavimas**;
  ← Dalis (Dalies likučio duomenys), ← Užsakymas (Užsakymų istorija, Prognozuojamas kiekis),
  → Dalies prognozė (Dalies poreikio prognozė), → Dalis.

### Vadybininko posistemė
- Vadybininkas —Sąskaitos duomenys→ **Sąskaitos sukūrimas** ↔ Sąskaita.
- **Sąskaitos redagavimas**: pradiniai ← Sąskaita → Vadybininkas; nauji Vadybininkas → Sąskaita ir → **Stripe**.
- **Užsakymo sukūrimas**: Vadybininkas ↔ (Užsakymo duomenys); ← Automobilis, ← Paslauga, ← Dalis; → Užsakymas.
- **Automatinis mechaniko priskyrimas**: ← Užsakymas (Užsakymo duomenys), ← Meistras (Meistrų užimtumo duomenys);
  → Vadybininkas: Siūlomas meistras, Laisvų meistrų sąrašas; Vadybininkas → Pasirinktas meistras;
  → Užsakymas (Priskirto meistro duomenys).
- **Darbuotojo sukūrimas**: Vadybininkas → Nauji darbuotojo duomenys; → Naudotojas, → Meistras.
- **Darbuotojo duomenų redagavimas**: pradiniai ← Naudotojas, Meistras; nauji → Naudotojas, Meistras.
- **Darbuotojo duomenų peržiūra**: Vadybininkas → Paieškos kriterijai, Pasirinktas darbuotojas;
  ← Naudotojas, Meistras; → Darbuotojų sąrašas, Darbuotojo duomenys.
- Vadybininkas —Dalies duomenys→ **Dalies įvedimas į dalių likučių sąrašą** ↔ Dalis.
- **Paslaugos peržiūra / redagavimas / sukūrimas** ↔ Paslauga.

### Darbuotojo posistemė
- Dalis —Dalies duomenys→ **Dalies likučių peržiūra** → Darbuotojas.
- **Dalies likučio redagavimas**: pradiniai ← Dalis, nauji → Dalis.
- Užsakymas → **Užsakymo peržiūra** → Darbuotojas.
- **Užsakymo redagavimas**: pradiniai ← Užsakymas, nauji → Užsakymas; —Pranešimo laiškas→ El. pašto serveris.
- Užsakymas → **El. laiškų siuntimas kliento informavimui** —Pranešimo laiškas→ El. pašto serveris.

## Išorinių sistemų integracijos (vienintelės leidžiamos)

| Sistema | Kada kviečiama | Ką siunčia / gauna |
|---|---|---|
| VIN išorinė sistema | PA9 pateikus automobilio formą | siunčia VIN, gauna automobilio duomenis arba klaidą |
| Stripe | PA11 (lėšų nurašymas), PA14 (sąskaitos duomenų atnaujinimas) | mokėjimo duomenys / patvirtinimas arba klaida |
| El. pašto serveris | PA26 po sėkmingos užsakymo redagavimo validacijos | pranešimo laiškas klientui (automobilio savininkui) |
| Laikmatis | kas savaitę | paleidimo signalas PA12 (Django: management command + cron / scheduler) |

Integracijas kapsuliuoti atskiruose moduliuose (pvz. `apps/vehicles/vin_client.py`, `apps/billing/stripe_client.py`,
`apps/orders/notifications.py`), kad juos būtų galima pakeisti netikrais (mock) testuose.
