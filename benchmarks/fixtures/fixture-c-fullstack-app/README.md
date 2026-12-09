# Fixture C — Cross-Layer Fullstack Task App (Python + Node.js)

Lightweight fullstack application with UI (`static/index.html`, `static/app.js`), HTTP backend (`app/server.py`), and SQLite persistence (`app/db.py`) for validating E2E selection and cross-layer contract defects.

## Commands
- L1 Static syntax checks: `python -m py_compile app/db.py app/server.py` and `node --check static/app.js`
- L2 Unit tests: `python -m unittest tests/test_unit.py -v`
- L3 API + DB integration tests: `python -m unittest tests/test_api_integration.py -v`
- L4 Cross-layer E2E workflow: `python -m unittest tests/test_e2e_workflow.py -v`
