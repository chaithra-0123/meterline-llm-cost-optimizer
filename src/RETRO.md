# Meterline – Project Retrospective

## 1. What Went Well

- Successfully developed a full-stack application using React, TypeScript, Python, and FastAPI.
- Implemented workload analysis and monthly cost calculations.
- Built an optimization engine with multiple savings strategies.
- Integrated SQLite for report and lead storage.
- Added workload extraction from plain-English descriptions.
- Successfully created and executed automated backend tests.
- Improved input validation and lead submission protection.

## 2. Challenges Faced

### Cost Calculation
Understanding token-based pricing and calculating input and output costs accurately required careful implementation.

### Model Optimization
Comparing model quality requirements with pricing was challenging.

### AI Intake
External AI requests experienced service availability and timeout issues. A local rule-based fallback was implemented to maintain functionality.

### Backend Testing
Initial Python import-path and virtual environment issues prevented tests from running. These were resolved by installing dependencies in the backend virtual environment and running pytest through Python.

## 3. What Could Be Improved

- Integrate a reliable live LLM service for workload extraction.
- Expand automated testing for optimization scenarios.
- Improve production-grade rate limiting.
- Add email notifications for business enquiries.
- Improve deployment monitoring and error handling.
- Validate pricing data against official provider sources.

## 4. Key Learnings

- Full-stack application development.
- REST API development with FastAPI.
- React and TypeScript integration.
- Python data validation using Pydantic.
- SQLite database operations.
- Token-based cost calculations.
- Automated testing with Pytest.
- Debugging and API integration.

## 5. Next Steps

- Complete remaining assignment requirements.
- Add continuous integration.
- Complete pricing and model documentation.
- Deploy the application.
- Test production functionality.
- Publish the public GitHub repository.