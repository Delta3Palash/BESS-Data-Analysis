# BESS-Data Analysis
Battery Energy Storage System (BESS) Fault Detection and Analysis
# 🔋 Battery Energy Storage System (BESS) Fault Detection and Operational Analysis

This repository presents a complete analysis of BESS (Battery Energy Storage System) data using Python. The goal is to detect operational anomalies, monitor system health, and support performance optimization using time-series data and statistical techniques.

---

## 📁 Project Structure

```
BESS-Data-Analysis/
├── README.md
├── BESS_Data_Analysis.ipynb       # Jupyter notebook analysis
├── Bess data task 1.csv           # BMU/SBMU measurements
├── BESS_data_task2.csv            # Rack measurements
├── docker-compose.yml             # Service orchestration
└── backend/                       # REST API & Database
    ├── main.py                    # FastAPI application
    ├── models.py                  # Database models
    ├── database.py                # DB connection
    ├── config.py                  # Configuration
    ├── qdrant_setup.py            # Vector search
    ├── seed_postgres.py           # Data ingestion
    ├── seed_qdrant.py             # Vector DB seeding
    ├── requirements.txt           # Dependencies
    ├── alembic/                   # Database migrations
    └── routers/                   # API endpoints
        ├── cells.py               # Cell CRUD & analytics
        └── search.py              # Vector search
```

---

##  Project Overview

###  Task 1: Operational Fault Detection
- Data: `BESS_data_task1.csv`
- Insights:
  - Flat SOC (State of Charge) periods during active current flow
  - SBMU current limit violations (especially SBMU5, SBMU7, SBMU11, SBMU12)
  - Imbalance between BMU1 current and total SBMU current
- Techniques:
  - Line plots, difference calculations, and logical masking
  - Seaborn & Matplotlib visualizations for current/SOC trends

###  Task 2: Warning Analysis (SOC & Voltage Deviation)
- Data: `BESS_data_task2.csv`
- Insights:
  - Warning conditions triggered when SOC ≥ 10% and voltage deviation ≥ 50 mV
  - Warnings mostly occurred in 10–30% SOC range
  - Weak correlation between voltage deviation and temperature/current
- Tools:
  - Correlation heatmaps
  - Time-series warning analysis
  - SOC bin plots and per-day warning tracking

---

##  Visualizations

- SOC trend with red markers during flat periods
- SBMU current limit violations plotted against thresholds
- Heatmap of correlation during warning conditions
- Scatter plots of SOC vs voltage deviation
- Time-series of warning activity across days

---

##  Tools & Technologies Used

### Data Analysis
- Python 3.11+
- Jupyter Notebook
- Pandas, NumPy
- Seaborn, Matplotlib

### Backend Infrastructure
- **FastAPI** - Modern REST API framework
- **PostgreSQL** - Relational database for structured data
- **Qdrant** - Vector database for semantic search
- **SQLAlchemy** - ORM and database toolkit
- **Alembic** - Database migrations
- **Sentence Transformers** - Text embeddings for search
- **Docker** - Containerization and orchestration

---

## 🚀 Quick Start - Backend API

The project now includes a complete backend infrastructure for data persistence and search capabilities.

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for local development)

### Setup & Run

1. **Start all services** (PostgreSQL + Qdrant + API):
   ```bash
   docker-compose up -d
   ```

2. **Seed the database** with CSV data:
   ```bash
   # PostgreSQL (creates ~142,000 records)
   docker-compose exec api python seed_postgres.py

   # Qdrant vector search (creates 78,425 embeddings)
   docker-compose exec api python seed_qdrant.py
   ```

3. **Access the API**:
   - **Interactive Docs**: http://localhost:8000/docs
   - **Health Check**: http://localhost:8000/health
   - **Qdrant Dashboard**: http://localhost:6333/dashboard

### API Endpoints

#### Cell Measurements
- `GET /cells/` - List with pagination & filters
- `GET /cells/{id}` - Get specific measurement
- `POST /cells/` - Create measurement
- `PUT /cells/{id}` - Update measurement
- `DELETE /cells/{id}` - Delete measurement

#### Analytics
- `GET /cells/stats/aggregate` - Statistics (avg SOC, voltage deviation, warnings)
- `GET /cells/stats/warnings` - Warning conditions
- `GET /cells/stats/time-series` - Time-series data

#### Semantic Search
- `POST /search/vector` - Natural language search
  ```json
  {
    "query": "high voltage deviation with good SOC",
    "limit": 10
  }
  ```

### Example Queries

**Get warning conditions:**
```bash
curl "http://localhost:8000/cells/?warnings_only=true&limit=10"
```

**Semantic search:**
```bash
curl -X POST "http://localhost:8000/search/vector" \
  -H "Content-Type: application/json" \
  -d '{"query": "measurements with high voltage deviation", "limit": 5}'
```

**Aggregate statistics:**
```bash
curl "http://localhost:8000/cells/stats/aggregate?soc_min=10&soc_max=30"
```

See `backend/README.md` for complete documentation.

---

##  How to Run This Project

### Option 1: Jupyter Notebook Analysis Only

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Delta3Palash/BESS-Data-Analysis.git
   cd BESS-Data-Analysis
   ```

2. **Install Python dependencies**:
   ```bash
   pip install pandas numpy matplotlib seaborn hvplot
   ```

3. **Launch the notebook**:
   ```bash
   jupyter notebook BESS_Data_Analysis.ipynb
   ```

### Option 2: Full Backend Infrastructure

1. **Clone and navigate**:
   ```bash
   git clone https://github.com/Delta3Palash/BESS-Data-Analysis.git
   cd BESS-Data-Analysis
   ```

2. **Start services with Docker**:
   ```bash
   docker-compose up -d
   ```

3. **Seed databases** (one-time):
   ```bash
   docker-compose exec api python seed_postgres.py
   docker-compose exec api python seed_qdrant.py
   ```

4. **Access the API**:
   - Documentation: http://localhost:8000/docs
   - Health: http://localhost:8000/health

---
## 💡 Skills Demonstrated

### Data Analysis & Visualization
- Time-series data analysis and trend detection
- Energy systems diagnostics (SOC, current imbalance, voltage warnings)
- Statistical analysis and anomaly detection
- Clear communication of findings using plots and summaries

### Software Engineering
- RESTful API design with FastAPI
- Database schema design and optimization (PostgreSQL)
- Vector database integration (Qdrant)
- Database migrations (Alembic)
- Docker containerization and orchestration

### Data Engineering
- ETL pipeline development (CSV → PostgreSQL → Qdrant)
- Batch data processing and ingestion
- Vector embeddings and semantic search
- Database indexing and query optimization

### DevOps & Infrastructure
- Multi-service Docker Compose setup
- Health checks and monitoring
- Environment configuration management
- Production-ready deployment patterns

---

## 📊 Data Summary

- **BMU Measurements**: 4,915 records
- **SBMU Measurements**: ~59,000 records (12 per BMU)
- **Rack Measurements**: 78,425 records
- **Total Database Records**: ~142,000
- **Vector Embeddings**: 78,425 (384-dimensional)
- **Time Range**: December 9-27, 2024

---

## 🔧 Environment Variables (Optional)

All environment variables have sensible defaults. No configuration required for local development!

See `backend/.env.example` for available options:
- Database connection strings
- Qdrant configuration
- API settings
- Logging levels

---

## 📝 License

This project is available for educational and professional portfolio purposes.

---

## 👤 Author

**Palash Sarkar**
Data Analyst | Backend Developer
[GitHub](https://github.com/Delta3Palash) | [LinkedIn](https://www.linkedin.com/in/your-profile)
