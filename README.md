# auto-intent-llm

**On-device automotive intent parser.** A small LLM, QLoRA-fine-tuned on automotive commands, 4-bit quantized, and served via `llama.cpp` — turns natural language ("make it warmer, play some jazz, navigate to the nearest charger") into structured JSON intents a vehicle could act on. Runs on a laptop.

<!-- TODO: replace with a real GIF of the dashboard reacting to commands -->
![demo](docs/img/demo.gif)


## Project structure
```
auto-intent-llm/
├── README.md
├── LICENSE
├── .gitignore
├── Makefile
├── requirements.txt
├── pyproject.toml
├── docs/
│   ├── design.md
│   ├── schema.md
│   ├── data.md
│   ├── training.md
│   └── evaluation.md
├── data/
│   ├── curated/
│   │   ├── seed.jsonl
│   │   └── test.jsonl
│   ├── synthetic/
│   ├── splits/
│   └── scripts/
│       ├── generate_synthetic.py
│       ├── validate.py
│       └── build_splits.py
├── training/
│   ├── configs/
│   │   └── qwen_r16.yaml
│   ├── scripts/
│   │   ├── train_lora.py
│   │   └── merge_lora.py
│   └── checkpoints/        # gitignored
├── models/
│   ├── base/               # gitignored
│   ├── gguf/               # gitignored except intent.gbnf
│   └── intent.gbnf
├── eval/
│   ├── harness/
│   │   ├── metrics.py
│   │   ├── runner.py
│   │   └── backends/
│   │       ├── base.py
│   │       ├── hf_zeroshot.py
│   │       ├── hf_lora.py
│   │       └── llamacpp.py
│   └── results/
├── backend/
│   └── app/
│       ├── main.py
│       └── model.py
├── frontend/               # Vite + React + Tailwind
├── benchmark/
│   ├── CMakeLists.txt
│   └── bench.cpp
└── notebooks/
```

## Headline result

<!-- TODO: fill in once Phase 5 is complete -->

| | Intent accuracy | Slot F1 | JSON valid | Median latency |
|---|---|---|---|---|
| Zero-shot (Qwen 2.5 1.5B, FP16) | _tbd_ | _tbd_ | _tbd_ | _tbd_ |
| Few-shot (5 examples) | _tbd_ | _tbd_ | _tbd_ | _tbd_ |
| **LoRA + Q4_K_M + grammar (ours)** | _tbd_ | _tbd_ | **1.00** | _tbd_ |

Numbers are on a **200-example hand-written test set**, written separately from the synthetic training data.

## What's in here

- A 7-intent schema for automotive voice commands (climate, navigation, media, vehicle status, calls, settings, unknown)
- ~2,000 training examples — synthetic generation + hand-curated edge cases
- QLoRA fine-tuning of `Qwen2.5-1.5B-Instruct` on a single 8GB consumer GPU
- 4-bit (`Q4_K_M`) quantization via `llama.cpp`
- GBNF grammar that guarantees valid JSON output at inference time
- An evaluation harness that runs the same test set against every backend (HF FP16, HF LoRA, llama.cpp at multiple quant levels)
- FastAPI backend + React dashboard that visually reacts to parsed intents
- A small C++ benchmark binary that links against `llama.cpp` directly

## Quickstart

Requires Python 3.10+, a CUDA-capable GPU (tested on RTX 2000 Ada 8GB), and `cmake`.

```bash
git clone https://github.com/<you>/auto-intent-llm
cd auto-intent-llm
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 1. generate + clean synthetic data
make data

# 2. fine-tune LoRA (≈45 min on RTX 2000 Ada)
make train

# 3. merge, convert to GGUF, quantize to Q4_K_M
make quantize

# 4. evaluate every backend on the test set
make eval

# 5. serve
make serve              # backend on :8000
cd frontend && npm run dev   # frontend on :5173
```

## Project structure

```
data/         Curated seed + test data, synthetic generation, splits
training/     QLoRA training script + configs
models/       Base, GGUF, and GBNF grammar files
eval/         Metrics + harness + per-backend adapters + results JSON
backend/      FastAPI inference server
frontend/     Vite + React + Tailwind dashboard
benchmark/    C++ binary linking llama.cpp directly
docs/         Design, schema, data, training, evaluation docs
```

## Documentation

- [`docs/design.md`](docs/design.md) — system design and the engineering decisions behind it
- [`docs/schema.md`](docs/schema.md) — the intent + slot schema (the project's contract)
- [`docs/data.md`](docs/data.md) — how the dataset is built and what its limits are
- [`docs/training.md`](docs/training.md) — QLoRA configuration and reproduction
- [`docs/evaluation.md`](docs/evaluation.md) — metrics, baselines, and the results table

## Honest analysis

This project is meant to be useful, not to oversell. A few things are worth saying up front:

- **Synthetic vs real gap.** The training data is mostly LLM-generated. The held-out test set was written by hand. The accuracy gap between the synthetic validation set and the hand-written test set is reported and discussed in `docs/evaluation.md`. It is not small.
- **Is LoRA worth it here?** For narrow intent parsing, a grammar-constrained base model is a strong baseline. Whether LoRA actually beats `zero-shot + grammar` by a meaningful margin is one of the questions this repo answers — see the results table.
- **Scope.** 7 intents. No multi-turn dialogue. No speech input. No real vehicle integration. This is an MVP designed to show end-to-end ML engineering, not a shippable product.

## License

MIT. See [`LICENSE`](LICENSE).

## Author

Saman Mahmoodi — [LinkedIn](https://www.linkedin.com/in/sam-mahmoodi)


