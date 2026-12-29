# AI Company Operator

A team of AI agents that runs the support and engineering loop of a demo online shop,
with a human approving anything that matters. All shop data is simulated.

## Flow
1. A complaint arrives. The **Manager** routes it and **Support** drafts a reply.
2. For a bug, the **Engineer** writes a fix, tests it in a locked-down Docker sandbox and opens a pull request.
3. The **Reviewer** checks the change and Telegram sends a notification.
4. A human approves with a password. The deploy script pulls, health-checks and rolls back on failure.
5. The fix is saved as incident memory and cited the next time.
6. The **Growth** agent proposes experiments from shop metrics. A human decides.

## Safety
- Agents cannot merge. Only the approval endpoint can.
- The sandbox has no network and never receives `.env`.
- Emails and phone numbers in complaints are masked before they reach the model.
- Daily run cap and pause switch (`MAX_AGENT_RUNS_PER_DAY`, `AGENTS_PAUSED`).

## Stack
FastAPI, PostgreSQL, Gemini API, Next.js, Docker, GitHub API, Telegram.

## Setup
Copy `.env.example` to `.env` and fill it in. Add `API_URL=http://127.0.0.1:8001`,
and put the same line in `dashboard/.env.local`.

    cd backend
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python -m app.init_db
    uvicorn app.main:app --reload --port 8001

    cd dashboard
    npm install
    npm run dev

    docker build -t aco-sandbox sandbox

After approving a fix, run `python -m app.deploy` from `backend`.

## Tests
- `python -m pytest` (from `backend`): uses saved model answers, no Gemini quota.
- `python -m app.evals`: live routing check, one Gemini call per case.

## Limits
Local demo, not production. The Engineer can edit one file (`shop.py`).
