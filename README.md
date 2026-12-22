# hermes-nodehelix

[NodeHelix](https://nodehelix.io) as a model provider for [Hermes Agent](https://github.com/NousResearch/hermes-agent). One key for DeepSeek, GLM and Seed chat models, through an OpenAI-compatible API.

This plugin is made by NodeHelix by Metatech, which runs the paid service. It is not affiliated with Nous Research.

Step-by-step guide: [Run Hermes Agent on DeepSeek](https://nodehelix.io/lp/hermes-agent-deepseek?utm_source=github&utm_medium=readme).

## Install

```bash
hermes plugins install MetatechID/hermes-nodehelix --enable
hermes model   # pick NodeHelix, paste your key, pick a model
```

Create a key at https://nodehelix.io/dashboard/ai. NodeHelix is prepaid and has no free tier, so add balance before the first request. Prices: https://nodehelix.io/pricing.md

## Models in the picker

| Model | Context (tokens) | Reasoning | Image input |
|---|---:|:---:|:---:|
| `deepseek-v4.1-flash` | 1,024,000 | yes | yes |
| `deepseek-v4.1-flash-economy` | 1,024,000 | yes | yes |
| `deepseek-v4-pro` | 1,024,000 | yes | |
| `glm-5.4` | 1,024,000 | yes | yes |
| `glm-5.3-flash` | 1,024,000 | | yes |
| `glm-5.2` | 1,024,000 | yes | |
| `seed-2.1-turbo` | 256,000 | | yes |
| `seed-2.0-pro` | 256,000 | | yes |
| `seed-2.0-code` | 262,144 | | yes |

All of them take tools. Hermes uses `deepseek-v4.1-flash-economy` for background work such as summaries.

## Settings

| Variable | |
|---|---|
| `NODEHELIX_API_KEY` | Required. Starts with `nh_sk_`. |
| `NODEHELIX_BASE_URL` | Optional. Defaults to `https://nodehelix.io/api/v1`. |

The plugin asks for up to 32,768 output tokens per reply, the most the API allows. If a request sends no value, the API stops at 4,096.

## What leaves your machine

- Hermes sends your prompts, tool definitions and results, attached images and `NODEHELIX_API_KEY` to `https://nodehelix.io/api/v1` (or your `NODEHELIX_BASE_URL`). It also reads the model list there.
- Usage is charged to your NodeHelix balance.
- NodeHelix does not store prompts or replies and does not train on them. It logs token counts and timestamps for billing. See the [privacy policy](https://nodehelix.io/privacy).
- The plugin itself opens no connections, reads no files, sends no telemetry and does not update itself.

## Known limits

- The picker list is fixed in each release. Other NodeHelix chat models work with `-m <model id>`.
- Hermes's reasoning effort setting is not sent, so each model uses its own default.

## Tests

```bash
PYTHONPATH=/path/to/hermes-agent python3 -m unittest discover -s tests
hermes plugins validate .
```

MIT licence. Help: support@nodehelix.io
