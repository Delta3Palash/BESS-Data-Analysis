# 🔋 BESS Data Analysis Platform

> Battery Energy Storage System (BESS) Fault Detection and Operational Analysis with Real-time Monitoring Dashboard

A full-stack web application for analyzing Battery Energy Storage System data, featuring operational fault detection, warning analysis, and real-time system health monitoring.

---

## 🌟 Features

### Task 1: Operational Fault Detection
- **Flat SOC Detection**: Identify periods where State of Charge remains flat despite active current flow
- **SBMU Violations**: Monitor current limit violations across all Sub-Battery Management Units (SBMU5, SBMU7, SBMU11, SBMU12)
- **Current Imbalance**: Detect discrepancies between BMU1 total current and sum of SBMU currents
- Real-time anomaly alerts and trend visualization

### Task 2: Warning Analysis
- **Voltage Deviation Monitoring**: Track warnings when SOC ≥ 10% and voltage deviation ≥ 50mV
- **SOC-based Analysis**: Warning distribution across SOC ranges (0-100%)
- **Temporal Patterns**: Daily warning frequency and trends
- **Correlation Analysis**: Investigate relationships between voltage, temperature, and current

### System Health & Observability
- ✅ Real-time health checks for all external dependencies (PostgreSQL, Qdrant, Redis, OpenAI)
- 📊 Prometheus metrics for API performance monitoring
- 📝 Structured JSON logging for all operations
- 🔍 Comprehensive test coverage (backend pytest + frontend vitest)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    BESS Data Analysis                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────┐ │
│  │   Frontend   │◄────►│   Backend    │◄────►│   DB     │ │
│  │   (React)    │      │  (FastAPI)   │      │(Postgres)│ │
│  └──────────────┘      └──────────────┘      └──────────┘ │
│         │                      │                    │      │
│         │              ┌───────┴────────┬───────────┘      │
│         │              │                │                  │
│         │         ┌────▼────┐     ┌────▼────┐             │
│         │         │ Qdrant  │     │  Redis  │             │
│         │         │(Vector) │     │ (Cache) │             │
│         │         └─────────┘     └─────────┘             │
│         │                                                  │
│         └──────────────────────────────────────────────────┘
```

### Technology Stack

**Frontend**
- React 18 with TypeScript
- TanStack Query for data fetching
- React Router for navigation
- Recharts for data visualization
- Vitest + Testing Library for unit tests

**Backend**
- FastAPI (Python 3.11+)
- SQLAlchemy ORM
- Pydantic for validation
- Structlog for logging
- Prometheus for metrics
- Pytest for testing

**Infrastructure**
- Docker & Docker Compose
- PostgreSQL 16 (time-series data)
- Qdrant (vector database)
- Redis (caching)
- Nginx (frontend serving)

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Make (optional but recommended)

### One-Command Setup

```bash
# Clone the repository
git clone https://github.com/Delta3Palash/BESS-Data-Analysis.git
cd BESS-Data-Analysis

# Complete setup and start (first-time users)
make quick-start
```

That's it! The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Metrics**: http://localhost:8000/metrics

---

## 📚 Detailed Setup

### 1. Environment Configuration

```bash
# Copy environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Edit .env files with your configuration
```

### 2. Development Mode (with hot-reload)

```bash
# Start all services in development mode
make dev
```

This starts:
- Frontend with Vite HMR (Hot Module Replacement)
- Backend with uvicorn auto-reload
- PostgreSQL database
- Qdrant vector database
- Redis cache

### 3. Production Mode

```bash
# Build and start production containers
make up
```

### 4. Run Tests

```bash
# Run all tests
make test

# Run backend tests only
make test-backend

# Run frontend tests only
make test-frontend

# Generate coverage reports
make coverage
```

---

## 🛠️ Development Commands

```bash
# Show all available commands
make help

# View service logs
make logs                 # All services
make logs-backend        # Backend only
make logs-frontend       # Frontend only

# Database operations
make db-migrate          # Run migrations
make db-shell           # Open PostgreSQL shell

# Code quality
make lint               # Run linters
make format             # Format code

# Service management
make up                 # Start services
make down               # Stop services
make restart            # Restart services
make ps                 # Show running services

# Cleanup
make clean              # Remove containers, volumes, and build artifacts
```

---

## 📁 Project Structure

```
BESS-Data-Analysis/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration management
│   │   ├── database.py          # Database setup
│   │   ├── models/              # SQLAlchemy models
│   │   ├── routers/             # API endpoints
│   │   │   ├── health.py        # Health checks
│   │   │   ├── data.py          # Data management
│   │   │   └── analysis.py      # Analysis endpoints
│   │   ├── services/            # Business logic
│   │   └── middleware/          # Logging & metrics
│   ├── tests/                   # Pytest test suites
│   ├── requirements.txt         # Python dependencies
│   └── Dockerfile               # Backend container
│
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── hooks/               # Custom hooks
│   │   ├── services/            # API client
│   │   └── types/               # TypeScript types
│   ├── tests/                   # Vitest tests
│   ├── package.json             # Node dependencies
│   └── Dockerfile               # Frontend container
│
├── docker-compose.yml           # Production config
├── docker-compose.dev.yml       # Development overrides
├── Makefile                     # Development commands
└── README.md                    # This file
```

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_health_router.py -v
```

**Test Coverage:**
- ✅ Health check endpoints (basic, detailed, readiness, liveness)
- ✅ Data management (BESS data, warning data, statistics)
- ✅ Analysis endpoints (flat SOC, SBMU violations, warnings)
- ✅ Error handling and edge cases

### Frontend Tests

```bash
cd frontend

# Run all tests
npm test

# Run in watch mode
npm test -- --watch

# Generate coverage
npm test -- --coverage
```

**Test Coverage:**
- ✅ Navigation component (routing, health indicator)
- ✅ Data fetching hooks (loading states, error states)
- ✅ API client integration
- ✅ Component rendering and accessibility

---

## 📊 API Documentation

### Health Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Basic health check |
| `/api/v1/health/detailed` | GET | Detailed health with dependency status |
| `/api/v1/health/ready` | GET | Kubernetes readiness probe |
| `/api/v1/health/live` | GET | Kubernetes liveness probe |

### Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/data/bess` | GET | Get BESS operational data |
| `/api/v1/data/warnings` | GET | Get warning data |
| `/api/v1/data/bess/stats` | GET | BESS data statistics |
| `/api/v1/data/warnings/stats` | GET | Warning statistics |
| `/api/v1/data/upload/bess` | POST | Upload BESS data from CSV |

### Analysis Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/analysis/flat-soc` | GET | Detect flat SOC anomalies |
| `/api/v1/analysis/sbmu-violations` | GET | Detect SBMU violations |
| `/api/v1/analysis/current-imbalance` | GET | Detect current imbalance |
| `/api/v1/analysis/warnings-by-soc` | GET | Warning distribution by SOC |
| `/api/v1/analysis/warnings-by-day` | GET | Daily warning frequency |
| `/api/v1/analysis/voltage-deviation` | GET | Voltage deviation analysis |

**Interactive API Documentation**: http://localhost:8000/docs

---

## 🔧 Configuration

### Environment Variables

**Backend** (`.env` or `backend/.env`)
```bash
# Database
DATABASE_URL=postgresql://bess_user:bess_password@localhost:5432/bess_db

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# OpenAI (optional)
OPENAI_API_KEY=your-api-key

# Logging
LOG_LEVEL=INFO
METRICS_ENABLED=true
```

**Frontend** (`.env` or `frontend/.env`)
```bash
VITE_API_URL=http://localhost:8000
```

---

## 🚢 Deployment

### Docker Compose (Recommended)

```bash
# Production deployment
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### Manual Deployment

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run build
npm run preview
```

---

## 📈 Monitoring & Observability

### Metrics (Prometheus)

Access metrics at: http://localhost:8000/metrics

**Available Metrics:**
- `http_requests_total` - Total HTTP requests by method, endpoint, and status
- `http_request_duration_seconds` - Request duration histogram
- `http_requests_in_progress` - Currently processing requests
- `active_connections` - Active connection count

### Logging

All logs are structured JSON for easy parsing:

```json
{
  "event": "http_request",
  "method": "GET",
  "endpoint": "/api/v1/data/bess",
  "status": 200,
  "duration": "0.045s",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Health Monitoring

Check system health:
```bash
# Quick health check
curl http://localhost:8000/api/v1/health

# Detailed health with dependencies
curl http://localhost:8000/api/v1/health/detailed | jq
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Workflow

```bash
# Install dependencies
make install

# Start development environment
make dev

# Run tests
make test

# Check code quality
make lint

# Format code
make format
```

---

## 📝 Original Analysis

The original Jupyter notebook analysis is available at:
- `BESS_Data_Analysis.ipynb`

Original datasets:
- `Bess data task 1.csv` - Operational fault detection
- `BESS_data_task2.csv` - Warning analysis

---

## 🛡️ Security

- All sensitive data stored in environment variables
- PostgreSQL with secure password authentication
- CORS configuration for frontend-backend communication
- Health checks validate external dependencies
- Input validation with Pydantic

---

## 📄 License

This project is licensed under the MIT License.

---

## 👥 Author

**Palash Kumar Das**
Data Scientist & Full-Stack Developer

---

## 🙏 Acknowledgments

- Battery Energy Storage System domain knowledge
- FastAPI and React communities
- Docker and containerization best practices
- Testing frameworks (Pytest, Vitest)

---

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Check the API documentation at http://localhost:8000/docs
- Review the logs: `make logs`

---

**Built with ❤️ for BESS data analysis and monitoring**
