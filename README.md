# Daily Brew

A two-product cold brew storefront and a working customer assistant for a fictional coffee brand. This submission implements Parts A and B. The candidate selected the storefront to demonstrate how two products share one template.

## Run the demo

From this folder, run `python app.py` with Python 3.9 or newer, then open **http://127.0.0.1:8765/**. No package installation is needed. The storefront, benchmark explorer, and direct support routes work immediately with the checked-in data. The Benchmark page includes every measured answer, its rubric and its grade. Free-form model answers require the model server below.

**Full live demo on Windows x64:** run `python launch.py` in place of `python app.py`. Open the same address once it is printed. The launcher starts both services. The first launch downloads approximately 1 GB and verifies both downloads against SHA-256 digests. Download time depends on the connection. Later launches reuse the cache. Keep the terminal open during recording. On the original demo computer, double-click **Start Daily Brew.cmd** to reuse the already-downloaded model in the sibling work folder. If the storefront is running, the shortcut opens it.

**Other platforms or an existing compatible provider:** run an OpenAI-compatible chat-completions server and set `BREW_MODEL_URL` and `BREW_MODEL` in the environment before running `python app.py`. Set `BREW_API_KEY` only if the provider needs it. See `.env.example` for variable names. Python reads the environment directly. To reproduce the recorded test, use the local model and settings in `launch.py`. Stop foreground servers with Ctrl+C.

## What to open

- **Shop** at `/` and `/?product=hazelnut`. Each product has its own JSON, image, price, ingredients, serving guide, three benefits, four FAQs and sample reviews. `public/store.js` renders both. The bag persists per browser and calculates the active two-pack discount.
- **Brew Buddy** at `/buddy.html`. Ask a question and inspect the selected route, source IDs, token usage and elapsed time. The order handoff asks the customer to contact support. It does not claim to have created a support ticket.
- **Benchmark** at `/benchmark.html`. Compare the two strategies and select any question to inspect the original answer, rubric and review. The figures come from a saved evaluation. The chat page calls the live backend.
- **Recording guide** in [WALKTHROUGH.md](WALKTHROUGH.md). Review the outputs yourself before presenting them.

## Evaluation results

<!-- scores:start -->

| Version | Mean input tokens | Mean output tokens | Mean latency (s) | Good / 15 | Projected ₹ / 1,000 |
|---|---:|---:|---:|---:|---:|
| Baseline | 830.1 | 34.6 | 2.64 | 8 | 19.37 |
| Optimized | 120.1 | 11.9 | 1.97 | 12 | 3.36 |

Qwen2.5-1.5B-Instruct Q4_K_M, served locally via llama.cpp. One alternating pass, 15 questions per version. Grades are a Codex review against the prewritten rubric.

¹ Illustrative hosted rates: ₹20 per million input tokens and ₹80 per million output tokens. Projected ₹/1,000 = (mean input × 20 + mean output × 80) / 1,000. Local API fees were ₹0 for both runs. Hardware and electricity are excluded.

<!-- scores:end -->

The 15 questions include two health questions, two Hinglish questions, an angry customer, a sports question and an unknown farm of origin. The baseline keeps the starter’s full-KB prompt. Both versions use the same local Qwen model, temperature 0, context window 4,096, and output cap of 144 tokens. Baseline and optimized runs alternate order per question. Timing starts in each answer function and ends on receipt of the response. It includes prompt assembly and model inference where used. Model startup and the optimized index's one-time initialization are excluded. llama.cpp can reuse prompt prefixes. These are timings from one machine and one pass.

Token counts are the model server's prompt and completion usage. A direct reply consumes zero model tokens. The price scenario uses explicit illustrative rates to show the effect of lower token volume. The experiment incurred zero provider fees. No external API key was used.

The first run exposed a wrong free-delivery answer for a ₹700 cart in both versions. Those raw records are preserved under `eval/first-run/`. In the final version a delivery-fee route reads the threshold and fee from kb-012 and compares a single stated subtotal using decimal arithmetic. The model still answers general policy questions. The final test reuses the development questions, so it measures improvement on this set. A fresh held-out set is needed to estimate generalization.

## How it works

- `kb/` contains the five supplied entries and eleven original entries. The full-KB loader sorts them in ID order.
- `baseline.py` retains the starter's load, format, call, measure and save flow. The provider adapter uses Python's standard HTTP library. `buddy.py` shares that provider adapter and prompt.
- The optimized version indexes distinctive words in each entry with inverse-document-frequency weights. Each ordinary question sends up to two entries with the largest weighted overlap. A small alias map covers wording such as “kholne” and “chalega”. This approach suits a 16-entry guide and can run locally without an embedding service.
- Health referrals, order status, damage reports and supported delivery-fee calculations use direct replies. An empty retrieval returns an uncertainty response. Word overlap and pattern matching have limited coverage. Review quality by question in the explorer.
- Product-specific copy lives in `public/data/classic.json` and `hazelnut.json`. `offer.json` sets the discount and offset-aware start and exclusive end. The browser rechecks validity while the page is open. The offer applies at two or more packs, and the displayed total excludes delivery.
- The store is a local demonstration with fictional reviews and a browser-only bag. The Python server binds to loopback. It serves files only from `public/`.

## Repeat the checks

Run these from the repository root with the local model already listening on port 18183.

```sh
python -m unittest test_routing
python baseline.py
python evaluate.py
```

The last command writes both result files and a run record. Grade the new answers against `eval/expected.md`, update the booleans and notes in `eval/grades.json`, then update its SHA-256 values to the hashes of the reviewed result files. Run `python eval/report.py` to refresh the README table and benchmark explorer. The script rejects a result file that no longer matches its review. On Windows, `Get-FileHash results_*.json` prints the hashes. Keep the original results in version control to compare runs.

Headless Edge verification exercised both products, images, the bag discount and total, a FAQ, the 375 px layout, offer start/end boundaries and an actual assistant response. See `AI_NOTES.md` for regression examples and `ai-logs/` for selected session transcripts and image prompts.

## With another week

Collect a held-out set of anonymized customer questions, including mixed Hindi/English phrasing and multiple intents. Have two reviewers grade every answer independently, prioritizing medical referrals and unsupported product claims. Track latency percentiles across cold and warm runs. For a live store, validate JSON against a schema, preview both variants with a simulated clock, and retain the previous static release for rollback. Recalculate promotions and payment totals on the checkout server.

For another market, keep brewing and storage facts shared and supply market-specific delivery policies, prices, currencies and locales in separate data files. Select the market before retrieval and format prices with the local currency. Evaluate Arabic and English queries against Dubai-specific expected answers.

The local runtime comes from [llama.cpp release b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171). The model is [Qwen2.5-1.5B-Instruct Q4_K_M](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF). Project source and generated product assets are kept separate from the downloaded runtime and model weights.
