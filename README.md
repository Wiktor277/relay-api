# Relay API

Proste REST API do obsługi zamówień zbudowane w FastAPI i Pydantic.

## Funkcje
- tworzenie zamówień z walidacją danych i liczeniem kwoty po stronie serwera
- filtrowanie zamówień po statusie
- kontrola zmian statusów (maszyna stanów)
- filtrowanie pól odpowiedzi przez `response_model`

## Uruchomienie lokalne

Wymagane: Python 3.13+ oraz [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run uvicorn relay.api:app --reload --app-dir src
