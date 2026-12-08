# Nexus Resource Management API

Nexus is a resource and equipment booking system built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL**, accompanied by a **CustomTkinter** desktop admin dashboard and an experimental **Telegram bot prototype**.

## Overview

Nexus manages shared equipment and studio resources across three layers:

- **API & Validation (`app/api/`):** FastAPI routers for users, resources/categories, bookings, reviews, maintenance logs, and a Barcelona weather check, backed by Pydantic request schemas.
- **Business Logic (`app/services/`):** Booking time-slot conflict detection and Open-Meteo weather safety checks.
- **Persistence (`app/repositories/`):** SQLAlchemy ORM models (`User`, `Category`, `Resource`, `Booking`, `Review`, `Maintenance`) and PostgreSQL session management (`psycopg`).

### Clients

1. **Admin Dashboard (`admin_dashboard.py`):** A CustomTkinter desktop GUI for viewing active bookings and Barcelona weather, and creating, editing, or deleting users and resources via the API.
2. **Telegram Bot Prototype (`bot_handler.py`):** An experimental `pyTelegramBotAPI` client demonstrating remote category browsing and booking flows. **Prototype only — not production-ready** (see [Telegram Prototype & Security Limitations](#security-limitations)).

## Project Status

Nexus is a local portfolio and learning project developed to demonstrate a resource and equipment booking system using FastAPI, SQLAlchemy, PostgreSQL, and CustomTkinter.

- **Deployment:** Not currently deployed or publicly hosted. The application is intended to run locally.
- **Database:** A PostgreSQL database must be configured locally. Set the `DATABASE_URL` variable in your local `.env` file before starting the API.
- **Telegram integration:** Experimental prototype only. It is disabled by default and is not intended for production use. Secure Telegram account linking has not been implemented.

## Installation

1. Clone the repository and create a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create a local `.env` file from the template:

   ```bash
   cp .env.example .env
   ```

3. Fill in your environment variables in `.env` (never commit `.env` to Git):

   | Variable | Required | Description |
   | :--- | :--- | :--- |
   | `DATABASE_URL` | Yes | SQLAlchemy PostgreSQL URL (e.g. `postgresql+psycopg://USER:PASSWORD@HOST:5432/DB`) |
   | `ADMIN_API_KEY` | Yes | Shared secret sent in the `X-API-KEY` header (generate with `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`) |
   | `NEXUS_API_URL` | For clients | Base URL of the Nexus API (defaults to `http://127.0.0.1:8000`) |
   | `TELEGRAM_BOT_TOKEN` | For bot only | Bot token from Telegram `@BotFather` |
   | `ALLOW_INSECURE_TELEGRAM_LOGIN` | Optional | Defaults to `false`. Must be `true` to test the prototype's email-only login flow locally |

## Running Locally

### Backend API

```bash
uvicorn main:app --reload
```

- Health check: `GET http://127.0.0.1:8000/`
- Interactive API docs: `http://127.0.0.1:8000/docs`
- All resource routers (`/users`, `/resources`, `/bookings`, `/reviews`, `/maintenance`, `/weather`) require the `X-API-KEY` header matching `ADMIN_API_KEY`.

### Admin Dashboard

Ensure the API is running and `ADMIN_API_KEY` / `NEXUS_API_URL` are set in `.env`:

```bash
python admin_dashboard.py
```

### Telegram Bot (Prototype)

```bash
python bot_handler.py
```

## Running Tests

The test suite uses Python's standard-library `unittest` and FastAPI's `TestClient` with an isolated temporary SQLite database:

```bash
python -m unittest discover -s tests -v
```

## Security Limitations

- **Single shared API key:** All protected endpoints currently share a single `ADMIN_API_KEY` header check (`secrets.compare_digest`). There is no per-user authentication (JWT/sessions) or role-based access control (RBAC) enforcing `User.role` at the API layer.
- **Telegram bot is a prototype:** Secure Telegram account linking (e.g., OTP verification or admin-issued one-time invite tokens) is **not implemented**. Email-only login in `bot_handler.py` is **disabled by default** (`ALLOW_INSECURE_TELEGRAM_LOGIN=false`) because an email address alone is not proof of identity.
- **Admin Dashboard scope:** Because `admin_dashboard.py` reads `ADMIN_API_KEY` from the local environment, it is intended for trusted local/operator use rather than distribution to untrusted end-user machines.
