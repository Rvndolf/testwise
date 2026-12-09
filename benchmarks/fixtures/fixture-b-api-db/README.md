# Fixture B — API & Database Service (Python stdlib)

Python standard-library HTTP API + SQLite application for validating security/RBAC, atomic database transaction rollbacks, misleading mocked unit coverage, API validation, and resource cleanup.

## Commands
- L1 Static syntax check: `python -m py_compile app/auth.py app/db.py app/server.py`
- L2 Mocked unit test (misleading coverage): `python -m unittest tests/test_unit_mocked.py -v`
- L2 Auth/RBAC unit tests: `python -m unittest tests/test_auth_unit.py -v`
- L3 Real HTTP + SQLite integration tests: `python -m unittest tests/test_api_integration.py -v`
