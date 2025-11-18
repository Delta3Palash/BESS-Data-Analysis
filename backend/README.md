# BESS Data Analysis - Backend API

Complete backend infrastructure for Battery Energy Storage System (BESS) data analysis with PostgreSQL, Qdrant vector search, and FastAPI.

## Features

- **PostgreSQL Database**: Structured storage for BMU, SBMU, and rack measurements
- **Qdrant Vector Search**: Semantic search capabilities using embeddings
- **FastAPI REST API**: Modern, fast API with automatic documentation
- **Automatic Migrations**: Alembic for database schema management
- **Seed Scripts**: One-command data ingestion from CSV files
- **Docker Support**: Complete containerized setup
- **No Required Environment Variables**: Sensible defaults for immediate use

## Quick Start

### Option 1: Docker (Recommended for Production)

1. **Start all services**:
   ```bash
   docker-compose up -d
   ```

2. **Seed the database**:
   ```bash
   # Wait for services to be healthy (~10 seconds)
   docker-compose exec api python seed_postgres.py
   docker-compose exec api python seed_qdrant.py
   ```

3. **Access the API**:
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health
   - PostgreSQL: localhost:5432
   - Qdrant: http://localhost:6333/dashboard

### Option 2: Local Development

1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Start services** (PostgreSQL and Qdrant):
   ```bash
   # From project root
   docker-compose up -d postgres qdrant
   ```

3. **Run migrations** (optional - tables are auto-created):
   ```bash
   alembic upgrade head
   ```

4. **Seed the database**:
   ```bash
   python seed_postgres.py
   python seed_qdrant.py
   ```

5. **Start the API**:
   ```bash
   python main.py
   # or
   uvicorn main:app --reload
   ```

## Data Seeding

### PostgreSQL Seeding

Loads CSV data into PostgreSQL:

```bash
python seed_postgres.py
```

This will:
- Load Task 1 CSV (4,915 BMU/SBMU measurements)
- Load Task 2 CSV (78,425 rack measurements)
- Create all necessary tables automatically
- Display progress and final statistics

Expected output:
```
BMU Measurements: 4,915
SBMU Measurements: ~59,000 (12 per BMU)
Rack Measurements: 78,425
Total Records: ~142,000
```

### Qdrant Seeding

Loads rack measurements with vector embeddings:

```bash
# Load all data
python seed_qdrant.py

# Load first 1000 records (for testing)
python seed_qdrant.py --limit 1000

# Custom batch size
python seed_qdrant.py --batch-size 200

# Run with test searches
python seed_qdrant.py --test
```

This will:
- Generate embeddings using sentence-transformers
- Create text representations of measurements
- Upload to Qdrant collection
- Enable semantic search

## API Endpoints

### Cell Measurements

- `GET /cells/` - List measurements with pagination and filters
  - Query params: `page`, `page_size`, `soc_min`, `soc_max`, `start_time`, `end_time`, `warnings_only`
- `GET /cells/{id}` - Get specific measurement
- `POST /cells/` - Create new measurement
- `PUT /cells/{id}` - Update measurement
- `DELETE /cells/{id}` - Delete measurement

### Analytics

- `GET /cells/stats/aggregate` - Aggregate statistics
  - Returns: count, avg/min/max SOC, voltage deviation, temperature, warning count
- `GET /cells/stats/warnings` - List warning conditions
- `GET /cells/stats/time-series` - Time-series data

### Vector Search

- `POST /search/vector` - Semantic search
  ```json
  {
    "query": "high voltage deviation with good state of charge",
    "limit": 10,
    "score_threshold": 0.5,
    "soc_min": 10,
    "soc_max": 100
  }
  ```
- `GET /search/collection-info` - Qdrant collection status

### General

- `GET /` - API information
- `GET /health` - Health check (database + Qdrant status)

## Configuration

All configuration has sensible defaults. Environment variables are **optional**.

### Environment Variables

Create `backend/.env` (optional):

```bash
# Database
DATABASE_URL=postgresql://bess_user:bess_password@localhost:5432/bess_db

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION_NAME=bess_cells

# API
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Default Configuration

If no `.env` file exists, these defaults are used:
- Database: PostgreSQL on localhost:5432
- Qdrant: localhost:6333
- API: 0.0.0.0:8000
- All services work out of the box with Docker Compose

## Database Schema

### BMU Measurements
- Timestamp, SOC, currents, voltages, temperatures
- Links to 12 SBMU measurements
- 4,915 records

### SBMU Measurements
- 12 Sub-BMUs per BMU measurement
- Charge/discharge current limits
- ~59,000 records

### Rack Measurements
- Aggregated cell metrics
- Voltage deviations, temperature ranges
- Warning condition flags
- 78,425 records

## Development

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Code Quality

```bash
# Format code
black .

# Lint
flake8 .

# Type checking
mypy .
```

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Connect to database
docker-compose exec postgres psql -U bess_user -d bess_db
```

### Qdrant Issues

```bash
# Check Qdrant status
curl http://localhost:6333/health

# View collections
curl http://localhost:6333/collections

# View logs
docker-compose logs qdrant
```

### Seeding Issues

**"File not found" error**:
- Ensure CSV files are in project root
- Check paths in `config.py`

**"Database connection refused"**:
- Start PostgreSQL: `docker-compose up -d postgres`
- Wait for health check to pass

**"Qdrant not available"**:
- Start Qdrant: `docker-compose up -d qdrant`
- Check port 6333 is not in use

## Production Deployment

1. **Update environment variables**:
   - Set strong database passwords
   - Configure CORS origins in `main.py`
   - Set `ENVIRONMENT=production`

2. **Use production database**:
   - Update `DATABASE_URL` to production database
   - Run migrations: `alembic upgrade head`

3. **Scale services**:
   - Use managed PostgreSQL (AWS RDS, etc.)
   - Deploy Qdrant separately or use Qdrant Cloud
   - Deploy API with Docker or cloud provider

4. **Security**:
   - Enable HTTPS
   - Set up authentication/authorization
   - Use secrets management
   - Configure firewall rules

## Performance

- **PostgreSQL**: Indexed on timestamp, SOC, voltage deviation
- **Qdrant**: HNSW index for fast vector search
- **API**: Pagination for large result sets
- **Batch Operations**: Efficient bulk inserts

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Review API docs: http://localhost:8000/docs
3. Verify health: http://localhost:8000/health
