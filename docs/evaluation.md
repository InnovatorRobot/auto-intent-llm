# Evaluation

## Metrics

All metrics are computed on the **hand-written test set** (`data/curated/test.jsonl`), 200 examples, written separately from any synthetic data.

- **Intent accuracy** — fraction where predicted intent matches gold intent.
- **Slot F1** — set-based F1 over `(slot_key, slot_value)` pairs per example, micro-averaged.
- **JSON validity** — fraction of outputs that parse as JSON and conform to the schema.
- **Exact match** — fraction where the full prediction equals the gold output verbatim.
- **Latency** — wall-clock ms from request to response. Median and p95.

## Backends evaluated

Each backend implements the same `IntentModel.predict(text) -> dict` interface, so all results are apples-to-apples.

| Backend | Description |
|---|---|
| `hf_zeroshot` | Qwen 2.5 1.5B-Instruct, FP16, schema in system prompt, no examples |
| `hf_fewshot` | Same as above plus 5 in-context examples |
| `hf_zeroshot_grammar` | Zero-shot but with outlines-style JSON-mode forcing |
| `hf_lora_fp16` | Base + trained LoRA adapter, FP16 |
| `llamacpp_q8` | Merged model, GGUF Q8_0 via llama.cpp |
| `llamacpp_q4` | Merged model, GGUF Q4_K_M via llama.cpp |
| `llamacpp_q4_grammar` | Q4_K_M + GBNF grammar (the recommended config) |

## Results

<!-- TODO: filled in by `make eval` -->

| Backend | Intent acc | Slot F1 | JSON valid | Exact match | Median latency | p95 latency | Size |
|---|---|---|---|---|---|---|---|
| `hf_zeroshot` | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | 3.1 GB |
| `hf_fewshot` | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | 3.1 GB |
| `hf_zeroshot_grammar` | _tbd_ | _tbd_ | **1.00** | _tbd_ | _tbd_ | _tbd_ | 3.1 GB |
| `hf_lora_fp16` | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | 3.1 GB |
| `llamacpp_q8` | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | 1.7 GB |
| `llamacpp_q4` | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | _tbd_ | 1.1 GB |
| `llamacpp_q4_grammar` | _tbd_ | _tbd_ | **1.00** | _tbd_ | _tbd_ | _tbd_ | 1.1 GB |

## Synthetic vs hand-written gap

We report the same metrics on the synthetic validation set and the hand-written test set, on the same model. The gap is the most honest signal of how well the model generalizes outside its training distribution.

| Split | Intent acc | Slot F1 |
|---|---|---|
| Synthetic val (200) | _tbd_ | _tbd_ |
| Hand-written test (200) | _tbd_ | _tbd_ |
| **Gap** | _tbd_ | _tbd_ |

## Per-intent breakdown

<!-- TODO -->

A confusion matrix and per-intent F1 are produced by `make eval` and saved to `eval/results/per_intent.json`.

## How to reproduce

```bash
make eval
# results land in eval/results/<backend>.json
# the table above is regenerated from those files
```
