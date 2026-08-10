"""Domain configuration contract (code-level, not an SDK — ADR-0011, [03 §3.5]).

A ``DomainConfig`` describes one decision domain: how to validate intake, the
research checklist (critical items), the verdict space, and the report template.
The pipeline (M1.2) and Trust layer (M2) read this config; M1.1 uses only
``validate_inputs`` for decision creation.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel


@dataclass(frozen=True)
class ChecklistItem:
    key: str
    label: str
    critical: bool


@dataclass(frozen=True)
class DomainConfig:
    key: str
    intake_model: type[BaseModel]
    subject_builder: Callable[[Any], dict[str, Any]]
    checklist: tuple[ChecklistItem, ...]
    verdicts: tuple[str, ...]
    report_sections: tuple[str, ...]

    def validate_inputs(self, raw: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        """Validate raw intake → (normalized inputs, subject).

        Raises ``pydantic.ValidationError`` on invalid input (never persisted).
        """
        intake = self.intake_model.model_validate(raw)
        inputs = intake.model_dump(exclude_none=True)
        subject = self.subject_builder(intake)
        return inputs, subject
