# Model Tiers and Recommendation Judgment

## Current tier rule

The catalogue in `backend/main.py` labels models as `small`, `mid`, or `flagship`. The optimizer maps the user's `economy`, `balanced`, or `frontier` preference to those global labels. This is a coarse product heuristic, not a validated quality benchmark.

## Task types supported

`chat`, `classification`, `summarization`, `code`, `rag`, and `agentic` are accepted by the API. At present, the tier filter is shared across task types; it does not apply a different benchmark threshold per task. The application explains that task-specific performance requires testing.

## Evidence sources to use when validating placements

These public provider and benchmark references are starting points, not proof that every current catalogue row has been ranked correctly:

- Artificial Analysis model intelligence and price comparisons: https://artificialanalysis.ai/
- LMSYS Chatbot Arena: https://lmarena.ai/
- SWE-bench Verified (coding): https://www.swebench.com/
- MTEB (embedding/retrieval-related tasks): https://huggingface.co/spaces/mteb/leaderboard
- Provider model documentation: OpenAI https://developers.openai.com/api/docs/models ; Anthropic https://docs.anthropic.com/ ; Google https://ai.google.dev/gemini-api/docs/models ; Mistral https://docs.mistral.ai/ ; DeepSeek https://api-docs.deepseek.com/ ; Groq https://console.groq.com/docs/models ; Together https://docs.together.ai/

## Judgment and limitations

The `tier` labels currently stored in `MODEL_CATALOG` are internal assumptions and should not be interpreted as an independent benchmark result. Cross-provider comparisons are especially uncertain because task quality, latency, context length, tool use, and model version differ. For production, create a per-task evidence matrix with benchmark name, benchmark date, exact model version, score, and a short rationale. For a customer's actual workload, run an offline evaluation set before switching models. A cheaper model is not automatically equivalent in quality.
