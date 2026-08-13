"""Typed tool-argument validation boundary ([08 §A.1]).

Future tool/function calls (e.g. connector invocations from the Research role)
validate their arguments against a Pydantic model here and **fail closed** on
invalid input. No actual tools are implemented in Batch 2.
"""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from app.safety.errors import ToolArgumentError

TModel = TypeVar("TModel", bound=BaseModel)


def validate_tool_arguments(model: type[TModel], raw: dict[str, object]) -> TModel:
    try:
        return model.model_validate(raw)
    except PydanticValidationError as exc:
        raise ToolArgumentError(f"invalid tool arguments: {exc.error_count()} error(s)") from exc
