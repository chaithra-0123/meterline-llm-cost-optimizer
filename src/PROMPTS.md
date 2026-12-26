# Meterline – AI Prompt Documentation

## 1. Purpose

This document describes the intended approach for converting natural-language workload descriptions into structured workload information.

## 2. Expected Input

Example:

"My company uses OpenAI GPT-4o for 200000 monthly API requests. Each request contains 1500 input tokens and generates 600 output tokens. We use it for chat conversations and require balanced quality."

## 3. Expected Structured Output

```json
{
  "provider": "openai",
  "model": "gpt-4o",
  "monthly_requests": 200000,
  "avg_input_tokens": 1500,
  "avg_output_tokens": 600,
  "task_type": "chat",
  "quality": "balanced"
}
```

## 4. Extraction Requirements

The extraction process should identify:

- AI provider.
- Model name.
- Monthly request volume.
- Average input tokens.
- Average output tokens.
- Task type.
- Quality requirement.
- Repeated input percentage.
- Batch processing availability.

## 5. Validation Requirements

- Reject descriptions shorter than 10 characters.
- Reject descriptions longer than 2000 characters.
- Validate numeric values.
- Identify missing information.
- Allow users to review extracted values.
- Never silently assume missing workload details.

## 6. Current Implementation

The current implementation uses local rule-based text extraction in `backend/ai_intake.py`.

It does not currently make a live LLM API call.

This fallback keeps workload intake functional without depending on an external AI service.

## 7. Future Improvements

- Integrate a reliable LLM provider.
- Use structured JSON output.
- Validate model names against the model catalogue.
- Improve extraction accuracy.
- Add automated tests for incomplete and ambiguous descriptions.