# Automated Tests

Run from the repository root after installing backend dependencies:

```bash
pip install -r backend/requirements.txt
python -m pytest backend/tests -v
```

## Test inventory

| File | Coverage |
|---|---|
| `backend/tests/test_cost_engine.py` | Input/output token cost arithmetic, zero-token cases, invalid model, provider/model mismatch |
| `backend/tests/test_optimization.py` | Savings calculations, non-negative optimized cost, sequential lever accounting / no double-counting |
| `backend/tests/test_ai_intake.py` | Short-input rejection, local fallback parsing, successful structured result, provider failure fallback, invalid token and repeated-share schema values |
| `backend/tests/test_auth.py` | Account creation, exact 10-digit phone validation, password complexity, successful login, wrong-password rejection |

The repository contains at least 8 backend tests; the verified run for this source snapshot was **23 passed** using the available Python environment. The frontend `npm run lint` and `npm run build` commands are configured but could not be verified in this environment because `npm ci` timed out before dependencies were installed.

The cost engine uses deterministic arithmetic. The no-double-counting test checks the savings breakdown against the final optimized cost. AI validation tests exercise Pydantic constraints and fallback behavior; they do not call a paid provider.
