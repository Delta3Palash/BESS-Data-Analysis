# 🔋 BESS Data Analysis Platform

**Battery Energy Storage System (BESS) Fault Detection, Analysis, and Management**

This repository provides a comprehensive platform for BESS data analysis, including:
- 📊 **Data Analysis**: Fault detection and operational analysis using time-series data
- 🔧 **Configuration Management**: Battery configuration and system parameters
- 🏭 **Manufacturing Tracking**: Production stage monitoring and quality control
- 🧪 **Simulation Platform**: BESS simulation and testing capabilities

---

## 📁 Project Structure

```
BESS-Data-Analysis/
├── README.md
├── requirements.txt
├── run_backend.sh
├── backend/                      # FastAPI Backend
│   ├── main.py                   # API entry point
│   ├── README.md                 # Backend documentation
│   ├── routers/                  # API endpoints
│   │   ├── configurator.py       # Configuration management
│   │   ├── manufacturing.py      # Manufacturing tracking
│   │   └── simulator.py          # Simulation platform
│   ├── schemas/                  # Pydantic models
│   ├── services/                 # Business logic
│   └── models/                   # Database models (future)
├── BESS_Data_Analysis.ipynb      # Analysis notebook
├── Bess data task 1.csv          # Operational fault data
└── BESS_data_task2.csv           # Warning analysis data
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
- Python 3.x
- Jupyter Notebook
- Pandas, NumPy
- Seaborn, Matplotlib, hvplot

### Backend API
- FastAPI - Modern, high-performance web framework
- Pydantic - Data validation using Python type hints
- Uvicorn - ASGI server for production

---

## 🚀 Quick Start

### Data Analysis

1. **Clone the repository**
```bash
git clone https://github.com/Delta3Palash/BESS-Data-Analysis.git
cd BESS-Data-Analysis
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Launch the Jupyter notebook**
```bash
jupyter notebook BESS_Data_Analysis.ipynb
```

### Backend API

1. **Run the backend server**
```bash
./run_backend.sh
```

Or manually:
```bash
python backend/main.py
```

2. **Access the API**
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### API Features

#### 🔧 Configurator (`/api/configurator`)
- Create and manage battery configurations
- Define system parameters and safety thresholds
- Track configuration versions

#### 🏭 Manufacturing (`/api/manufacturing`)
- Track manufacturing stages (cell assembly → shipping)
- Monitor production batches
- **Pagination & filtering** for efficient data retrieval
- Quality control tracking

#### 🧪 Simulator (`/api/simulator`)
- Configure simulation scenarios (charge-discharge, fault detection, thermal analysis)
- Queue and monitor simulation runs
- **Pagination & filtering** for simulation data
- Analyze results and detect anomalies

**See [backend/README.md](backend/README.md) for detailed API documentation.**

---
## 💡 Skills Demonstrated

### Data Analysis
- Time-series data analysis and pattern recognition
- Energy systems diagnostics (SOC, current imbalance, voltage warnings)
- Python scripting for data cleaning, feature extraction, and visualization
- Statistical analysis and anomaly detection
- Clear communication of findings using plots and summaries

### Backend Development
- RESTful API design with FastAPI
- Clean architecture (routers → services → schemas)
- Pagination and filtering implementation
- Comprehensive API documentation
- Domain-driven design (configurator, manufacturing, simulator)

---

## 📚 API Examples

### Create Battery Configuration
```bash
curl -X POST "http://localhost:8000/api/configurator/battery-configs" \
  -H "Content-Type: application/json" \
  -d '{"name": "BESS-720V-200Ah", "nominal_voltage": 720.0, "capacity": 200.0, "min_soc": 10.0, "max_soc": 90.0, "max_charge_current": 1779.0, "max_discharge_current": 1779.0}'
```

### List Manufacturing Stages (Paginated & Filtered)
```bash
curl "http://localhost:8000/api/manufacturing/stages?page=1&page_size=10&status=in_progress"
```

### Create Simulation Run
```bash
curl -X POST "http://localhost:8000/api/simulator/runs" \
  -H "Content-Type: application/json" \
  -d '{"config_id": 1, "notes": "Testing charge-discharge cycle"}'
```

---

## 🔮 Future Enhancements

- [ ] Database integration (PostgreSQL/SQLAlchemy)
- [ ] Real-time monitoring dashboard
- [ ] Authentication & authorization
- [ ] WebSocket support for live simulation updates
- [ ] Integration with actual BESS hardware
- [ ] Advanced analytics and ML-based fault prediction
- [ ] Data export (CSV, Excel, PDF reports)

---

## 📄 License

MIT License - see LICENSE file for details

## 👤 Author

**Delta3Palash**
- GitHub: [@Delta3Palash](https://github.com/Delta3Palash)
- Repository: [BESS-Data-Analysis](https://github.com/Delta3Palash/BESS-Data-Analysis)
