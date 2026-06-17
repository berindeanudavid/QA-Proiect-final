# Users REST API

Proiect demonstrativ Python 3.11+ cu o aplicatie REST API mica pentru gestionarea utilizatorilor. Aplicatia foloseste FastAPI, Pydantic pentru validarea requesturilor si response-urilor, SQLAlchemy si SQLite pentru persistenta datelor.

## Cerinte necesare

- Python 3.11 sau mai nou
- pip

## Creare virtual environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Instalare dependente

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Pornire aplicatie

```bash
uvicorn app.main:app --reload
```

Aplicatia va fi disponibila la `http://127.0.0.1:8000`.

## Rulare teste

Toate testele:

```bash
pytest
```

Doar testele pozitive:

```bash
pytest tests/test_users_positive.py
```

Doar testele negative:

```bash
pytest tests/test_users_negative.py
```

Doar testul de integrare:

```bash
pytest tests/test_users_integration.py
```

## Exemple curl

POST `/users`:

```bash
curl -i -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Ada Lovelace","email":"ada@example.com"}'
```

GET `/users/{id}`:

```bash
curl -i http://127.0.0.1:8000/users/1
```

PUT `/users/{id}`:

```bash
curl -i -X PUT http://127.0.0.1:8000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Ada Byron","email":"ada.byron@example.com"}'
```

DELETE `/users/{id}`:

```bash
curl -i -X DELETE http://127.0.0.1:8000/users/1
```

## Structura proiectului

```text
project/
  app/
    __init__.py
    database.py
    main.py
    models.py
    schemas.py
  schemas/
    user_response_schema.json
  tests/
    conftest.py
    test_users_positive.py
    test_users_negative.py
    test_users_integration.py
  .gitignore
  README.md
  requirements.txt
```

## Endpointuri

- `POST /users` creeaza un user si returneaza `201`.
- `GET /users/{id}` returneaza un user existent si `200`.
- `PUT /users/{id}` actualizeaza un user existent si returneaza `200`.
- `DELETE /users/{id}` sterge un user existent si returneaza `204`.

Emailul este unic. Pentru user inexistent se returneaza `404`, pentru date invalide `422`, iar pentru email duplicat `409`.

## Note despre teste

Testele folosesc `pytest` si `httpx.AsyncClient` cu aplicatia FastAPI reala, prin `ASGITransport`. Fiecare test primeste o baza SQLite temporara separata, astfel incat datele create intr-un test nu influenteaza alte teste.
