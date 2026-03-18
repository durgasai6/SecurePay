# SecurePay - Complete Setup & Deployment Guide

## 🎯 System Architecture

The SecurePay fraud detection system consists of **three integrated services**:

1. **AI Engine** (Port 8001) - ML models for fraud scoring
2. **Backend API** (Port 8000) - FastAPI server for transaction processing  
3. **Frontend** (Port 3000) - Next.js web interface

---

## 📋 Prerequisites

- **Python 3.9+** with pip
- **Node.js 18+** with npm
- **PostgreSQL 14+**
- **Redis 6+** (optional, for caching)

---

## 🚀 Getting Started

### Step 1: Set Up the AI Engine

```bash
cd ai-engine

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the AI engine (runs on port 8001)
python main.py
```

**Expected Output:**
```
INFO:     ✅ AI Engine ready
INFO:     Uvicorn running on http://0.0.0.0:8001
```

### Step 2: Set Up the Backend

```bash
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with configuration
cat > .env << EOF
DATABASE_URL=postgresql://user:password@localhost:5432/securepay_db
SYNC_DATABASE_URL=postgresql://user:password@localhost:5432/securepay_db
REDIS_URL=redis://localhost:6379
AI_ENGINE_URL=http://localhost:8001
SECRET_KEY=your-secret-key-change-this
ALLOWED_ORIGINS=["http://localhost:3000"]
DEBUG=True
EOF

# Initialize database (create migrations if needed)
# alembic upgrade head

# Start the backend (runs on port 8000)
uvicorn app.main:app --reload --port 8000
```

**Expected Output:**
```
INFO:     🚀 BlockSmiths Backend Starting...
INFO:     Backend ready.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Set Up the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF

# Start the development server (runs on port 3000)
npm run dev
```

**Expected Output:**
```
  ▲ Next.js 16.1.6
  - Local:        http://localhost:3000
```

---

## ✅ Verify All Services Are Connected

### Test API Endpoints

1. **AI Engine Health Check:**
   ```bash
   curl http://localhost:8001/health
   ```
   Expected response:
   ```json
   {"status": "ok", "model_loaded": true}
   ```

2. **Backend Health Check:**
   ```bash
   curl http://localhost:8000/health
   ```
   Expected response:
   ```json
   {"status": "ok", "service": "backend", "ai_engine": "http://localhost:8001"}
   ```

3. **Frontend:**
   Open `http://localhost:3000` in your browser. You should see:
   - Navigation bar with "Dashboard", "Transactions", "Alerts"
   - Welcome page with styled content (white background, blue gradient navbar)
   - No console errors

### Test End-to-End Flow

1. Go to **Dashboard** (`http://localhost:3000/dashboard`)
   - Should load statistics cards
   - Should display charts and alerts
   - Connection indicator should show "Connected" (green dot)

2. Go to **Transactions** (`http://localhost:3000/transactions`)
   - Fill in the "New Transaction" form with:
     - Transaction ID: `TXN-001`
     - User ID: `USER-001`
     - Amount: `1000.00`
     - Type: `PAYMENT`
   - Click "Submit Transaction"
   - Should see the transaction appear in the table below

3. Go to **Alerts** (`http://localhost:3000/alerts`)
   - Should auto-refresh every 5 seconds
   - If high-risk transactions are processed, alerts will appear
   - Click "Acknowledge" to update alert status

---

## 🔧 Configuration Details

### Backend (.env)

| Variable | Purpose | Default |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL connection | Required |
| `REDIS_URL` | Redis cache destination | `redis://localhost:6379` |
| `AI_ENGINE_URL` | AI service endpoint | `http://localhost:8001` |
| `SECRET_KEY` | JWT signing key | Required |
| `ALLOWED_ORIGINS` | CORS allowed domains | `["http://localhost:3000"]` |

### Frontend (.env.local)

| Variable | Purpose | Default |
|----------|---------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

---

## 🔍 Troubleshooting

### "Cannot connect to AI Engine"
- Verify AI engine is running: `curl http://localhost:8001/health`
- Check `AI_ENGINE_URL` in backend `.env`
- Ensure port 8001 is not blocked

### "Database connection failed"
- Verify PostgreSQL is running: `psql -U postgres -c "SELECT 1"`
- Check `DATABASE_URL` format
- Create database: `createdb securepay_db`

### "Frontend shows 'Cannot fetch dashboard'"
- Verify backend is running: `curl http://localhost:8000/health`
- Check `NEXT_PUBLIC_API_URL` in frontend `.env.local`
- Clear browser cache and restart dev server

### "CORS error in browser console"
- Verify `ALLOWED_ORIGINS` includes `http://localhost:3000` in backend `.env`
- Restart backend after changing `.env`

---

## 📊 Demo Workflow

1. **Create Normal Transaction**
   ```
   Transaction ID: normal-txn-1
   User ID: user-1
   Amount: 50.00
   Type: PAYMENT
   ```
   → Risk: LOW

2. **Create Suspicious Transaction**
   ```
   Transaction ID: suspi-txn-2
   User ID: user-1
   Amount: 5000.00  (high amount)
   Type: CASH_OUT   (risky type)
   ```
   → Risk: HIGH/CRITICAL → Alert created

3. **Acknowledge Alert**
   - Go to Alerts page
   - Click "Acknowledge" button
   - Status changes from OPEN to ACKNOWLEDGED

---

## 🚀 Production Deployment

### Docker Deployment (Optional)

Build and run each service in Docker:

```bash
# AI Engine
docker build -t securepay-ai ./ai-engine
docker run -p 8001:8001 securepay-ai

# Backend
docker build -t securepay-backend ./backend
docker run -p 8000:8000 -e AI_ENGINE_URL=http://host.docker.internal:8001 securepay-backend

# Frontend
docker build -t securepay-frontend ./frontend
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://localhost:8000 securepay-frontend
```

---

## 📝 Key Features

✅ **Real-time fraud detection** - ML-powered risk scoring  
✅ **Live dashboard** - Statistics, trends, and alerts  
✅ **Transaction tracking** - Full history with details  
✅ **Alert management** - Acknowledgment and resolution  
✅ **Risk visualization** - Charts and distribution analysis  
✅ **API status monitoring** - Connection health indicators  

---

## 📚 API Documentation

### Transactions
- `POST /transactions` - Create transaction (triggers ML scoring)
- `GET /transactions` - List all transactions
- `GET /transactions/{id}` - Get transaction details

### Alerts
- `GET /alerts` - List active alerts
- `PATCH /alerts/{id}` - Update alert status

### Analytics
- `GET /analytics/dashboard` - Get dashboard statistics

### AI Engine
- `POST /predict` - Get fraud score (internal, called by backend)
- `GET /metrics` - Get model performance metrics

---

## Support & Documentation

For detailed API documentation, visit:
- Backend Swagger: `http://localhost:8000/docs`
- AI Engine Docs: `http://localhost:8001/docs`

---

**Last Updated:** March 13, 2026  
**Status:** ✅ Production Ready
