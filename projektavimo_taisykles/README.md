# Projektavimo taisyklės (LLM ir programuotojams)

Šis aplankas yra **vienintelis šaltinis**, kurį reikia skaityti prieš rašant ar keičiant kodą
Autoserviso valdymo sistemoje. Jis aprašo, ką komanda suprojektavo MagicDraw
(`projektavimo_failai/` diagramos ir `DB/script.ddl`). Programuojant **negalima išeiti už šių ribų**.

Modulis: *Informacinių sistemų pagrindai* (KTU). Komanda ir spalvos diagramose:
Martynas Matutis (žalia), Viltė Gluoksnytė (violetinė), Kristupas Paulauskas (geltona),
Lukas Dargevičius (rožinė), Gustas Šadbaras (žydra).

## Failai

| Failas | Kas jame |
|---|---|
| `01_aktoriai_ir_teises.md` | Aktoriai, jų paveldėjimas ir **teisių matrica** (kas ką gali daryti) |
| `02_panaudojimo_atvejai.md` | Visi 27 panaudojimo atvejai (PA) su žingsniais, alternatyvomis, langais, esybėmis |
| `03_duomenu_modelis.md` | Esybės, atributai, tipai, privalomumas, numatytosios reikšmės, ryšiai ir kardinalumai |
| `04_langai_ir_navigacija.md` | Visi langai (boundary), navigacijos planas, analizės klasės (langas → valdiklis → esybė) |
| `05_funkcijos_ir_duomenu_srautai.md` | Funkcijų hierarchija ir duomenų srautų diagramos (DSD), išorinės sistemos |
| `06_projekto_priestaravimai.md` | Vietos, kur pačios diagramos viena kitai prieštarauja, ir kaip elgtis |
| `PROTOTIPO_PAZEIDIMAI.md` | Esamo front-end prototipo nukrypimai nuo projekto (ką taisyti) |

## Auksinės taisyklės

1. **Nekurk funkcijų, kurių nėra projekte.** Kiekvienas mygtukas, URL, view, forma, modelio laukas
   ar šoninis efektas turi atsekti į konkretų PA (`02_...`), esybės atributą (`03_...`) arba langą (`04_...`).
   Jei negali nurodyti šaltinio – nedaryk. Pavyzdžiai, ko **nėra** projekte: PDF sąskaitos,
   slaptažodžio atkūrimas, el. pašto patvirtinimas registruojantis, vizito atšaukimo mygtukas,
   paslaugos/automobilio/dalies šalinimas, automobilio redagavimas, užsakymas iš tiekėjo,
   rankinis „Informuoti klientą“ mygtukas, administratoriaus rolė.
2. **Laikykis teisių matricos.** Rolė gali matyti/naudoti tik tuos PA, kurie jai priskirti
   (`01_aktoriai_ir_teises.md`). Nepridėk teisių „dėl patogumo“ ir neatimk suprojektuotų.
3. **Duomenų modelis = esybių klasių diagrama + DDL.** Nekeisk atributų pavadinimų prasmės,
   neišmesk suprojektuotų laukų, nepridėk naujų laukų/lentelių be komandos sprendimo.
   Privalomumas (NOT NULL / CHECK) ir numatytosios reikšmės turi sutapti.
4. **Sekų diagramų eiga yra privaloma.** Validacijos, alternatyvūs scenarijai (klaidos pranešimai)
   ir po veiksmo rodomas langas turi atitikti `02_...` aprašą (pvz. po sėkmingo kūrimo rodomas
   *peržiūros langas*, ne sąrašas).
5. **Navigacija – pagal navigavimo planą.** Langų sąrašas ir perėjimai `04_...`.
6. **Išorinės sistemos tik ten, kur suprojektuota:** VIN išorinė sistema (automobilio kūrimas),
   Stripe (sąskaitos apmokėjimas ir redagavimas), El. pašto serveris (užsakymo redagavimas),
   Laikmatis (savaitinis dalių poreikio prognozavimas).
7. **Jei projekte prieštaravimas ar spraga** – nespręsk savavališkai. Žiūrėk `06_...`; jei ten nėra
   sprendimo, palik `# TODO(projektas): ...` komentarą ir paklausk komandos.
8. Kalba: domeno pavadinimai lietuviški be diakritikų kode (`Uzsakymas`, `bendra_kaina`),
   UI tekstai lietuviški su diakritikais.

## Techninis kontekstas (ne projekto dalis, bet galioja)

Django 6.1, Python 3.13, PostgreSQL (Docker; be Docker – SQLite), Tailwind + IBM Carbon, `uv`. Programėlės: `accounts`, `vehicles`,
`services`, `orders`, `inventory`, `billing`, `main`. Rolė nustatoma pagal prie `User` prijungtą
profilį (`Klientas` / `Vadybininkas` / `Meistras`), žr. `apps/main/roles.py`.
Paleidimas: `docker compose up --build` (dev), `docker compose -f docker-compose.prod.yml up -d --build` (prod).
Prieš commit: `./test.sh` arba `.\test.ps1`.
