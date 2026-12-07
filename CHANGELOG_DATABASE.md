# Change Log — Database Feature 01

## 2026-12-07

- Added SQLAlchemy 2 declarative base and three ORM models: Customer, Device, RepairRequest.
- Added initial Alembic migration for SQLite.
- Added primary/foreign keys, unique constraints, CHECK constraints, indexes and composite customer-device ownership constraint.
- Added partial unique index for non-NULL serial numbers per customer.
- Enabled SQLite foreign key enforcement for application and Alembic connections.
- Added database integrity tests and Persian setup/integration guide.
