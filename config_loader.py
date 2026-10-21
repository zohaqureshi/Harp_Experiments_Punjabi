"""Configuration Loader for HARP Punjabi Conversational Agent.

Reads YAML configuration files and environment variables, providing
strongly typed and default-protected access to system settings.
"""

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml


def _get_project_root() -> Path:
    return Path(__file__).resolve().parent


@dataclass
class AudioConfig:
    sample_rate: int = 16000
    channels: int = 1
    chunk_duration_ms: int = 30
    device_index: Optional[int] = None
    save_recordings: bool = True
    recordings_dir: str = "logs/recordings"


@dataclass
class VADConfig:
    enabled: bool = True
    mode: str = "energy_fallback"  # energy_fallback, webrtc, silero
    energy_threshold: float = 0.015
    pre_roll_ms: int = 300
    silence_timeout_ms: int = 650
    speech_pad_ms: int = 200


@dataclass
class STTConfig:
    engine: str = "faster_whisper"  # faster_whisper, indicconformer, mock
    model_size: str = "tiny"
    language: str = "ur"
    device: str = "cpu"
    compute_type: str = "int8"
    beam_size: int = 5
    temperature: float = 0.0
    condition_on_previous_text: bool = False
    initial_prompt: str = "تسی کی کر رہے او؟ مینوں دسو۔"
    decoder_type: str = "rnnt"      # rnnt or ctc (for indicconformer)
    checkpoint_path: Optional[str] = None


@dataclass
class LanguageConfig:
    target_script: str = "shahmukhi"
    dialect: str = "majhi"
    normalize_unicode: bool = True
    strip_diacritics: bool = True
    standardize_punjabi_characters: bool = True
    normalize_digits: bool = False
    allow_english_loanwords: bool = True


@dataclass
class KenLMConfig:
    enabled: bool = True
    model_path: str = "models/shahmukhi_char_5gram.bin"
    arpa_path: str = "models/shahmukhi_char_5gram.arpa"
    asr_weight: float = 1.0
    lm_weight: float = 0.3
    character_level: bool = True


@dataclass
class LLMConfig:
    backend: str = "mock"
    model_name: str = "gpt-4o-mini"
    api_base_url: Optional[str] = None
    api_key_env: str = "OPENAI_API_KEY"
    max_history_turns: int = 8
    temperature: float = 0.5
    max_tokens: int = 256


@dataclass
class TTSConfig:
    backend: str = "edge_tts"
    voice: str = "ur-PK-UzmaNeural"
    alt_voice: str = "ur-PK-AsadNeural"
    rate: str = "+0%"
    volume: str = "+0%"
    pitch: str = "+0Hz"
    output_dir: str = "logs/tts"


@dataclass
class ConversationConfig:
    barge_in: bool = False
    mute_input_while_speaking: bool = True
    idle_timeout_seconds: int = 60


@dataclass
class ROSConfig:
    enabled: bool = False
    node_name: str = "harp_punjabi_conversational_node"
    state_topic: str = "/punjabi_agent/state"
    transcript_topic: str = "/punjabi_agent/transcript"
    response_topic: str = "/punjabi_agent/response"
    speaking_topic: str = "/punjabi_agent/speaking"


@dataclass
class LoggingConfig:
    enabled: bool = True
    log_dir: str = "logs"
    save_audio: bool = True
    log_level: str = "INFO"


@dataclass
class AppConfig:
    audio: AudioConfig = field(default_factory=AudioConfig)
    vad: VADConfig = field(default_factory=VADConfig)
    stt: STTConfig = field(default_factory=STTConfig)
    language: LanguageConfig = field(default_factory=LanguageConfig)
    kenlm: KenLMConfig = field(default_factory=KenLMConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    conversation: ConversationConfig = field(default_factory=ConversationConfig)
    ros: ROSConfig = field(default_factory=ROSConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    raw_dict: Dict[str, Any] = field(default_factory=dict)


def load_config(config_path: Optional[str] = None) -> AppConfig:
    """Load configuration from a YAML file or fall back to defaults."""
    project_root = _get_project_root()
    if config_path is None:
        default_path = project_root / "config.yaml"
        if default_path.exists():
            config_path = str(default_path)

    data: Dict[str, Any] = {}
    if config_path and os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                loaded = yaml.safe_load(f)
                if isinstance(loaded, dict):
                    data = loaded
        except Exception as e:
            print(f"[WARN] Error reading config file {config_path}: {e}. Using defaults.")

    def _extract(cls, section_name: str):
        section_data = data.get(section_name, {})
        valid_keys = cls.__dataclass_fields__.keys()
        filtered = {k: v for k, v in section_data.items() if k in valid_keys}
        return cls(**filtered)

    return AppConfig(
        audio=_extract(AudioConfig, "audio"),
        vad=_extract(VADConfig, "vad"),
        stt=_extract(STTConfig, "stt"),
        language=_extract(LanguageConfig, "language"),
        kenlm=_extract(KenLMConfig, "kenlm"),
        llm=_extract(LLMConfig, "llm"),
        tts=_extract(TTSConfig, "tts"),
        conversation=_extract(ConversationConfig, "conversation"),
        ros=_extract(ROSConfig, "ros"),
        logging=_extract(LoggingConfig, "logging"),
        raw_dict=data,
    )
