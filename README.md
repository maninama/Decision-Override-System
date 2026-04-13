# ML Decision Override & Risk Control System

**Version:** 1.0.0  
**Status:** Production Ready  
**Build Date:** February 1, 2026  

---

## 📋 Quick Start (5 Minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure database
python database/schema.py

# 3. Train ML model
python models/trainer.py

# 4. Start server
python main.py

# 5. Open browser
http://localhost:8000/docs
```

---

## 📚 READ FIRST: PROJECT_OVERVIEW.py

Complete technical documentation including:
- System architecture
- Decision pipeline (9 steps)
- Component descriptions
- Database schema
- API reference
- Configuration guide
- Troubleshooting

---

## 🎯 What It Does

**Problem:** ML models blindly trusted without evaluation

**Solution:**
- System is decision authority (not ML)
- Confidence-based routing
- Multi-dimensional risk analysis
- Complete explainability
- Human oversight

---

## 🔧 Core Files

| File | Purpose |
|------|---------|
| `services/decision_processor.py` | Main orchestrator - coordinates 9-step pipeline |
| `services/risk_analyzer.py` | 3D risk evaluation (amount, frequency, reliability) |
| `services/confidence_classifier.py` | Maps ML probability to confidence zones |
| `services/decision_engine.py` | Decision matrix application + explanations |
| `models/loader.py` | ML prediction with confidence |
| `database/connection.py` | MySQL operations |
| `api/routes.py` | REST API endpoints |

---

## 📊 Decision Pipeline

```
Input → Validate → ML Predict → Confidence → Risk Analysis 
  → Decision Matrix → Explain → Log → Review Queue → Response
```

---

## 🗄️ Database

3 tables:
- **transaction_events** - Input audit trail
- **decision_logs** - Decision records
- **human_review_flags** - Review queue

---

## ⚙️ Configuration

Edit `.env` to adjust:
- Database credentials
- Confidence thresholds (0.80, 0.55)
- Risk thresholds (amount, frequency, reliability)

---

## 🔗 API Endpoints

- `POST /api/decision/evaluate` - Make decision
- `GET /api/decision/{id}` - Get decision status
- `GET /api/reviews/pending` - Pending reviews
- `POST /api/review/submit` - Submit review
- `GET /api/health` - Health check
- `GET /api/info` - System info

---

## ✅ Professional Features

✅ Explainable decisions  
✅ Audit trails  
✅ Human oversight  
✅ Risk-aware logic  
✅ Confidence-aware routing  
✅ Database logging  

---

**See PROJECT_OVERVIEW.py for complete technical details.**
