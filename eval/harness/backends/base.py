"""
Backend-agnostic interface for intent models.

Every backend in this project (HF zero-shot, HF LoRA, llama.cpp at various
quant levels, with or without grammar) implements this single interface.
The eval harness depends only on this — backends are interchangeable.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class Prediction:
    output: dict[str, Any]      # parsed prediction; {} if unparseable
    raw_text: str               # raw model output before parsing
    latency_ms: float
    valid_json: bool            # did raw_text parse as JSON at all
    schema_valid: bool          # did parsed output conform to schema


class IntentModel(ABC):
    """All backends implement predict(text) -> Prediction."""

    name: str = "unnamed"

    @abstractmethod
    def predict(self, text: str) -> Prediction: ...

    def predict_batch(self, texts: list[str]) -> list[Prediction]:
        # Default implementation; backends with real batching should override.
        return [self.predict(t) for t in texts]
