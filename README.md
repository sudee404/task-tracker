# Task Tracker


A lightweight task tracking web app built with Django. It supports adding, editing, assigning, and completing tasks with optional features like search/filters, due dates, and priority levels. The project includes a management command to generate realistic test data.

---

## 🔧 Features

- **Task Management**
  - Create tasks (title, description)
  - Edit tasks
  - Mark tasks complete or incomplete (with a confirmation step)
- **Assignment**
  - Assign tasks to team members (uses Django's built-in `User` model)
- **Task List & Filters**
  - Dashboard with stats (total, pending, in-progress, completed)
  - Search by title/description
  - Filters for status and priority
  - Card and table views
- **Optional / Bonus features implemented**
  - Due dates
  - Priority levels (Low / Medium / High)
  - Simple user registration (signup) and login
  - Management command `generate_test_data` to seed users & tasks

---

## 🧭 Quick start (local)

1. Clone the repo and enter the project directory:

   ```bash
   git clone https://github.com/sudee404/task-tracker
   cd task-tracker
   ```

2. Create and activate a Python virtual environment (recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Apply migrations:

   ```bash
   python manage.py migrate
   ```

5. Create a superuser (recommended):

   ```bash
   python manage.py createsuperuser
   ```

6. (Optional) Generate fake users & tasks for demo/testing:

   ```bash
   python manage.py generate_test_data --users 5 --tasks 20 --no-superuser --clear --clear-users --password MySecurePass123
   ```

   Notes:
   - `--clear` will delete existing tasks before generating new ones.
   - `--clear-users` will delete previously generated fake users.
   - The command outputs a summary including user/task distributions and suggested login credentials.

7. Run the development server:

   ```bash
   python manage.py runserver
   ```

8. Open http://127.0.0.1:8000/ in your browser.

---

## 🧩 Project structure (high level)

- `tasks/` — Task app (models, views, forms, templates, management command to generate test data)
- `index/` — Home, login, registration
- `core/` — Django project settings & configuration
- `requirements.txt` — Python dependencies

---

## 🔐 Default credentials & test accounts

- Create your own superuser with `createsuperuser`.
- The `generate_test_data` command creates regular users (password set with `--password`).

---

## ✅ Notes & Implementation Details

- Tasks use UUID primary keys and include `status`, `priority`, `due_date`, `assigned_to`, `created_by`, and timestamp fields.
- The app uses `django-crispy-forms` with Bootstrap 5 for nicer forms and layout.
- The management command (`tasks/management/commands/generate_test_data.py`) uses Faker to create realistic-looking tasks and users.

---
