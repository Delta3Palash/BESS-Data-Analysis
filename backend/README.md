# BESS Data Analysis Backend API

FastAPI-based REST API for Battery Energy Storage System (BESS) management, manufacturing tracking, and simulation.

## Features

### 🔧 Configurator
- **Battery Configuration Management**: Create and manage BESS configurations
- **System Parameters**: Define safety thresholds and operational limits
- **Configuration Versioning**: Track active and inactive configurations

### 🏭 Manufacturing
- **Production Tracking**: Monitor manufacturing stages from cell assembly to shipping
- **Batch Management**: Track production batches with completion metrics
- **Pagination & Filtering**: Efficient data retrieval with flexible filtering options
- **Quality Control**: Track operator assignments and stage completion times

### 🧪 Simulator
- **Simulation Configurations**: Define various simulation scenarios
- **Run Management**: Queue and monitor simulation executions
- **Results Analysis**: Store and retrieve simulation metrics and anomalies
- **Pagination & Filtering**: Filter simulations by type, status, and configuration

## Quick Start

### Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the development server**:
```bash
python backend/main.py
```

Or using uvicorn directly:
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

3. **Access the API**:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- OpenAPI Schema: http://localhost:8000/openapi.json

## API Endpoints

### Configurator (`/api/configurator`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/battery-configs` | Create battery configuration |
| GET | `/battery-configs` | List all configurations |
| GET | `/battery-configs/{id}` | Get specific configuration |
| PATCH | `/battery-configs/{id}` | Update configuration |
| DELETE | `/battery-configs/{id}` | Soft delete configuration |
| POST | `/system-parameters` | Create system parameters |
| GET | `/system-parameters/{config_id}` | Get parameters for config |

### Manufacturing (`/api/manufacturing`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/stages` | Create manufacturing stage |
| GET | `/stages` | List stages (paginated, filterable) |
| GET | `/stages/{id}` | Get specific stage |
| PATCH | `/stages/{id}` | Update stage status/details |
| POST | `/batches` | Create production batch |
| GET | `/batches` | List all batches |
| GET | `/batches/{id}` | Get specific batch |

**Pagination & Filtering Parameters:**
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)
- `batch_id`: Filter by batch ID
- `stage`: Filter by manufacturing stage
- `status`: Filter by stage status

### Simulator (`/api/simulator`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/configs` | Create simulation configuration |
| GET | `/configs` | List all configurations |
| GET | `/configs/{id}` | Get specific configuration |
| POST | `/runs` | Create/queue simulation run |
| GET | `/runs` | List runs (paginated, filterable) |
| GET | `/runs/{id}` | Get specific run |
| PATCH | `/runs/{id}` | Update run status/progress |
| POST | `/results` | Create simulation results |
| GET | `/results/{run_id}` | Get results for a run |

**Pagination & Filtering Parameters:**
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)
- `config_id`: Filter by configuration ID
- `status`: Filter by run status
- `simulation_type`: Filter by simulation type

## API Examples

### Create Battery Configuration

```bash
curl -X POST "http://localhost:8000/api/configurator/battery-configs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "BESS-720V-200Ah",
    "nominal_voltage": 720.0,
    "capacity": 200.0,
    "min_soc": 10.0,
    "max_soc": 90.0,
    "max_charge_current": 1779.0,
    "max_discharge_current": 1779.0
  }'
```

### List Manufacturing Stages (Filtered & Paginated)

```bash
curl "http://localhost:8000/api/manufacturing/stages?page=1&page_size=10&status=in_progress"
```

### Create Simulation Run

```bash
curl -X POST "http://localhost:8000/api/simulator/runs" \
  -H "Content-Type: application/json" \
  -d '{
    "config_id": 1,
    "notes": "Testing charge-discharge cycle"
  }'
```

### List Simulations (Filtered)

```bash
curl "http://localhost:8000/api/simulator/runs?page=1&page_size=20&status=completed&simulation_type=charge_discharge"
```

## Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── routers/                # API route handlers
│   ├── configurator.py     # Configurator endpoints
│   ├── manufacturing.py    # Manufacturing endpoints
│   └── simulator.py        # Simulator endpoints
├── schemas/                # Pydantic models
│   ├── configurator.py     # Configuration schemas
│   ├── manufacturing.py    # Manufacturing schemas
│   └── simulator.py        # Simulator schemas
├── services/               # Business logic layer
│   ├── configurator.py     # Configuration service
│   ├── manufacturing.py    # Manufacturing service
│   └── simulator.py        # Simulator service
└── models/                 # Database models (future)
```

## Data Models

### Manufacturing Stages
- `cell_assembly`: Battery cell assembly
- `module_assembly`: Module-level assembly
- `rack_assembly`: Rack integration
- `initial_testing`: First-stage testing
- `quality_control`: QC inspection
- `calibration`: System calibration
- `final_inspection`: Final QC check
- `packaging`: Packaging for shipment
- `shipped`: Shipped to customer

### Simulation Types
- `charge_discharge`: Charge-discharge cycle analysis
- `fault_detection`: Fault scenario simulation
- `thermal_analysis`: Temperature behavior study
- `degradation`: Battery degradation modeling
- `load_profile`: Load profile testing
- `optimization`: Performance optimization

## Development

### Running Tests

```bash
pytest backend/tests/
```

### Code Quality

Format code with black:
```bash
black backend/
```

Type checking with mypy:
```bash
mypy backend/
```

## Future Enhancements

- [ ] Database integration (SQLAlchemy + PostgreSQL)
- [ ] Authentication & authorization (JWT tokens)
- [ ] WebSocket support for real-time simulation updates
- [ ] Data export endpoints (CSV, Excel)
- [ ] Advanced analytics and reporting
- [ ] Integration with actual BESS data from CSV files

## License

MIT License - see LICENSE file for details
