.PHONY: help setup data train quantize eval serve frontend clean

PYTHON ?= python
CONFIG ?= training/configs/qwen_r16.yaml
BASE_MODEL ?= Qwen/Qwen2.5-1.5B-Instruct
ADAPTER_DIR ?= training/checkpoints/qwen_r16
MERGED_DIR ?= models/base/qwen-merged
GGUF_F16 ?= models/gguf/qwen-merged-f16.gguf
GGUF_Q4 ?= models/gguf/qwen-merged-q4_k_m.gguf
GGUF_Q8 ?= models/gguf/qwen-merged-q8_0.gguf
LLAMA_CPP ?= $(HOME)/projects/llama.cpp

help:
	@echo "Targets:"
	@echo "  setup       create venv and install deps"
	@echo "  data        generate, clean, and split the dataset"
	@echo "  train       run QLoRA fine-tuning (CONFIG=...)"
	@echo "  quantize    merge LoRA, convert to GGUF, quantize to Q4_K_M and Q8_0"
	@echo "  eval        run every backend on the test set"
	@echo "  serve       run the FastAPI backend on :8000"
	@echo "  frontend    run the Vite dev server on :5173"
	@echo "  clean       remove caches and pycache"

setup:
	$(PYTHON) -m venv venv
	./venv/bin/pip install --upgrade pip
	./venv/bin/pip install -r requirements.txt

data:
	$(PYTHON) data/scripts/generate_synthetic.py
	$(PYTHON) data/scripts/validate.py
	$(PYTHON) data/scripts/build_splits.py

train:
	$(PYTHON) training/scripts/train_lora.py --config $(CONFIG)

quantize:
	$(PYTHON) training/scripts/merge_lora.py \
		--base $(BASE_MODEL) \
		--adapter $(ADAPTER_DIR) \
		--out $(MERGED_DIR)
	$(PYTHON) $(LLAMA_CPP)/convert_hf_to_gguf.py $(MERGED_DIR) --outfile $(GGUF_F16)
	$(LLAMA_CPP)/build/bin/llama-quantize $(GGUF_F16) $(GGUF_Q8) Q8_0
	$(LLAMA_CPP)/build/bin/llama-quantize $(GGUF_F16) $(GGUF_Q4) Q4_K_M

eval:
	$(PYTHON) -m eval.harness.runner --test data/curated/test.jsonl --out eval/results

serve:
	./venv/bin/uvicorn backend.app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
