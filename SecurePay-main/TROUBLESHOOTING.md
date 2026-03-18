# 🚨 SecurePay Troubleshooting Guide

## Issue 1: "AI Engine is NOT running" after startup

### Symptoms
```
❌ AI Engine is NOT running
   Error: Connection refused
```

### Solutions

**Option A: Port 8001 is already in use**
```bash
# Windows - Find what's using port 8001
netstat -ano | findstr :8001

# If something is there, kill it
taskkill /PID <PID_NUMBER> /F

# Then start AI engine again
cd ai-engine
python main.py
```

**Option B: Models not loading**
- Check AI Engine console for error messages
- Verify `artifacts/` folder contains `autoencoder.pt`
- If missing, train the model:
  ```bash
  cd ai-engine
  python training/train.py
  ```

**Option C: Python environment issues**
```bash
cd ai-engine
# Delete old environment
rm -r venv

# Create fresh environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Reinstall
pip install -r requirements.txt

# Run
python main.py
```

---

## Issue 2: "Backend is NOT running"

### Symptoms
```
❌ Backend is NOT running
   Error: Connection refused / HTTP 500
```

### Solutions

**Option A: Database not configured**
```bash
cd backend

# Check .env file exists
cat .env

# If missing or incomplete:
cat > .env << EOF
DATABASE_URL=postgresql://user:password@localhost:5432/securepay_db
SYNC_DATABASE_URL=postgresql://user:password@localhost:5432/securepay_db
AI_ENGINE_URL=http://localhost:8001
SECRET_KEY=dev-secret-key
ALLOWED_ORIGINS=["http://localhost:3000"]
DEBUG=True
EOF

# Migrate database
alembic upgrade head

# Try again
uvicorn app.main:app --reload --port 8000
```

**Option B: PostgreSQL not running**
```bash
# Windows - Start PostgreSQL service
net start PostgreSQL-x64-14  # (version may differ)

# Or use pgAdmin GUI to start it

# Verify connection
psql -U postgres -c "SELECT 1"
```

**Option C: Port 8000 in use**
```bash
# Find process on port 8000
netstat -ano | findstr :8000

# Kill it
taskkill /PID <PID_NUMBER> /F

# Start backend again
uvicorn app.main:app --reload --port 8000
```

---

## Issue 3: Frontend shows "Cannot connect to API"

### Symptoms
- Dashboard shows loading forever
- Browser console shows 404/500 errors
- Red "Not Connected" indicator (if implemented)

### Solutions

**Option A: Backend not running**
```bash
# Verify backend is running
curl http://localhost:8000/health

# If not, start it in a terminal
cd backend
uvicorn app.main:app --reload --port 8000
```

**Option B: Wrong API URL in frontend**
```bash
# Check frontend/.env.local
cat .env.local

# Should contain:
# NEXT_PUBLIC_API_URL=http://localhost:8000

# If wrong, fix it and restart dev server
npm run dev
```

**Option C: CORS blocked**
- Check browser DevTools (F12) → Console tab
- Look for "Access to XMLHttpRequest blocked by CORS policy"
- Backend .env should have:
  ```
  ALLOWED_ORIGINS=["http://localhost:3000"]
  ```
- Restart backend after fixing

**Option D: Next.js cache issue**
```bash
cd frontend

# Clear Next.js cache
rm -r .next

# Restart dev server
npm run dev
```

---

## Issue 4: "Cannot submit transaction" or form won't work

### Symptoms
- Transaction form button does nothing
- No error message appears
- Or: "500 Internal Server Error"

### Solutions

**Option A: Backend not running**
```bash
# Verify backend is accessible
curl -X GET http://localhost:8000/transactions

# Should return JSON, not error
```

**Option B: Check transaction validation**
- Required fields:
  - `transaction_id` - Must be unique
  - `user_id` - Must be valid
  - `amount` - Must be > 0
  - `txn_type` - Choose from dropdown (PAYMENT, CARD_SWIPE, CASH_OUT, TRANSFER, etc.)

**Option C: AI Engine not available**
- Backend calls AI Engine to score transactions
- If AI Engine is down, backend returns 500
- Verify: `curl http://localhost:8001/health`

---

## Issue 5: "Frontend shows only loading spinners"

### Symptoms
- Dashboard loads but shows spinning wheels forever
- API responses never arrive

### Solutions

**Option A: API is slow**
- Wait 10-15 seconds (first load can be slow)
- Refresh browser (Ctrl+R)
- Check if backend has errors in its terminal

**Option B: Database query is hanging**
```bash
# In backend terminal, look for:
# - Traceback errors
# - "Timeout" messages
# - Check if database is responsive:

psql -U postgres -c "SELECT count(*) FROM transactions;"
```

**Option C: AI Engine is slow**
- First prediction calls can be slow (model loading)
- Wait longer
- Or: Create a simpler transaction to test speed

---

## Issue 6: "Alerts won't auto-refresh"

### Symptoms
- Alerts page doesn't update every 5 seconds
- Have to manually refresh to see new alerts

### Solutions

**Option A: SWR polling disabled**
- Check `app/alerts/page.tsx` contains:
  ```typescript
  const { data, mutate } = useSWR('/alerts', 
    () => getAlerts(),
    { revalidateInterval: 5000 }  // This line matters!
  );
  ```

**Option B: Backend not returning new alerts**
```bash
# Manually check:
curl http://localhost:8000/alerts

# Should return a list that updates when you create high-risk transactions
```

**Option C: Network tab shows repeated 304 errors**
- This is normal (Not Modified response)
- Means no new data since last check
- Not an error

---

## Issue 7: TypeScript/Build errors after changes

### Symptoms
```
error TS2304: Cannot find name 'X'
error at line Y
npm run build fails
```

### Solutions

**Option A: Unknown module**
```bash
cd frontend

# Reinstall all dependencies
rm -r node_modules
npm install

# Then rebuild
npm run build
```

**Option B: Type definition missing**
- Check that imports include `type` keyword for types:
  ```typescript
  import type { TransactionResponse } from '@/lib/api';
  // Not:
  import { TransactionResponse } from '@/lib/api';
  ```

**Option C: Clear TypeScript cache**
```bash
cd frontend
rm -r .next tsconfig.json.tmp
npm run build
```

---

## Issue 8: "Port already in use" errors

### Symptoms
```
Error: listen EADDRINUSE: address already in use :::3000
Error: listen EADDRINUSE: address already in use :::8000
```

### Solutions

```bash
# Windows - Kill process on specific port:
cls
netstat -ano | findstr :3000   # See what PID is using port 3000
taskkill /PID 12345 /F         # Kill that process (replace 12345)

# Then start service again
npm run dev  # Frontend
# OR
uvicorn app.main:app --reload --port 8000  # Backend
# OR
python main.py  # AI Engine
```

---

## Issue 9: "ImportError: No module named 'XXX'"

### Symptoms
```
ModuleNotFoundError: No module named 'fastapi'
ModuleNotFoundError: No module named 'sqlalchemy'
```

### Solutions

```bash
# Make sure you're in the right virtual environment:

# For AI Engine
cd ai-engine
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
python main.py

# For Backend  
cd backend
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

---

## Issue 10: Database migration errors

### Symptoms
```
ERROR [alembic] Error generating table metadata
ERROR [sqlalchemy] 'Transaction' object has no attribute 'id'
```

### Solutions

```bash
cd backend

# Check current migration status
alembic current

# Create new migration if models changed
alembic revision --autogenerate -m "Add new field"

# View pending migrations
alembic history

# Apply all pending migrations
alembic upgrade head

# Rollback last migration if something broke
alembic downgrade -1
```

---

## 🔧 Nuclear Option: Start from Zero

If nothing works, try complete reset:

```bash
# Kill all running processes
# Ctrl+C in each terminal

# Clear everything
cd frontend && rm -r node_modules .next .env.local && npm install
cd ../backend && rm -r venv && python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt
cd ../ai-engine && rm -r venv && python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt

# Start fresh
# Terminal 1: AI Engine
cd ai-engine && venv\Scripts\activate && python main.py

# Terminal 2: Backend
cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --port 8000

# Terminal 3: Frontend
cd frontend && npm run dev

# Verify health
python health_check.py
```

---

## 📊 Quick Verification Checklist

After troubleshooting, verify:

- [ ] `python health_check.py` returns all green ✅
- [ ] `http://localhost:3000` loads without errors
- [ ] Dashboard shows data (not loading forever)
- [ ] Can create transaction without errors  
- [ ] Transaction appears in list
- [ ] High-risk transaction creates an alert
- [ ] Alerts auto-refresh without page reload
- [ ] Browser console has no red errors
- [ ] Each service terminal shows no exception traces

---

## 📞 Still Stuck?

1. **Capture error details:**
   - Screenshot of error message
   - Full terminal output (copy-paste entire section)
   - What were you doing when it happened?

2. **Run diagnostics:**
   ```bash
   python health_check.py > health_log.txt
   # Share this file
   ```

3. **Check logs:**
   - AI Engine: Look at terminal output
   - Backend: Check terminal for traceback  
   - Frontend: Browser DevTools → Console tab

---

**Remember:** Most issues are port conflicts or missing dependencies. Check those first! 🎯
