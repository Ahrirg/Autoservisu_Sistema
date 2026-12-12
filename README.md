# 🔧 AutoService Management System

A web app for running a car service centre: customers, vehicles, appointments,
repair orders, services, spare parts and invoices in one place.

Built as a team coursework project for the **Fundamentals of Information
Systems** module at **Kaunas University of Technology (KTU)**.

**Status:** in development (UI prototype screens are in place)

## Roles

- **Klientas** (customer): registers vehicles, books visits, sees and pays invoices
- **Vadybininkas** (service manager): manages visits, orders, services, parts, invoices and staff
- **Meistras** (mechanic): works on assigned orders and updates parts usage

## Tech stack

- Python 3.13, Django 6.1
- PostgreSQL in Docker (dev and prod), SQLite fallback for local runs without Docker
- Tailwind CSS v4 (via `django-tailwind`), Inter font (self-hosted)
- uv for dependencies, pytest, ruff and ty for checks
- Docker Compose, gunicorn + whitenoise in production

## Project structure

```text
autoservisu_sistema/   Django project settings and root URLs
apps/                  Django apps: accounts, billing, inventory, main, orders, services, vehicles
templates/             All HTML templates (base, partials, one folder per app)
theme/                 Tailwind styles (src/styles.css), fonts and static JS
```

## Run with Docker

### Dev (PostgreSQL + demo data)

```bash
docker compose up --build
```

Starts three containers:

- `db` – PostgreSQL 17 (data in the `pgdata` volume, reachable from the host at `localhost:5433`, user/password/db `autoservice`)
- `web` – Django `runserver` with auto-reload; on start it waits for the database, runs `migrate` and `seed_demo`
- `css` – Tailwind watcher that rebuilds `theme/static/css/dist/styles.css`

Open http://localhost:8000/ (demo users below, password `pass`). The source folder is mounted, so code and
template changes apply without rebuilding. The first CSS build takes a minute – refresh the page if it loads unstyled.

Useful commands:

```bash
docker compose exec web python manage.py createsuperuser
docker compose exec web pytest
docker compose down -v          # stop and wipe the database
```

A `laikmatis` container runs the weekly part demand forecast
(`python manage.py prognozuoti_dalis --laikmatis`). To run it once by hand:
`docker compose exec web python manage.py prognozuoti_dalis`.

> Migrations were regenerated (new `0001_initial` files). If you ran the project before,
> recreate the database: `docker compose down -v` (or delete `db.sqlite3`).

### Prod (server PostgreSQL)

```bash
cp .env.prod.example .env.prod   # fill in DJANGO_SECRET_KEY, hosts and DB_* credentials of the server database
docker compose -f docker-compose.prod.yml up -d --build
```

The image builds the CSS, runs `collectstatic` and serves the app with gunicorn (static files via whitenoise)
on port 8000 (`WEB_PORT` to change). On start it waits for the database and runs `migrate`.
`SEED_DEMO=1` fills demo data, `DJANGO_SUPERUSER_*` creates an admin user. If PostgreSQL runs on the same
server outside Docker, use `DB_HOST=host.docker.internal`. Put nginx/Caddy with HTTPS in front and set
`DJANGO_BEHIND_PROXY=True`.

## Setup without Docker

You need **Python 3.13+**, **[uv](https://docs.astral.sh/uv/)** and **Node.js** (for Tailwind).

```bash
git clone https://github.com/MartynasMatDev/Autoservisu_Sistema.git
cd Autoservisu_Sistema

uv sync
uv run python manage.py migrate
uv run python manage.py seed_demo
uv run python manage.py tailwind install
uv run python manage.py tailwind build
```

Run the app:

```bash
uv run python manage.py runserver
```

Then open http://127.0.0.1:8000/.

`seed_demo` creates sample data and demo users, all with password `pass`:
`user1`, `user2` (customers), `vadybininkas`, `meistras`, `meistras2`,
`meistras3`, `admin` (superuser).

## Before committing

Run all checks (pytest, ruff, ty):

```bash
./test.sh      # Linux / macOS
.\test.ps1     # Windows
```

Work on a separate branch and open a pull request into `master`.
