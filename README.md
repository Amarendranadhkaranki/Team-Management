# Team Task Manager

A clean full-stack team collaboration app built with Django, HTML, CSS, and JavaScript.

## Features

- Email/password signup and secure session login
- Project creation with role-based team membership (Admin/Member)
- Task lifecycle management (To Do, In Progress, Done)
- Dashboard insights:
  - Total tasks
  - Tasks by status
  - Tasks per user
  - Overdue tasks
- REST-style JSON APIs for projects and tasks
- Railway-ready deployment configuration

## Tech Stack

- Backend: Python, Django
- Frontend: Django Templates, HTML, CSS, JavaScript-ready pages
- Database: SQLite (local), PostgreSQL (production via `DATABASE_URL`)
- Deployment: Railway + Gunicorn + WhiteNoise

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables (copy `.env.example`).
4. Run migrations:

```bash
python manage.py migrate
```

5. Create admin user:

```bash
python manage.py createsuperuser
```

6. Start dev server:

```bash
python manage.py runserver
```

## Main URLs

- `/signup/` - Register
- `/login/` - Login
- `/` - Dashboard
- `/projects/` - Project list
- `/admin/` - Django admin
- `/api/projects/` - Projects JSON API

## Railway Deployment Steps

1. Push this repository to GitHub.
2. In Railway, click **New Project** -> **Deploy from GitHub repo** -> select this repo.
3. Add a **PostgreSQL** service in the same Railway project.
4. Open your web service -> **Variables** and set:
   - `SECRET_KEY=<strong-random-secret>`
   - `DEBUG=False`
   - `ALLOWED_HOSTS=.up.railway.app`
   - `CSRF_TRUSTED_ORIGINS=https://<your-generated-domain>.up.railway.app`
   - `DATABASE_URL` (normally injected automatically by Railway after linking Postgres)
5. Open **Settings** -> **Networking** -> Generate public domain.
6. Redeploy. Startup command already runs:
   - `python manage.py migrate --noinput`
   - `python manage.py collectstatic --noinput`
   - `gunicorn config.wsgi --log-file -`
7. Visit your public Railway URL and verify:
   - Signup/Login works
   - Create project works
   - Create task works
   - Dashboard loads stats

## Evaluation Norms Mapping

- Publicly accessible app:
  - Railway public domain enabled in Networking.
- Backend and frontend connected:
  - Django serves templates and API from the same deployed app.
- Environment variables properly used:
  - `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`.

## Demo Video Script (2-5 mins)

1. Show signup/login.
2. Create a project and explain admin role.
3. Add member and assign tasks.
4. Update task statuses as member.
5. Show dashboard stats and overdue counts.
6. Show Railway live URL + GitHub repository.
