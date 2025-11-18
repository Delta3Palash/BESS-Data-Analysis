# 🔋 BESS Data Analysis Platform

Battery Energy Storage System (BESS) Fault Detection, Monitoring, and Operational Analysis Platform

A comprehensive full-stack application for real-time BESS monitoring, anomaly detection, and performance optimization with AI-powered insights.

---

## 🚀 Quick Start

Get the entire platform running with a single command:

```bash
# Initial setup
make setup

# Start all services
make dev
```

That's it! The platform will be available at:
- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 📋 Table of Contents

- [Architecture](#-architecture)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Development](#-development)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [API Documentation](#-api-documentation)
- [Original Analysis](#-original-analysis)

---

## 🏗 Architecture

### Technology Stack

**Frontend:**
- React 18 with TypeScript
- React Router for navigation
- TanStack Query for data fetching & caching
- Vite for build tooling
- Vitest + React Testing Library

**Backend:**
- FastAPI (Python 3.11)
- SQLAlchemy with async PostgreSQL
- Redis for caching
- Qdrant for vector embeddings
- OpenAI API integration
- Prometheus metrics
- Structured JSON logging

**Infrastructure:**
- Docker & Docker Compose
- PostgreSQL 16
- Redis 7
- Qdrant vector database
- Nginx reverse proxy

### System Design

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │─────>│   Backend    │─────>│  PostgreSQL │
│   (React)   │      │  (FastAPI)   │      │             │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ├──────────> Redis (Cache)
                            │
                            ├──────────> Qdrant (Vectors)
                            │
                            └──────────> OpenAI API
```

---

## ✨ Features

### 🔍 Real-Time Monitoring
- Live system status dashboard
- Health checks for all dependencies (DB, Redis, Qdrant, OpenAI)
- Service latency tracking
- Automatic refresh intervals

### 📊 Data Analysis
- Time-series data querying with pagination
- Statistical summaries and aggregations
- Data export capabilities
- Custom filtering and time ranges

### 🚨 Anomaly Detection
- **Flat SOC Detection**: Identifies periods where SOC remains constant despite current flow
- **Voltage Deviation Alerts**: Detects high voltage deviations (>50mV)
- **Temperature Monitoring**: Alerts on temperature anomalies
- **Current Imbalance**: Detects mismatches between BMU and SBMU currents
- Severity classification (low, medium, high, critical)
- AI-powered root cause analysis via OpenAI

### 📈 Performance Metrics
- Prometheus metrics export
- Request/response latencies
- Database query performance
- Cache hit/miss rates
- Anomaly detection statistics

### 🔐 Observability
- Structured JSON logging
- Request/response logging
- Error tracking with stack traces
- Performance monitoring middleware

---

## 📁 Project Structure

```
BESS-Data-Analysis/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── routers/           # API endpoints
│   │   │   ├── health.py      # Health check endpoints
│   │   │   ├── data.py        # Data management
│   │   │   ├── analysis.py    # Anomaly detection
│   │   │   └── metrics.py     # Prometheus metrics
│   │   ├── services/          # Business logic
│   │   │   ├── database.py    # PostgreSQL connection
│   │   │   ├── redis_service.py
│   │   │   ├── qdrant_service.py
│   │   │   └── openai_service.py
│   │   ├── models/            # Pydantic schemas
│   │   ├── utils/             # Logging, metrics, middleware
│   │   ├── tests/             # Pytest test suites
│   │   ├── config.py          # Configuration management
│   │   └── main.py            # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Navigation.tsx
│   │   │   ├── DataExplorer.tsx
│   │   │   ├── Analysis.tsx
│   │   │   └── HealthCheck.tsx
│   │   ├── hooks/             # Custom React hooks
│   │   │   ├── useData.ts
│   │   │   └── useHealth.ts
│   │   ├── services/          # API client
│   │   │   └── api.ts
│   │   ├── __tests__/         # Vitest tests
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
│
├── docker-compose.yml          # Production compose
├── docker-compose.dev.yml      # Development overrides
├── Makefile                    # One-command operations
├── .env.example               # Environment template
├── BESS_Data_Analysis.ipynb   # Original analysis notebook
└── README.md
```

---

## 🛠 Getting Started

### Prerequisites

- Docker & Docker Compose
- Make (optional, for convenience commands)
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Delta3Palash/BESS-Data-Analysis.git
cd BESS-Data-Analysis
```

2. **Set up environment variables**
```bash
make setup
# Or manually:
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

3. **Configure OpenAI API Key** (optional, for AI features)
Edit `.env` and `backend/.env`:
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

4. **Start all services**
```bash
make dev
# Or use docker-compose directly:
docker-compose up --build
```

5. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/api/v1/metrics

---

## 💻 Development

### Available Commands

```bash
make help              # Show all available commands
make setup             # Initial setup
make dev               # Start all services with hot reload
make up                # Start services in background
make down              # Stop all services
make logs              # View all logs
make logs-backend      # View backend logs only
make logs-frontend     # View frontend logs only
make test              # Run all tests
make test-backend      # Run backend tests only
make test-frontend     # Run frontend tests only
make test-backend-cov  # Backend tests with coverage
make clean             # Clean up containers and volumes
make build             # Build Docker images
make restart           # Restart all services
make status            # Show service status
make health            # Check API health
```

### Local Development (without Docker)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Adding New Features

1. **Backend endpoint:** Add router in `backend/app/routers/`
2. **Frontend component:** Add component in `frontend/src/components/`
3. **API integration:** Update `frontend/src/services/api.ts`
4. **Add tests:** Create test files in respective `__tests__` directories

---

## 🧪 Testing

### Backend Tests (pytest)

```bash
# Run all tests
make test-backend

# Run with coverage
make test-backend-cov

# Run specific test file
cd backend
pytest app/tests/test_health.py -v

# Run with specific markers
pytest -m unit
```

**Test Coverage:**
- Health check endpoints
- Data query endpoints with pagination
- Anomaly detection logic
- Service health validation
- Error handling

### Frontend Tests (Vitest)

```bash
# Run all tests
make test-frontend

# Run with coverage
make test-frontend-cov

# Run in watch mode
cd frontend
npm run test

# Run with UI
npm run test:ui
```

**Test Coverage:**
- Navigation component routing
- Data fetching hooks (loading, success, error states)
- Dashboard component rendering
- API client integration

---

## 🚢 Deployment

### Production Build

```bash
# Build optimized images
docker-compose build --no-cache

# Start in production mode
docker-compose up -d
```

### Environment Variables for Production

Update `.env` with production values:
```bash
DEBUG=false
LOG_LEVEL=INFO
DATABASE_URL=postgresql+asyncpg://user:password@production-db:5432/bess_db
REDIS_HOST=production-redis
QDRANT_HOST=production-qdrant
OPENAI_API_KEY=production_key
```

### Health Monitoring

The platform provides comprehensive health checks:

```bash
# Check overall health
curl http://localhost:8000/api/v1/health

# Liveness probe (Kubernetes)
curl http://localhost:8000/api/v1/health/liveness

# Readiness probe (Kubernetes)
curl http://localhost:8000/api/v1/health/readiness
```

### Metrics

Prometheus metrics are available at `/api/v1/metrics`:

```bash
curl http://localhost:8000/api/v1/metrics
```

**Available Metrics:**
- `http_requests_total` - Total HTTP requests by method/endpoint/status
- `http_request_duration_seconds` - Request latencies
- `active_requests` - Currently active requests
- `database_queries_total` - Database query count
- `cache_hits_total` / `cache_misses_total` - Cache performance
- `anomalies_detected_total` - Anomaly detection statistics

---

## 📚 API Documentation

### Interactive API Docs

FastAPI provides automatic interactive documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Health Checks
```
GET  /api/v1/health              # Comprehensive health check
GET  /api/v1/health/liveness     # Liveness probe
GET  /api/v1/health/readiness    # Readiness probe
```

#### Data Management
```
POST /api/v1/data/query          # Query BESS data with filters
GET  /api/v1/data/stats          # Get statistical summary
DELETE /api/v1/data/clear        # Clear all data
```

#### Analysis
```
POST /api/v1/analysis/detect-anomalies  # Run anomaly detection
GET  /api/v1/analysis/current-status    # Get current system status
```

#### Metrics
```
GET /api/v1/metrics              # Prometheus metrics
```

### Example API Calls

**Query Data:**
```bash
curl -X POST http://localhost:8000/api/v1/data/query \
  -H "Content-Type: application/json" \
  -d '{
    "limit": 100,
    "offset": 0,
    "start_time": "2024-01-01T00:00:00",
    "end_time": "2024-01-31T23:59:59"
  }'
```

**Detect Anomalies:**
```bash
curl -X POST http://localhost:8000/api/v1/analysis/detect-anomalies \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_type": "anomaly_detection",
    "start_time": "2024-01-01T00:00:00"
  }'
```

---

## 📊 Original Analysis

This platform is built upon comprehensive analysis of BESS data. The original Jupyter notebook analysis is preserved in `BESS_Data_Analysis.ipynb`.

### Task 1: Operational Fault Detection
- **Data**: `Bess data task 1.csv` (4,916 rows)
- **Key Findings**:
  - 744 instances of flat SOC during active current flow
  - Current limit violations in SBMU 5, 7, 11, 12
  - Up to 500A current imbalance between BMU1 and SBMU sum

### Task 2: Warning Analysis
- **Data**: `BESS_data_task2.csv` (78,425 rows)
- **Key Findings**:
  - 6,085 warning events triggered
  - Warning condition: SOC ≥ 10% AND Voltage Deviation ≥ 50mV
  - Most warnings in 10-30% SOC range

### Insights & Recommendations
1. **SOC Estimation**: Calibration needed - excessive flat periods suggest measurement lag
2. **Cell Imbalance**: High voltage deviations indicate cell aging or calibration issues
3. **Current Monitoring**: Investigate sensor accuracy across SBMU modules
4. **Thermal Management**: Monitor temperature patterns during high-current events

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style
- **Backend**: Follow PEP 8, use Black formatter
- **Frontend**: Follow TypeScript best practices, use ESLint
- **Tests**: Maintain >80% code coverage

---

## 📝 License

This project is part of a data analysis demonstration.

---

## 🙏 Acknowledgments

- Battery Energy Storage System data analysis
- FastAPI and React communities
- OpenAI for AI-powered insights

---

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for better BESS monitoring and diagnostics**
