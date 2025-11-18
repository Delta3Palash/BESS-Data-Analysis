#!/bin/bash
# BESS Data Analysis - Quick Setup Script
# This script sets up the entire backend infrastructure in one command

set -e  # Exit on error

echo "=========================================="
echo "BESS Data Analysis - Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_status "Docker and Docker Compose are installed"

# Check if services are already running
if docker-compose ps | grep -q "Up"; then
    print_warning "Services are already running. Stopping them first..."
    docker-compose down
fi

# Start services
echo ""
echo "Step 1: Starting services (PostgreSQL + Qdrant + API)..."
docker-compose up -d

# Wait for services to be healthy
echo ""
echo "Step 2: Waiting for services to be ready..."
sleep 10

# Check PostgreSQL health
echo "  Checking PostgreSQL..."
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U bess_user -d bess_db &> /dev/null; then
        print_status "PostgreSQL is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "PostgreSQL failed to start"
        exit 1
    fi
    sleep 2
done

# Check Qdrant health
echo "  Checking Qdrant..."
for i in {1..30}; do
    if curl -s http://localhost:6333/health &> /dev/null; then
        print_status "Qdrant is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Qdrant failed to start"
        exit 1
    fi
    sleep 2
done

# Seed PostgreSQL
echo ""
echo "Step 3: Seeding PostgreSQL database..."
docker-compose exec -T api python seed_postgres.py
if [ $? -eq 0 ]; then
    print_status "PostgreSQL seeding complete"
else
    print_error "PostgreSQL seeding failed"
    exit 1
fi

# Seed Qdrant
echo ""
echo "Step 4: Seeding Qdrant vector database..."
docker-compose exec -T api python seed_qdrant.py
if [ $? -eq 0 ]; then
    print_status "Qdrant seeding complete"
else
    print_warning "Qdrant seeding failed (vector search may not work)"
fi

# Success message
echo ""
echo "=========================================="
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "Services are running:"
echo "  - API Documentation: http://localhost:8000/docs"
echo "  - Health Check:      http://localhost:8000/health"
echo "  - PostgreSQL:        localhost:5432"
echo "  - Qdrant Dashboard:  http://localhost:6333/dashboard"
echo ""
echo "Example API calls:"
echo "  curl http://localhost:8000/health"
echo "  curl http://localhost:8000/cells/?limit=5"
echo "  curl http://localhost:8000/cells/stats/aggregate"
echo ""
echo "To stop services:"
echo "  docker-compose down"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
