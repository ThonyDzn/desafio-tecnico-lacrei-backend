-- PostgreSQL initialization script for Lacrei Saúde
-- This runs on first container startup

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Set timezone
SET TIME ZONE 'America/Sao_Paulo';

-- The application will create tables via Django migrations
-- This file can be used for any additional database setup