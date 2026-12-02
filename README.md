# Videoflix Backend

Videoflix is a Django REST API for a video streaming platform with registration,
email activation, login, password resets, and HLS video streaming.

## Requirements

- Git: [macOS](https://git-scm.com/downloads/mac) / [Windows](https://git-scm.com/downloads/win).
- Docker Desktop: [macOS](https://docs.docker.com/desktop/setup/install/mac-install/) / [Windows](https://docs.docker.com/desktop/setup/install/windows-install/).
- SMTP credentials for registration and password reset emails.

Install and open Docker Desktop before continuing. On Windows, complete its
WSL 2 setup and use Linux containers.

Docker installs Python, all Python dependencies, and FFmpeg automatically. It
also starts PostgreSQL, Redis, Django, and the video conversion worker, applies
migrations, and creates the admin account.

## macOS setup

### 1. Download the project

Open Terminal:

```bash
git clone https://github.com/FranziskaKalloch/Videoflix.git
cd Videoflix
```

### 2. Configure the environment

```bash
cp -n .env.example .env
docker run --rm python:3.12-alpine python -c "import secrets; print(secrets.token_urlsafe(64))"
nano .env
```

Copy the generated key into `SECRET_KEY` and replace the placeholders as
explained under **Environment settings** below. Save with `Ctrl+O`, press Enter,
and exit with `Ctrl+X`.

### 3. Start the project

```bash
docker compose up --build -d
```

The first build and initialization can take several minutes. Then open
[Django Admin](http://127.0.0.1:8000/admin/) and sign in with
`DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` from `.env`.

## Windows setup

### 1. Download the project (Windows)

Open PowerShell:

```powershell
git -c core.autocrlf=false clone https://github.com/FranziskaKalloch/Videoflix.git
cd Videoflix
```

This preserves the Linux startup script's line endings.

### 2. Configure the environment (Windows)

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker run --rm python:3.12-alpine python -c "import secrets; print(secrets.token_urlsafe(64))"
notepad .env
```

Copy the generated key into `SECRET_KEY` and replace the placeholders as
explained below. Save the file as `.env`, not `.env.txt`.

### 3. Start the project (Windows)

```powershell
docker compose up --build -d
```

The first build and initialization can take several minutes. Then open
[Django Admin](http://127.0.0.1:8000/admin/) and sign in with
`DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` from `.env`.

## Environment settings

Before starting, replace these values in `.env`:

| Setting | Value |
| --- | --- |
| `SECRET_KEY` | The generated key. |
| `DJANGO_SUPERUSER_USERNAME` | Your chosen admin username. |
| `DJANGO_SUPERUSER_EMAIL` | Your admin email address, used for login. |
| `DJANGO_SUPERUSER_PASSWORD` | Your chosen admin password. |
| `DB_NAME` | Your database name, for example `videoflix_db`. |
| `DB_USER` | Your database username, for example `videoflix_user`. |
| `DB_PASSWORD` | Your chosen database password. |
| `EMAIL_HOST`, `EMAIL_PORT` | Your SMTP provider's server and port. |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Your SMTP credentials. |
| `EMAIL_USE_TLS`, `EMAIL_USE_SSL` | Your provider's settings; enable only one. Usually TLS with port `587`, or SSL with port `465`. |
| `DEFAULT_FROM_EMAIL` | A sender address accepted by your SMTP provider. |

Keep the remaining template values, including `DB_HOST=db` and
`REDIS_HOST=redis`. Keep `.env` private.

## Start the frontend

1. Download the separate [Videoflix Frontend](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix).
2. Open its folder in VS Code and install the **Live Server** extension.
3. Right-click `index.html` and select **Open with Live Server**. Use
   `http://127.0.0.1:5500`; the API base URL in `shared/js/config.js` must be
   `http://127.0.0.1:8000/api/`.
4. Register, activate your account using the email link, and log in.

To add videos, open **Video app → Videos → Add** in Django Admin, fill in the
fields, upload a video, and save. Conversion runs automatically and can take
several minutes.

## Stop and restart

Run these commands in the backend folder on either operating system.

Stop:

```bash
docker compose down
```

Start again with Docker Desktop running:

```bash
docker compose up -d
```
