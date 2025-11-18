# BESS Data Analysis - Quick Start Guide

## One-Command Setup

```bash
./setup.sh
```

This will:
1. Start PostgreSQL, Qdrant, and the API
2. Seed the database with ~142,000 records
3. Create vector embeddings for semantic search
4. Verify all services are healthy

## Manual Setup

### 1. Start Services

```bash
docker-compose up -d
```

### 2. Seed Data

```bash
# PostgreSQL
docker-compose exec api python seed_postgres.py

# Qdrant (for vector search)
docker-compose exec api python seed_qdrant.py
```

### 3. Verify

```bash
curl http://localhost:8000/health
```

## Access Points

| Service | URL |
|---------|-----|
| API Docs | http://localhost:8000/docs |
| API Health | http://localhost:8000/health |
| Qdrant Dashboard | http://localhost:6333/dashboard |
| PostgreSQL | localhost:5432 (user: bess_user, db: bess_db) |

## Common Commands

### View Logs
```bash
docker-compose logs -f api
docker-compose logs -f postgres
docker-compose logs -f qdrant
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Re-seed Database
```bash
docker-compose exec api python seed_postgres.py
docker-compose exec api python seed_qdrant.py
```

## Example API Calls

### Get Health Status
```bash
curl http://localhost:8000/health
```

### List Cells
```bash
curl "http://localhost:8000/cells/?page=1&page_size=10"
```

### Get Warning Conditions
```bash
curl "http://localhost:8000/cells/?warnings_only=true&limit=10"
```

### Get Aggregate Statistics
```bash
curl "http://localhost:8000/cells/stats/aggregate"
```

### Semantic Search
```bash
curl -X POST "http://localhost:8000/search/vector" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "high voltage deviation with good state of charge",
    "limit": 5
  }'
```

### Filter by SOC Range
```bash
curl "http://localhost:8000/cells/?soc_min=10&soc_max=30&page_size=5"
```

### Get Specific Cell
```bash
curl "http://localhost:8000/cells/1"
```

## Troubleshooting

### Services Not Starting

```bash
# Check status
docker-compose ps

# View logs
docker-compose logs

# Restart services
docker-compose restart
```

### Database Connection Issues

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U bess_user -d bess_db

# Check tables
docker-compose exec postgres psql -U bess_user -d bess_db -c "\dt"
```

### Qdrant Not Working

```bash
# Check Qdrant health
curl http://localhost:6333/health

# View collections
curl http://localhost:6333/collections
```

### Port Conflicts

If ports 5432, 6333, or 8000 are already in use, edit `docker-compose.yml`:

```yaml
ports:
  - "5433:5432"  # Change 5432 to 5433
```

## Development Mode

### Run API Locally (without Docker)

```bash
cd backend
pip install -r requirements.txt
python main.py
```

This requires PostgreSQL and Qdrant to be running:
```bash
docker-compose up -d postgres qdrant
```

## Data Summary

After seeding:
- **BMU Measurements**: 4,915
- **SBMU Measurements**: ~59,000
- **Rack Measurements**: 78,425
- **Total Records**: ~142,000
- **Vector Embeddings**: 78,425

## Next Steps

1. Visit http://localhost:8000/docs for interactive API documentation
2. Try the example API calls above
3. Explore the Jupyter notebook: `BESS_Data_Analysis.ipynb`
4. Read the full documentation: `backend/README.md`

## Support

For detailed documentation, see:
- `README.md` - Project overview
- `backend/README.md` - Backend documentation
- API Docs - http://localhost:8000/docs
