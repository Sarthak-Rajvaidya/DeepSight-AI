-- For a native PostgreSQL install:  psql -U postgres -f database/create_database.sql
CREATE USER deepsight WITH PASSWORD 'deepsight_dev';  -- change outside local development
CREATE DATABASE deepsight OWNER deepsight;
CREATE DATABASE deepsight_test OWNER deepsight;       -- wiped by the test suite
