# Meterline – Pricing Sources

## 1. Overview

Meterline maintains a model pricing catalogue to estimate monthly LLM API costs.

All prices below are in USD per 1 million tokens.

- Input price: Cost of input tokens.
- Output price: Cost of generated output tokens.
- Cached input price: Discounted input token price where supported.

These are the prices configured in the application, not independently verified live quotations. Provider prices can change.

## 2. Model Pricing Catalogue

| Provider | Model | Input ($) | Output ($) |
|---|---|---:|---:|
| OpenAI | GPT-5.4 | 2.50 | 15.00 |
| OpenAI | GPT-5.2 | 1.75 | 14.00 |
| Anthropic | Claude Opus 4.6 | 2.50 | 12.50 |
| Anthropic | Claude Sonnet 4.6 | 1.50 | 7.50 |
| Anthropic | Claude Haiku 4.5 | 0.50 | 2.50 |
| Google | Gemini 3 Flash | 0.50 | 3.00 |
| Mistral | Mistral Large 4 | 0.70 | 2.10 |
| Mistral | Mistral Small 4 | 0.15 | 0.60 |
| Mistral | Ministral 3 3B | 0.10 | 0.10 |
| DeepSeek | DeepSeek V4 Pro | 1.32 | 3.96 |
| DeepSeek | DeepSeek Flash | 0.30 | 1.20 |
| Groq | GPT OSS 120B | 0.33 | 0.71 |
| Groq | Qwen 3.8 27B | 0.80 | 4.00 |
| Groq | GPT OSS 20B | 0.17 | 0.36 |
| Together AI | DeepSeek V4.1 Flash | 0.24 | 0.96 |
| Together AI | MiniMax M3.1 Flash | 0.15 | 0.60 |
| Together AI | Inkling 2 Small | 0.30 | 1.00 |

## 3. Official Pricing References

### OpenAI
https://developers.openai.com/api/docs/pricing/

https://developers.openai.com/api/docs/models/gpt-5.4

### Anthropic
https://platform.claude.com/docs/en/about-claude/pricing

### Google
https://ai.google.dev/gemini-api/docs/pricing

### Mistral
https://docs.mistral.ai/inference/pricing

### DeepSeek
https://api-docs.deepseek.com/quick_start/pricing/

### Groq
https://console.groq.com/docs/models

https://console.groq.com/docs/model/qwen/qwen3.8-27b

### Together AI
https://www.together.ai/pricing

## 4. Cost Calculation

Meterline calculates monthly costs using:

Input cost:

`(Monthly Requests × Input Tokens × Input Price) / 1,000,000`

Output cost:

`(Monthly Requests × Output Tokens × Output Price) / 1,000,000`

Total monthly cost:

`Input Cost + Output Cost`

## 5. Pricing Maintenance

- Pricing is maintained in `backend/main.py` under `MODEL_CATALOG`.
- Each model contains its provider, model name, input price, output price, quality tier, and pricing source.
- Prices should