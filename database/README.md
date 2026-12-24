# Database

1. Create the databases: `docker compose up -d` **or** `psql -U postgres -f database/create_database.sql`
2. Create the tables: `cd backend && alembic upgrade head`

Migrations are in `migrations/versions/`. After changing a model:
`alembic revision --autogenerate -m "describe change"`, review the file, then `alembic upgrade head`.
