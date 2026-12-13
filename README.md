# Event Ticket Booking System

A full-stack event ticket booking app with a FastAPI backend, React and Tailwind frontend, and a persistent SQLite database. Users can find events, select seats, book tickets, and manage cancellations. Admins can manage events and inventory.

## Features

- JWT registration and login with role protected admin endpoints.
- Upcoming event listings with name, venue, category, date, and price filters.
- Admin event creation, editing, deletion, and seat inventory management.
- Seat selection with availability checked again on the server at booking time.
- Booking records with a price snapshot, booking time, ticket count, and status.
- Booking cancellation before the event starts, with seats returned to inventory.
- Shareable Community group plans for coordinating a booking with friends.
- Admin deletion of group plans while preserving booked tickets.
- Automated backend and frontend tests plus a GitHub Actions workflow.

## Technology

- **Backend:** Python 3.13, FastAPI, SQLAlchemy, SQLite, JWT
- **Frontend:** React 18, Vite, Tailwind CSS
- **Tests:** Pytest, pytest-cov, Vitest, React Testing Library

## Run locally

Use two terminals from the project root.

### Backend (Windows PowerShell)

```powershell
cd backend
Copy-Item .env.example .env
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; interactive API docs are at `http://localhost:8000/docs`.

### Frontend (Windows PowerShell)

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`.

On macOS or Linux, use `cp .env.example .env`, `python3 -m venv .venv`, and `source .venv/bin/activate` in the backend setup.

### Seeded local accounts

Running `python seed.py` creates these local demo accounts and sample events if they do not already exist:

- Admin: `admin@events.local` / `admin123`
- User: `user@events.local` / `user1234`

These demo credentials are for local development only. Do not use them for a deployed app. Admin registration is disabled by default; if enabled in `.env`, it requires the private `ADMIN_INVITE_CODE` value.

## Run tests

Run these from the project root in separate terminals.

```powershell
cd backend
python -m pytest -v --cov=app --cov-report=term-missing
```

```powershell
cd frontend
npm test
npm run build
```

See [the latest test report](docs/test-report.md) for the tested versions and results.

## Screenshots

### Login

![Login screen](docs/screenshots/login.png)

### Upcoming events

![Upcoming events dashboard](docs/screenshots/events-dashboard.png)

### Seat selection

![Seat selection](docs/screenshots/seat-selection.png)

### My bookings

![My bookings](docs/screenshots/my-bookings.png)

### Admin event management

![Admin event management](docs/screenshots/admin-event-modal.png)

### Add seats

![Admin add seats modal](docs/screenshots/add-seats-modal.png)

### Confirm cancellation

![Confirm booking cancellation](docs/screenshots/booking-cancel.png)

## My AI Usage

I used Google Gemini to help create the initial user interface and OpenAI Codex to make later project changes, debug issues, and review the implementation against the assessment requirements. I checked the generated changes in the code and ran the existing backend and frontend tests. For example, the test run exposed a concurrent seat assignment regression, which I fixed and rechecked.

AI tools helped me iterate on the interface and investigate implementation issues faster. I reviewed their suggestions and used test results to verify behavior instead of treating generated code as automatically correct.

The assessment asks for complete, unedited AI session exports or public share links in `prompts/`. Add the original sessions there before submission; summaries or reconstructed transcripts do not meet that requirement.

## Git history and TDD note

This project folder did not contain Git metadata when submission preparation began. Its new history therefore starts with the current project snapshot and cannot honestly show the original red-green-refactor sequence. I have not reconstructed historical commits. Future changes should add a failing regression test first, implement the fix, rerun the tests, and use descriptive commits with an AI co-author trailer when applicable.
