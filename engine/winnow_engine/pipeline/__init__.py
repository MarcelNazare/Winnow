# pipeline/__init__.py

from __future__ import annotations

__all__ = ["PipelineOrchestrator", "orchestrator"]


def __getattr__(name: str):
    if name == "PipelineOrchestrator":
        from .orchestrator import PipelineOrchestrator
        return PipelineOrchestrator
    if name == "orchestrator":
        from .orchestrator import orchestrator
        return orchestrator
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")