# Projektavimo taisyklės (LLM ir programuotojams)

Šis aplankas – **vienintelis šaltinis**, kurį reikia perskaityti prieš rašant ar keičiant kodą
Autoserviso valdymo sistemoje. Jame aprašyta, ką komanda suprojektavo MagicDraw'e, ir **programuojant
negalima išeiti už šių ribų**.

Modulis: *Informacinių sistemų pagrindai* (KTU).
Projekto modelis: `projektavimo_failai/KMEM 01_Autoservisų sistema.mdzip` (tikslus šaltinis; PNG paveikslėliai gali būti pasenę).

## Komanda ir atsakomybės

Kiekvienas narys diagramose žymimas savo spalva. Kodą rašo ir už jį atsako tas, kieno PA.

| Narys | Spalva | Panaudojimo atvejai | Esybės | Kode (programėlės / failai) |
|---|---|---|---|---|
| **Martynas Matutis** | žalia | Registruotis; Peržiūrėti / Sukurti / Redaguoti sąskaitą; Peržiūrėti dalies likutį; Prognozuoti dalies poreikį | Klientas, Sąskaita, Dalies prognozė | `accounts` (registracija), `billing` (išskyrus apmokėjimą), `inventory` (sąrašas, peržiūra, prognozavimas) |
| **Kristupas Paulauskas** | geltona | Prisijungti; Sukurti užsakymą; Priskirti meistrą užsakymui; Sukurti / Redaguoti / Peržiūrėti darbuotoją | Naudotojas, Meistras | `accounts` (prisijungimas, darbuotojai), `orders` (kūrimas, priskyrimas) |
| **Lukas Dargevičius** | rožinė | Redaguoti / Šalinti paskyrą; Sukurti / Peržiūrėti / Redaguoti vizitą; Apmokėti sąskaitą | Vadybininkas, Vizitas, Mokėjimas | `accounts` (paskyra), `vehicles` (vizitai), `billing` (apmokėjimas, Stripe) |
| **Viltė Gluoksnytė** | violetinė | Peržiūrėti / Sukurti automobilį; Įvesti dalį; Redaguoti dalies likutį (+ el. laiškų siuntimas) | Automobilis, Dalis | `vehicles` (automobiliai), `inventory` (įvedimas, redagavimas) |
| **Gustas Šadbaras** | žydra | Sukurti / Redaguoti / Peržiūrėti paslaugą; Peržiūrėti / Redaguoti užsakymą (+ VIN patikrinimas) | Paslauga, Užsakymas | `services`, `orders` (peržiūra, redagavimas, el. laiškas) |

Bendri: navigavimo planas, pagrindinis langas, `main` programėlė, nustatymai, Docker.

## Failai

| Failas | Kas jame | Kada skaityti |
|---|---|---|
| `01_aktoriai_ir_teises.md` | Rolės, aktorių hierarchija, **teisių matrica**, meniu | prieš kuriant view / mygtuką |
| `02_panaudojimo_atvejai.md` | Visi 27 PA **pagal narius**: eiga, alternatyvos, langai, valdikliai, esybės, srautai, kodo būsena | prieš įgyvendinant bet kurį PA |
| `03_duomenu_modelis.md` | Esybės, atributai, privalomumas, ryšiai, Django atitikmenys | prieš keičiant modelius |
| `04_langai_ir_navigacija.md` | Langai → URL, navigavimo plano ryšiai, valdikliai | prieš kuriant puslapį / nuorodą |
| `05_funkcijos_ir_duomenu_srautai.md` | Funkcijų hierarchija, ką kiekviena funkcija skaito / rašo, išorinės sistemos | prieš rašant verslo logiką |
| `06_projekto_priestaravimai.md` | **Auditas**: diagramų klaidos ir prieštaravimai **pagal narius** – ką taisyti MagicDraw'e ir kaip elgtis kode | kai diagrama atrodo nelogiška |
| `PROTOTIPO_PAZEIDIMAI.md` | Kodo nukrypimai nuo projekto **pagal narius** ir jų būsena | prieš pradedant savo dalį |

## Auksinės taisyklės

1. **Nekurk funkcijų, kurių nėra projekte.** Kiekvienas mygtukas, URL, view, forma, modelio laukas ar šalutinis
   efektas turi atsekti į PA (`02_…`), esybės atributą (`03_…`), langą (`04_…`) arba funkciją (`05_…`).
   Pavyzdžiai, ko **nėra**: PDF sąskaitos, slaptažodžio atkūrimas, el. pašto patvirtinimas registruojantis, vizito
   atšaukimas, paslaugos / automobilio / dalies šalinimas, automobilio redagavimas, užsakymas iš tiekėjo, rankinis
   „Informuoti klientą“, administratoriaus rolė.
2. **Laikykis teisių matricos** (`01_…`). Nepridėk teisių „dėl patogumo“ ir neatimk suprojektuotų.
3. **Duomenų modelis = esybių diagrama + DDL** (`03_…`). Nekeisk atributų prasmės, neišmesk laukų, nepridėk naujų
   be komandos sprendimo.
4. **Sekų diagramų eiga privaloma** (`02_…`): validacija, alternatyvūs scenarijai (klaidos pranešimai), langas pabaigoje
   (dažniausiai – **peržiūros langas**, ne sąrašas).
5. **Navigacija – pagal navigavimo planą** (`04_…`).
6. **Išorinės sistemos tik ten, kur suprojektuota:** VIN (automobilio kūrimas), Stripe (sąskaitos apmokėjimas ir
   redagavimas), El. pašto serveris (užsakymo redagavimas), Laikmatis (savaitinis prognozavimas).
7. **Neliesk kitų narių PA**, nebent reikia, kad kodas veiktų po bendro modelio pakeitimo – tada minimaliai ir pažymėk.
8. **Jei diagrama klaidinga ar prieštaringa** – žiūrėk `06_…`. Jei sprendimo nėra, nespręsk savavališkai: palik
   `# TODO(projektas): Pn` ir paklausk atsakingo nario.
9. **Kalba:** domeno pavadinimai kode – lietuviški be diakritikų (`Uzsakymas`, `bendra_kaina`), UI tekstai – su diakritikais.

## Techninis kontekstas

Django 6.1, Python 3.13, PostgreSQL (Docker; be Docker – SQLite), Tailwind CSS v4 (`theme/static_src/src/styles.css`), `uv`.
Programėlės: `accounts`, `vehicles`, `services`, `orders`, `inventory`, `billing`, `main`. Rolė nustatoma pagal prie
`User` prijungtą profilį (`Klientas` / `Vadybininkas` / `Meistras`) – `apps/main/roles.py`.

Paleidimas: `docker compose up --build` (dev, su demo duomenimis), `docker compose -f docker-compose.prod.yml up -d --build` (prod).
Prieš commit: `./test.sh` arba `.\test.ps1`.
