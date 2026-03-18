# SecurePay Frontend

This is the frontend of the SecurePay fraud detection system. It is a [Next.js](https://nextjs.org) (App Router) application built with Tailwind CSS and integrates with the backend and AI engine to provide real-time transaction monitoring.

## Features

- **Dashboard** – overview statistics, fraud trends, risk tier distribution, top risk factors and recent alerts
- **Transactions** – list, pagination, detail views and form to submit new transactions (scored by the AI engine)
- **Alerts** – live polling of suspicious activity with acknowledgement actions
- **Real-time operation** – no dummy data; the UI talks to the actual backend API
- **Charts** – visualizations powered by `recharts`
- **Data fetching** – caching & polling using `swr`


## Setup & Run

1. Copy `.env.example` to `.env.local` and set `NEXT_PUBLIC_API_URL` to the backend API URL (e.g. `http://localhost:8000`).
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Ensure the backend (`backend/app/main.py`) and AI engine (`ai-engine/main.py`) are running.
   Example commands:
   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   uvicorn ai-engine.main:app --reload --port 9000
   ```
5. Visit [http://localhost:3000](http://localhost:3000) to use the application.


## Environment

- `NEXT_PUBLIC_API_URL` – base URL of the backend service


## Development Notes

The frontend automatically polls `/alerts` every 5 seconds to surface new suspicious transaction warnings. All user actions (creating transactions, acknowledging alerts) perform real HTTP requests against the backend; there is no simulation.

Customize styles in `tailwind.config.js` or modify/add components under `app/components`.


## Deploy

You can build and deploy the frontend using your preferred provider (Vercel, Netlify, etc.). The `build` and `start` scripts are available in `package.json`.


Happy coding!

