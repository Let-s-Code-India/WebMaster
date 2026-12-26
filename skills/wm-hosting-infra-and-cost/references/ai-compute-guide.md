# AI compute guide

Quotas, hardware and prices below change often. Verify every number on the provider's own site before planning.

## Contents
1. Choosing the route
2. Kaggle notebooks
3. Google Colab
4. Pay-per-use GPU clouds
5. Hosted LLM APIs
6. Break-even: API versus self-hosting
7. Guardrails for AI features on websites

## 1. Choosing the route

| Goal | Route |
|---|---|
| Learn, prototype, fine-tune small models | Kaggle or Colab notebooks |
| Train once and serve cheaply | Train in notebooks or a GPU cloud, export weights, serve on a small GPU or CPU host (or use an API) |
| Add AI features to a website quickly | Hosted LLM API with spend caps |
| Steady high-volume inference | Compare API costs with a dedicated GPU or inference host |
| Image or video generation inside a product | Hosted model APIs or a GPU cloud; keep a slot and say so if none is available |

## 2. Kaggle notebooks

What they are: hosted notebooks with optional GPU and TPU accelerators under a weekly quota (check the Kaggle site for current accelerator types, quota hours and session limits).

Good for: training and fine-tuning experiments, data exploration, benchmarking, competitions, reproducible runs from a script.

How to use accelerators:
1. Create a notebook, open settings, choose an accelerator (GPU or TPU); some features such as internet access or accelerators may require account verification.
2. Add data through Kaggle Datasets or enable internet if you need to download from elsewhere (check terms).
3. Write code to checkpoint regularly to the working output folder; sessions are time-limited and can be reclaimed.
4. Use "Save and run all" (commit) for long runs so execution continues without your browser; outputs are saved with the version.
5. Automate with the official Kaggle command-line client and API: push a notebook, check status, download outputs. Your own machine or CI can orchestrate runs this way without tunnelling into the notebook.
6. Download weights and metrics, then serve the model elsewhere.

Limits and rules: quotas reset on a schedule; sessions end; storage is limited; not a production host. Do not expose public endpoints, run miners, or tunnel traffic into a notebook; read and follow the platform terms. TPU work usually means JAX or TensorFlow code paths; confirm library support.

## 3. Google Colab

What it is: hosted notebooks with a free tier (no guaranteed hardware, usage limits and idle disconnects) and paid plans that use compute units for faster GPUs and longer sessions (check current plan names, units and prices).

Tips: mount cloud storage for persistence; save checkpoints often; keep notebooks reproducible (pinned requirements); treat sessions as disposable; for long jobs consider a paid plan or a GPU cloud; do not rely on Colab for always-on services; follow the terms about allowed use.

## 4. Pay-per-use GPU clouds

Providers such as serverless GPU platforms, GPU marketplaces and large clouds bill by the second or hour. Compare GPU type, VRAM, cold-start behaviour, storage and egress, idle billing and region. Use spot or interruptible instances for training with checkpoints; use serverless GPUs for spiky inference.

## 5. Hosted LLM APIs

Pricing is per input and output token, sometimes with discounts for cached tokens and batch jobs, plus rate limits. Estimate: requests per month x (average input tokens x input price + average output tokens x output price). Control cost with prompt caching, shorter prompts, smaller models for simple tasks, response length limits, streaming, user-level quotas and a global monthly cap. Keep API keys on the server.

## 6. Break-even: API versus self-hosting

Compute both monthly costs for expected, high and low volume.

- API cost = monthly tokens x blended price per token.
- Self-host cost = (GPU or instance cost per hour x hours needed) + storage + egress + engineering time + idle capacity.
- Throughput matters: tokens per second per GPU at your batch size and quality target determines how many GPU hours you need.
- Self-hosting rarely wins at low or spiky volume; it can win at sustained high utilisation with a model you control.
- Include operations and monitoring effort in the self-host total.

## 7. Guardrails for AI features on websites

- Never call a model API from the browser with a real key; use a server endpoint with authentication, rate limits and per-user quotas.
- Treat user input and retrieved content as untrusted (prompt injection): constrain tools, validate outputs, never let model output run as code or SQL.
- Log prompts and outputs carefully without personal data; disclose AI use where appropriate.
- Provide fallbacks when the model is slow or unavailable and cap latency.
- Moderate content where your audience requires it; store only what you need.
