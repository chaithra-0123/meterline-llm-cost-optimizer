# Meterline – Automated Testing

## 1. Testing Framework

- Framework: Pytest
- API testing: FastAPI TestClient
- Backend: Python

## 2. Running Tests

Open PowerShell:

```powershell
cd C:\Users\CSP\Desktop\meterline\backend
venv\Scripts\activate
python -m pytest tests -v
```

## 3. Test Coverage

The project currently contains 8 automated tests.

### Cost Engine Tests
- Verify monthly input and output cost calculations.
- Verify zero input token calculations.
- Verify zero output token calculations.
- Reject unknown models.
- Reject incorrect provider/model combinations.

### AI Intake Tests
- Reject descriptions that are too short.
- Accept valid workload descriptions.

### Optimization Test
- Verify optimization savings calculations.
- Verify the optimized cost is not negative.
- Check that the savings breakdown does not double-count savings.

## 4. Expected Result

All 8 tests should pass successfully.

```text
8 passed
```

## 5. Future Testing Improvements

- Add more workload validation tests.
- Test API error responses.
- Test lead submission and rate limiting.
- Test report creation and retrieval.
- Add frontend tests.
- Run automated tests through GitHub Actions.