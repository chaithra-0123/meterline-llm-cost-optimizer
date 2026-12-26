# Pricing Sources

**Snapshot date recorded in the backend:** `2026-12-23` (the `PRICING_DATE` constant). The model catalogue is a manually maintained prototype snapshot, not a live pricing feed. Prices can change by region, service tier, context length, cached-token mode, and batch eligibility. Do not present these values as a current provider quote until each exact model row has been rechecked against the provider's official page.

All backend prices are expressed in USD per 1 million tokens. `backend/main.py` is the source of truth for the numeric values currently used by the calculator.

## Official provider pages

- OpenAI API pricing: https://developers.openai.com/api/docs/pricing/
- Anthropic API pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Google Gemini API pricing: https://ai.google.dev/gemini-api/docs/pricing
- Mistral API pricing: https://docs.mistral.ai/inference/pricing
- DeepSeek API pricing: https://api-docs.deepseek.com/quick_start/pricing/
- Groq model catalogue/pricing: https://console.groq.com/docs/models
- Together AI pricing: https://www.together.ai/pricing

## Catalogue snapshot in code

The following input/output values are the configured application values (USD/1M tokens), not a statement that they were independently verified on the snapshot date.

| Provider | Model ID | Input | Output | Pricing reference |
|---|---|---:|---:|---|
| OpenAI | `gpt-5.4` | 2.50 | 15.00 | OpenAI pricing page above |
| OpenAI | `gpt-5.2` | 1.75 | 14.00 | OpenAI pricing page above |
| Anthropic | `claude-opus-4-6` | 2.50 | 12.50 | Anthropic pricing page above |
| Anthropic | `claude-sonnet-4-6` | 1.50 | 7.50 | Anthropic pricing page above |
| Anthropic | `claude-haiku-4-5` | 0.50 | 2.50 | Anthropic pricing page above |
| Google | `gemini-3-flash-preview` | 0.50 | 3.00 | Gemini pricing page above |
| Mistral | `mistral-large-4` | 0.70 | 2.10 | Mistral pricing page above |
| Mistral | `mistral-small-4` | 0.15 | 0.60 | Mistral pricing page above |
| Mistral | `ministral-3-3b` | 0.10 | 0.10 | Mistral pricing page above |
| DeepSeek | `deepseek-v4-pro` | 1.32 | 3.96 | DeepSeek pricing page above |
| DeepSeek | `deepseek-flash` | 0.30 | 1.20 | DeepSeek pricing page above |
| Groq | `openai/gpt-oss-120b` | 0.33 | 0.71 | Groq docs above |
| Groq | `qwen/qwen3.8-27b` | 0.80 | 4.00 | Groq docs above |
| Groq | `openai/gpt-oss-20b` | 0.17 | 0.36 | Groq docs above |
| Together | `deepseek-ai/DeepSeek-V4.1-Flash-1214` | 0.24 | 0.96 | Together pricing above |
| Together | `MiniMaxAI/MiniMax-M3.1-Flash` | 0.15 | 0.60 | Together pricing above |
| Together | `inkling-ai/inkling-2-small` | 0.30 | 1.00 | Together pricing above |

## Cache and batch assumptions

- The current catalogue only exposes `cached_input` for entries that explicitly include it in `MODEL_CATALOG`. The current model catalogue contains a cached-input rate only for some entries; do not infer cache pricing for the others.
- The current engine uses a 50% batch discount for OpenAI eligible traffic. This should be checked against the exact current OpenAI Batch API terms before production use.
- The engine assumes a further flat 20% committed-capacity discount as required by the assignment. This is a Meterline scenario assumption, not a provider list price.

## Required maintenance before submission

Re-open each official pricing page, confirm the exact model ID and input/output/cache/batch rates, record the actual check date per model, and update `MODEL_CATALOG` and this document together. If a price cannot be verified, remove the model from the selectable catalogue rather than inventing a price.
