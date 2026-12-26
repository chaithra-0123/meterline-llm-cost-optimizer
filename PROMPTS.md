# AI Intake Prompts and Schema

## Purpose

The only LLM-assisted feature is plain-English workload extraction. Model selection, prices, and savings are deterministic Python code.

## System instruction used by the Gemini request

```text
You extract structured workload information for an LLM API cost estimator.
Return only JSON matching the supplied schema. Do not calculate prices or savings.
Do not invent missing values. Use null when the description does not provide a value.
Normalize provider names to: openai, anthropic, google, mistral, deepseek, groq, or together.
Normalize task_type to one of: chat, classification, summarization, code, rag, agentic.
Normalize quality to one of: economy, balanced, frontier.
Monthly requests and token counts must be non-negative integers within the schema limits.
repeated_input_share is a percentage from 0 to 100. batch_wait_hours is a number from 0 to 168.
The user will review and edit every extracted field before cost calculation.
```

## User prompt

The user-provided `description` is passed as the workload description, with a maximum length of 2,000 characters. The code does not ask the model to calculate costs or select recommendations.

## Output schema

The Pydantic `IntakeExtraction` schema in `backend/ai_intake.py` validates:

- `monthly_requests`: optional integer, 1 to 100,000,000
- `avg_input_tokens`, `avg_output_tokens`: optional integer, 0 to 10,000,000
- `provider`, `model`, `quality`, `task_type`: optional strings
- `repeated_input_share`: optional integer, 0 to 100
- `batch_wait_hours`: optional number, 0 to 168

Missing values are listed for user review. If Gemini is not configured, returns invalid data, or raises an error, the endpoint uses the local parser. The UI explains that the fallback was used and asks the user to review fields.

## Why this design

The schema bounds numeric values and prevents generated estimates from silently becoming cost outputs. A local parser keeps the core product usable without an API key. The prompt intentionally says not to invent unknown values. The extraction prompt and output schema are kept separate from the deterministic pricing engine.

## Limitations

The current client form maps a single extracted workload into the first line. Multi-workload narrative splitting, explicit inferred-field badges, and a robust model-catalogue match need additional implementation. The user must verify the fields before submitting.
