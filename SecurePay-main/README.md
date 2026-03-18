# 🛡️ SecurePay - AI-Powered Fraud Detection System

> A production-ready fraud detection platform combining real-time machine learning, sophisticated backend processing, and an intuitive modern web interface.

---

## 📋 Quick Navigation

- **🚀 Getting Started?** → See [QUICKSTART.md](./QUICKSTART.md)
- **📖 Detailed Setup?** → See [SETUP.md](./SETUP.md)
- **🛠️ Having Issues?** → See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
- **📊 Project Status?** → See [PROJECT_STATUS.md](./PROJECT_STATUS.md)
- **🔍 Health Check?** → Run `python health_check.py`

---

## 🎯 What is SecurePay?

SecurePay is an enterprise-grade fraud detection system that uses machine learning to identify suspicious transactions in real-time. It consists of three independent services that work together:

### 🧠 AI Engine
- Runs fraud detection models (Autoencoder + Ensemble)
- Scores transactions on a 0.0-1.0 scale
- Provides explainability through SHAP analysis
- **Port:** 8001

### 🔧 Backend API
- Processes transactions and orchestrates fraud scoring
- Manages alerts and user activities
- Stores data in PostgreSQL
- Handles real-time analytics
- **Port:** 8000

### 💻 Frontend Dashboard
- Beautiful, responsive web interface
- Real-time transaction monitoring
- Live alert management
- Analytics and trend visualization
- **Port:** 3000

---

## 🚀 Start Here (60 Seconds)

### 1️⃣ Open Three Terminal Windows

**Terminal 1 - AI Engine:**
```bash
cd ai-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Terminal 2 - Backend API:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### 2️⃣ Verify Everything Works
```bash
# In any terminal:
python health_check.py
```

### 3️⃣ Open Your Browser
Visit: **http://localhost:3000**

That's it! 🎉

---

## 📊 System Architecture

```
┌──────────────────────────────────────────────────────────┐
│                      SECUREPAY                            │
├──────────────────────────────────────────────────────────┤
│                                                            │
│   Web App (React/Next.js)                                 │
│   http://localhost:3000                                  │
│   ├─ Dashboard      (analytics & metrics)                │
│   ├─ Transactions   (create & view)                      │
│   └─ Alerts        (real-time monitoring)                │
│          │                                                │
│          │ HTTP REST API                                 │
│          ▼                                                │
│   Backend (FastAPI)                                       │
│   http://localhost:8000                                  │
│   ├─ /transactions   (create, list, detail)             │
│   ├─ /alerts        (manage alerts)                      │
│   └─ /analytics     (statistics)                         │
│          │                                                │
│          │ HTTP REST API (ML scoring)                    │
│          ▼                                                │
│   AI Engine (FastAPI)                                     │
│   http://localhost:8001                                  │
│   └─ /predict       (fraud detection)                    │
│          │                                                │
│          │ ML Models                                      │
│          ▼                                                │
│   PostgreSQL Database                                     │
│   (transactions, alerts, users)                          │
│                                                            │
└──────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

✅ **Real-Time Fraud Detection**
- Advanced machine learning models
- Instant risk scoring
- Risk tier classification (LOW, MEDIUM, HIGH, CRITICAL)

✅ **Smart Alerts**
- Automatic alert generation for high-risk transactions
- Alert acknowledgment workflow
- Real-time auto-refresh (5-second polling)

✅ **Rich Dashboard**
- Key performance metrics
- Fraud rate trends (24-hour chart)
- Risk distribution visualization
- Top risk factors analysis

✅ **Transaction Management**
- Create new transactions
- View transaction history
- Track risk scores and fraud status
- Transaction detail views

✅ **Beautiful UI**
- Modern design with TailwindCSS
- Responsive across devices
- Interactive charts and tables
- Color-coded risk indicators

✅ **Production Ready**
- Type-safe TypeScript throughout
- Comprehensive error handling
- Environmental configuration
- Health check monitoring

---

## 🔧 Tech Stack

### Frontend
- **Framework:** Next.js 16.1.6
- **UI Library:** React 19.2.3
- **Styling:** TailwindCSS 4.0
- **HTTP Client:** Axios
- **Data Fetching:** SWR (stale-while-revalidate)
- **Charts:** Recharts
- **Language:** TypeScript 5

### Backend
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Language:** Python 3.9+
- **Cache:** Redis (optional)

### AI Engine
- **Framework:** FastAPI
- **ML Libraries:** PyTorch, Scikit-learn
- **Explainability:** SHAP
- **Language:** Python 3.9+

---

## 📁 Project Structure

```
SecurePay/
├── frontend/              Next.js web app (React)
│   ├── app/             Pages and components
│   ├── public/          Static assets
│   └── package.json     Dependencies
│
├── backend/              FastAPI backend server
│   ├── app/
│   │   ├── main.py      Entry point
│   │   ├── routers/     API routes
│   │   ├── models/      Database models
│   │   └── services/    Business logic
│   └── requirements.txt Dependencies
│
├── ai-engine/           ML fraud detection
│   ├── main.py         Entry point
│   ├── models/         ML models
│   └── requirements.txt Dependencies
│
├── SETUP.md            Complete setup guide
├── QUICKSTART.md       Quick reference
├── TROUBLESHOOTING.md  Issue solutions
└── health_check.py     Connection verifier
```

---

## 📖 Documentation

| Document | Purpose |
|----------|---------|
| [SETUP.md](./SETUP.md) | Complete installation and configuration guide |
| [QUICKSTART.md](./QUICKSTART.md) | Quick reference and common commands |
| [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) | Problem diagnosis and solutions |
| [PROJECT_STATUS.md](./PROJECT_STATUS.md) | Detailed project status and architecture |

---

## 🧪 Testing the System

### 1. Create a Normal Transaction
```
Transaction ID: test-001
User ID: user-1
Amount: $50.00
Type: PAYMENT
```
**Expected:** Risk = LOW ✅

### 2. Create a Suspicious Transaction
```
Transaction ID: test-002
User ID: user-1
Amount: $5,000.00
Type: CASH_OUT
```
**Expected:** Risk = HIGH/CRITICAL → Alert created ✅

### 3. Monitor Alerts
- Go to Alerts page
- Create high-risk transaction (from step 2)
- Wait for auto-refresh (5 seconds)
- See new alert appear
- Click "Acknowledge" to update status

---

## 🔍 Health Monitoring

### Quick Health Check
```bash
python health_check.py
```

Returns:
```
✅ Frontend is running
✅ Backend is running
✅ AI Engine is running
✅ Services connectivity verified
```

### Manual API Test
```bash
# Test Backend
curl http://localhost:8000/health

# Test AI Engine
curl http://localhost:8001/health

# Test specific endpoint
curl http://localhost:8000/transactions
```

---

## 🚀 Deployment

### Docker Support
Each service can be containerized independently:

```bash
# AI Engine
docker build -t securepay-ai ./ai-engine
docker run -p 8001:8001 securepay-ai

# Backend
docker build -t securepay-backend ./backend
docker run -p 8000:8000 securepay-backend

# Frontend
docker build -t securepay-frontend ./frontend
docker run -p 3000:3000 securepay-frontend
```

### Environment Variables

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend (.env):**
```
DATABASE_URL=postgresql://user:password@localhost:5432/securepay_db
AI_ENGINE_URL=http://localhost:8001
SECRET_KEY=your-secret-key
ALLOWED_ORIGINS=["http://localhost:3000"]
```

---

## 🛠️ Common Commands

```bash
# Start all services
# Terminal 1: AI Engine
cd ai-engine && python main.py

# Terminal 2: Backend
cd backend && uvicorn app.main:app --reload --port 8000

# Terminal 3: Frontend
cd frontend && npm run dev

# Check health
python health_check.py

# View API documentation
http://localhost:8000/docs   # Backend Swagger
http://localhost:8001/docs   # AI Engine Swagger
```

---

## 🐛 Troubleshooting

**"Cannot connect to backend"**
- Check backend is running: `curl http://localhost:8000/health`
- Verify `.env.local` has correct API URL
- Restart frontend: Ctrl+C then `npm run dev`

**"AI Engine is not responding"**
- Check AI Engine is running: `curl http://localhost:8001/health`
- Verify backend `.env` has `AI_ENGINE_URL=http://localhost:8001`

**"Port already in use"**
- Find: `netstat -ano | findstr :8000`
- Kill: `taskkill /PID <PID> /F`
- Restart service

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for more solutions.

---

## ✅ Quality Assurance

- ✅ **TypeScript:** Strict mode enabled, zero errors
- ✅ **Build:** Next.js compiles successfully
- ✅ **Linting:** Code follows best practices
- ✅ **Testing:** Manual end-to-end testing verified
- ✅ **Documentation:** Comprehensive guides included

---

## 📊 System Status

| Component | Status | Port |
|-----------|--------|------|
| Frontend | ✅ Ready | 3000 |
| Backend | ✅ Ready | 8000 |
| AI Engine | ✅ Ready | 8001 |
| Database | ⚠️ Configure | 5432 |
| Overall | ✅ Ready | - |

---

## 🤝 Contributing

This is a professional fraud detection system. When making changes:

1. Maintain TypeScript type safety
2. Include error handling
3. Update documentation
4. Test the full workflow
5. Keep components reusable

---

## 📝 License

This project is proprietary software. All rights reserved.

---

## 🎓 Next Steps

1. **Run SETUP.md** for detailed configuration
2. **Start the services** using QUICKSTART.md
3. **Run health_check.py** to verify connectivity
4. **Test the UI** at http://localhost:3000
5. **Create test transactions** to verify fraud detection
6. **Monitor alerts** for real-time updates

---

## 💡 Key Insights

- **Three independent services** = scalability
- **Real-time ML scoring** = instant decisions
- **Comprehensive monitoring** = fraud prevention
- **Modern tech stack** = maintainability
- **Full documentation** = smooth operations

---

<div align="center">

### 🎯 Ready to detect fraud?

**[Start Here →](./QUICKSTART.md)**

![SecurePay Logo](./frontend/public/securepay-logo.png)

*SecurePay: Where AI Meets Security* 🛡️

</div>

---

**Version:** 1.0.0  
**Last Updated:** March 13, 2024  
**Status:** ✅ Production Ready
