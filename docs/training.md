# Training

## Hardware target

- NVIDIA RTX 2000 Ada Laptop (8 GB VRAM)
- 30 GB system RAM
- Intel i9-13950HX

Training fits in 8 GB VRAM with the config below. On bigger hardware, raise the batch size.

## Method: QLoRA

The base model (`Qwen2.5-1.5B-Instruct`) is loaded in 4-bit NF4 via `bitsandbytes`. LoRA adapters are added to the attention projections and trained while the base stays frozen. Optimizer state lives in 8-bit (`paged_adamw_8bit`) to keep memory under budget.

## Config

`training/configs/qwen_r16.yaml`:

```yaml
base_model: Qwen/Qwen2.5-1.5B-Instruct
output_dir: training/checkpoints/qwen_r16

quantization:
  load_in_4bit: true
  bnb_4bit_quant_type: nf4
  bnb_4bit_compute_dtype: bfloat16
  bnb_4bit_use_double_quant: true

lora:
  r: 16
  alpha: 32
  dropout: 0.05
  target_modules: [q_proj, k_proj, v_proj, o_proj]
  task_type: CAUSAL_LM

training:
  num_train_epochs: 3
  per_device_train_batch_size: 2
  gradient_accumulation_steps: 8     # effective batch 16
  gradient_checkpointing: true
  learning_rate: 2.0e-4
  lr_scheduler_type: cosine
  warmup_ratio: 0.03
  optim: paged_adamw_8bit
  max_seq_length: 512
  packing: false
  logging_steps: 10
  eval_steps: 50
  save_steps: 100
  save_total_limit: 3
  bf16: true
  seed: 42
```

## Prompt formatting

Each training example is rendered as a chat turn:

```
<|im_start|>system
You are an automotive command parser. Output only JSON matching the schema.
<schema goes here>
<|im_end|>
<|im_start|>user
{input}
<|im_end|>
<|im_start|>assistant
{output_json}
<|im_end|>
```

The trainer is configured to mask the loss on everything before `assistant`, so the model is only graded on the JSON it produces.

## Variants to compare

We train at least three and report all of them:

| Run | r | epochs | Notes |
|---|---|---|---|
| `qwen_r8_e3` | 8 | 3 | Smaller adapter |
| `qwen_r16_e3` | 16 | 3 | Default |
| `qwen_r16_e5` | 16 | 5 | Overfitting check |

The "best" is whichever maximizes intent accuracy on the **synthetic validation set** (never on the test set).

## Reproducing

```bash
make train CONFIG=training/configs/qwen_r16.yaml
```

Expected wall-clock on an RTX 2000 Ada with ~1,800 training examples: 45–60 minutes for 3 epochs.

## Common issues

- **OOM at step 1.** Drop `per_device_train_batch_size` to 1, raise `gradient_accumulation_steps` to 16.
- **NaN loss.** Switch `bnb_4bit_compute_dtype` from `bfloat16` to `float16`, or lower learning rate to `1e-4`.
- **Loss plateaus immediately.** Check that the chat template renders correctly and that loss is being masked to the assistant span only.
