# Data

## Sources

The dataset has three tiers, in increasing order of trustworthiness:

| Tier | Size | How it's made | Used for |
|---|---|---|---|
| Synthetic | ~1,800 | LLM-generated from schema + seed examples | Training |
| Curated seed | 50 | Hand-written | Seeds for synthetic generation; few-shot prompts |
| Hand-written test | 200 | Hand-written, separately, before training | Reported metrics |

## Generation pipeline

```
seed.jsonl (50)
     │
     ▼
generate_synthetic.py    ──prompts a larger LLM with schema + seed examples per intent──▶
     │
     ▼
synthetic/raw_*.jsonl    (~2,000 rows, ~10% malformed)
     │
     ▼
validate.py              schema-check, dedupe, drop malformed
     │
     ▼
synthetic/clean.jsonl    (~1,800 rows)
     │
     ▼
build_splits.py          combine with seed, split 90/10 train/val
     │
     ▼
splits/{train,val}.jsonl
```

The hand-written test set lives in `data/curated/test.jsonl` and never touches this pipeline.

## Row format

Every row is a JSON object on a single line:

```json
{"input": "make it warmer", "output": {"intent": "set_climate", "slots": {"direction": "up"}, "confidence": "high"}}
```

Constraints enforced by `validate.py`:

- `input` is a non-empty string under 200 characters
- `output.intent` is one of the 7 allowed strings
- `output.slots` keys are valid for that intent (per `docs/schema.md`)
- `output.confidence` is `"high"` or `"low"`
- No duplicate `input` strings

## Distribution

<!-- TODO: regenerate this once data is built -->

| Intent | Train | Val | Test |
|---|---|---|---|
| `set_climate` | _tbd_ | _tbd_ | _tbd_ |
| `navigate_to` | _tbd_ | _tbd_ | _tbd_ |
| `play_media` | _tbd_ | _tbd_ | _tbd_ |
| `vehicle_status` | _tbd_ | _tbd_ | _tbd_ |
| `make_call` | _tbd_ | _tbd_ | _tbd_ |
| `adjust_setting` | _tbd_ | _tbd_ | _tbd_ |
| `unknown` | _tbd_ | _tbd_ | _tbd_ |

## Known limitations

- **English only.** No code-switching, no other languages.
- **Single-turn.** No examples that depend on dialogue history.
- **No noise injection.** No ASR-style typos or homophones (worth adding once a speech frontend exists).
- **Synthetic bias.** The generation LLM has its own stylistic tics. The hand-written test set is the check on this.
- **Long-tail intents are sparse.** `unknown` is intentionally over-represented because rejection is hard and most-failed.
