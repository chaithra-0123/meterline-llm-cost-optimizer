# Meterline – Model Quality Tiers

## 1. Overview

Meterline groups models into three quality tiers to help users compare cost and capability requirements.

These tiers are application-defined categories, not official provider rankings or independent benchmark results.

## 2. Tier Definitions

### Small
Designed for workloads where lower cost and speed are priorities.

Examples:
- GPT-5.2
- Claude Haiku 4.5
- Ministral 3 3B
- DeepSeek Flash
- GPT OSS 20B
- DeepSeek V4.1 Flash
- MiniMax M3.1 Flash
- Inkling 2 Small

### Mid
Designed for workloads requiring a balance between cost and capability.

Examples:
- Claude Sonnet 4.6
- Gemini 3 Flash
- Mistral Small 4
- Qwen 3.8 27B

### Flagship
Designed for workloads where advanced model capability is a priority.

Examples:
- GPT-5.4
- Claude Opus 4.6
- Mistral Large 4
- DeepSeek V4 Pro
- GPT OSS 120B

## 3. Quality Requirements

Meterline uses these quality requirements:

| Requirement | Minimum Model Tier |
|---|---|
| Economy | Small |
| Balanced | Mid |
| Frontier | Flagship |

## 4. Recommendation Logic

The optimization engine:

1. Reads the user's selected quality requirement.
2. Identifies models meeting the minimum tier.
3. Calculates the estimated cost of eligible models.
4. Selects the lowest-cost eligible model.
5. Displays model recommendations and estimated savings.

For frontier workloads, the current implementation retains the selected model.

## 5. Important Limitations

- Tier classifications are internal application assumptions.
- Models from different providers may have different capabilities.
- The system does not currently use independent benchmark scores.
- A lower-cost model is not automatically equivalent in quality.
- Users should validate recommended models against their real workloads.

## 6. Future Improvements

- Add independent benchmark information.
- Introduce task-specific model recommendations.
- Allow custom quality requirements.
- Add model capability comparisons.
- Regularly review model availability and classifications.