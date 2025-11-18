-- Initialize BESS database

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes will be handled by SQLAlchemy models
-- This file can be extended with additional initialization scripts

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE bess_db TO bess_user;
