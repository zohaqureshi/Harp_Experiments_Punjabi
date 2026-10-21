"""Architecture 2: Punjabi IndicConformer Pipeline Package.

This package contains the modular components for Architecture 2:
- IndicConformer STT Engine
- Gurmukhi to Shahmukhi Script Adapter
- Downstream Language & Evaluation hooks
"""

from .script_adapter import ScriptAdapter, gurmukhi_to_shahmukhi

__all__ = ["ScriptAdapter", "gurmukhi_to_shahmukhi"]
