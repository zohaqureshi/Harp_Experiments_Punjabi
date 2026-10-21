"""Architecture 3: Language-Model Rescored & Context-Aware Majhi Architecture.

Combines:
1. Dual Acoustic Decoding (IndicConformer hybrid CTC & RNN-T)
2. ScriptAdapter (Gurmukhi to Shahmukhi phonetic transliteration)
3. KenLM N-gram Shallow Fusion Rescoring
4. Context-Aware Majhi Dialectal Disambiguation & Particle Alignment
"""

from architecture3.majhi_disambiguator import MajhiDisambiguator
from architecture3.rescored_engine import RescoredIndicConformerEngine

__all__ = ["MajhiDisambiguator", "RescoredIndicConformerEngine"]
