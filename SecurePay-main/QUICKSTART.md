# SecurePay - Quick Start Commands

## 🎯 One-Command Startup (Windows PowerShell)

```powershell
# Terminal 1: AI Engine
cd ai-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py

# Terminal 2: Backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3: Frontend
cd frontend
npm install
npm run dev
```

---

## 📍 Service Endpoints (Development)

| Service | URL | Port |
|---------|-----|------|
| Frontend | http://localhost:3000 | 3000 |
| Backend API | http://localhost:8000 | 8000 |
| Backend Docs | http://localhost:8000/docs | 8000 |
| AI Engine | http://localhost:8001 | 8001 |
| AI Docs | http://localhost:8001/docs | 8001 |

---

## ✅ Connection Test Commands

```bash
# Test AI Engine
curl http://localhost:8001/health

# Test Backend
curl http://localhost:8000/health

# Get Dashboard Data
curl http://localhost:8000/analytics/dashboard

# List Transactions
curl http://localhost:8000/transactions

# List Alerts
curl http://localhost:8000/alerts
```

---

## 🔧 Common Tasks

### View AI Engine Logs
```bash
# Check if models are loaded correctly
curl http://localhost:8001/metrics
```

### View Backend Logs
```bash
# Check recent requests
curl http://localhost:8000/admin/requests
```

### Reset Frontend Dev Server
```bash
# If stuck in build errors
cd frontend
npm run build  # Final build check
npm run dev    # Restart dev server
```

### Clear Browser Cache
```
Press Ctrl+Shift+Delete in any browser
```

---

## 🛠️ Database Commands (Backend)

```bash
# Initialize database
cd backend
alembic upgrade head

# Create migration for schema changes
alembic revision --autogenerate -m "description"

# Check database connection
psql -U postgres -c "SELECT count(*) FROM transactions;"
```

---

## 📊 Test Transaction Data

### Submit Test Transaction
```bash
curl -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test-txn-123",
    "user_id": "user-1",
    "amount": 100.50,
    "txn_type": "PAYMENT"
  }'
```

### Expected Response
```json
{
  "id": 1,
  "transaction_id": "test-txn-123",
  "user_id": "user-1",
  "amount": 100.50,
  "risk_score": 0.15,
  "risk_tier": "LOW",
  "is_fraud": false,
  "created_at": "2024-03-13T10:30:45"
}
```

---

## 🚨 If Something Breaks

1. **What to check first:**
   ```bash
   # Is the service running?
   curl http://localhost:8000/health  # Backend
   curl http://localhost:8001/health  # AI Engine
   
   # Any Python errors in terminal?
   # Check last 5 lines of service terminal for traceback
   ```

2. **Force restart all services:**
   - Kill all Python processes: `Ctrl+C` in each terminal
   - Wait 2 seconds
   - Run the startup commands again

3. **Clear Python cache:**
   ```bash
   # If module import errors persist
   cd backend
   rm -r __pycache__ .pytest_cache
   cd ../ai-engine
   rm -r __pycache__ .pytest_cache
   ```

4. **Rebuild frontend:**
   ```bash
   cd frontend
   rm -r .next node_modules
   npm install
   npm run dev
   ```

---

## 📋 Pre-Flight Checklist

Before declaring "fully working":

- [ ] Backend starts without errors
- [ ] AI Engine starts without errors  
- [ ] Frontend (npm run dev) compiles successfully
- [ ] http://localhost:3000 loads in browser
- [ ] Dashboard shows statistics (not loading forever)
- [ ] Can create transaction via form
- [ ] Can view transaction details
- [ ] Can see alerts list (auto-refreshes every 5s)
- [ ] Can acknowledge alerts
- [ ] No red errors in browser console

---

## 🎓 Architecture Verification

The three services should interact like this:

```
Frontend (3000)
    ↓ (HTTP API calls)
Backend (8000)
    ↓ (HTTP POST /predict)
AI Engine (8001)
    ↓ (Returns fraud score)
Backend (8000)
    ↓ (Stores result)
Database (PostgreSQL)
    ↓ (Query results)
Frontend (3000) ← Dashboard displays data
```

---

## 📞 Support

If services won't connect:

1. Check `.env` files match port numbers
2. Verify no other service is using the ports:
   ```bash
   netstat -ano | findstr :8000  # Windows - port 8000
   netstat -ano | findstr :3000  # Windows - port 3000
   ```
3. Restart your computer if ports seem stuck

---

**Quick Reference Card:** Print this document and keep it next to your workstation! 🖨️
