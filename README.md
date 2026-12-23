# 📝 Note Management System

A multi-user note management web app built with **FastAPI, SQLAlchemy and SQLite**. It has a REST API and HTML pages that work without JavaScript. It began as a command-line CRUD project and was built out to practise authentication and access control.

## 🚀 Features

- Register, log in and log out
- Create, view, edit and delete notes, and mark them done or open
- Server-rendered HTML pages using plain forms
- REST API with interactive documentation at `/docs`

## 🔒 Security

- Passwords hashed with Argon2
- JWT access tokens that expire after 30 minutes
- Logout revokes the token on the server
- Each user can access only their own notes (`403` otherwise)
- Input validation with Pydantic; unknown fields are rejected in note data
- Web pages keep the token in an `HttpOnly`, `SameSite=Strict` cookie and check the request origin (CSRF protection)
- Security headers, including a Content Security Policy (not applied to `/docs`)

## 🛠️ Technologies

Python 3.10+, FastAPI, Uvicorn, SQLAlchemy, SQLite, PyJWT, pwdlib (Argon2), Jinja2, HTML, CSS and pytest.

## 📂 Project Structure

```
├── app/
│   ├── main.py          # App setup and security headers
│   ├── database.py      # Database connection
│   ├── auth/            # Password hashing and JWT
│   ├── models/          # Database tables
│   ├── schemas/         # Input and output validation
│   ├── routers/         # auth, notes (API) and web (HTML pages)
│   ├── templates/       # HTML
│   └── static/          # CSS
├── tests/
└── requirements.txt
```

## ⚙️ Setup with [uv](https://docs.astral.sh/uv/)

```
git clone https://github.com/meherazhosensiam/Note-Management-System.git
cd Note-Management-System
uv venv
uv pip install -r requirements.txt
uv run python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the web app, or http://127.0.0.1:8000/docs for the API.

Set the `SECRET_KEY` environment variable (32 or more random characters) to keep users logged in across restarts. Set `DATABASE_URL` to change the database location (default: `sqlite:///./notes.db`).

## 🔗 API Endpoints

| **Method** | **Path** | **Purpose** |
| --- | --- | --- |
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get an access token |
| POST | `/auth/logout` | Revoke the token |
| POST | `/notes` | Create a note |
| GET | `/notes` | List your notes |
| GET | `/notes/{id}` | View a note |
| PUT | `/notes/{id}` | Replace a note |
| PATCH | `/notes/{id}` | Update part of a note |
| DELETE | `/notes/{id}` | Delete a note |

All `/notes` routes and `/auth/logout` need an `Authorization: Bearer <token>` header.

## 🧪 Tests

```
uv run python -m pytest
```

The tests cover CRUD, missing, invalid and expired tokens, access to another user's note, logout, output escaping and cross-origin form posts.

## ⚠️ Limitations

This is a learning project. It has no login rate limiting, refresh tokens or database migrations. Run it locally; public deployment would also need HTTPS and a `Secure` cookie.

## 👨‍💻 Author

**Meheraz Hossen Siyam**

- GitHub: [@meherazhosensiam](https://github.com/meherazhosensiam)
- Blog: [meherazhossensiyam.blogspot.com](https://meherazhossensiyam.blogspot.com/)

## 📄 License

[MIT](https://claude.ai/chat/LICENSE)
