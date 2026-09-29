# HARP — Pakistani Punjabi Conversational Voice Agent

[![Python 3.10](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Target: Majhi Punjabi](https://img.shields.io/badge/Language-Pakistani_Majhi_Punjabi-orange.svg)]()
[![Script: Shahmukhi](https://img.shields.io/badge/Script-Shahmukhi-purple.svg)]()

Modular speech-to-speech conversational agent for **HARP (Humanoid Assistive Robotic Platform)**, targeted at native **Pakistani Majhi Punjabi** in **Shahmukhi** script with natural code-switching (Punjabi + Urdu + English).

---

## 1. Pipeline Architecture

```text
Microphone (16kHz Mono PCM)
        ↓
Voice Activity Detection (VAD & Pre-roll Circular Buffering)
        ↓
Speech-to-Text (Faster-Whisper / OpenAI Whisper with Shahmukhi Hints)
        ↓
Shahmukhi Normalization (Unicode NFC, Diacritic & Variant Standardization)
        ↓
KenLM N-best Scoring & Reranking (α · ASR + β · LM)
        ↓
Conversational LLM (Majhi Punjabi Persona, Shahmukhi, Bounded Rolling History)
        ↓
TTS Text Sanitization (Markdown, Bullet, and Emoji Stripping)
        ↓
Pakistani Punjabi / Urdu Neural TTS (Edge-TTS / Piper)
        ↓
Echo-Controlled Speaker Playback
```

---

## 2. Directory Structure

```text
Punjabi_HARP/
├── app.py                      # Main runtime CLI entrypoint
├── config.yaml                 # Master configuration
├── config_loader.py            # Strongly-typed configuration loader
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── README.md                   # System documentation
│
├── audio/                      # Audio subsystem
│   ├── microphone.py           # Capture, device enumeration, ring buffering, WAV export
│   ├── vad.py                  # Frame energy & WebRTC voice activity detection
│   ├── playback.py             # Speaker playback manager with barge-in interruption
│   └── echo_control.py         # Muting & acoustic feedback loop prevention
│
├── stt/                        # Speech-to-Text subsystem
│   ├── base.py                 # Abstract STTEngine interface & hypothesis data classes
│   ├── whisper_engine.py       # Faster-Whisper / Whisper engine with Shahmukhi prompting
│   ├── decoder.py              # Candidate extraction for KenLM reranking
│   └── providers/              # Mock and alternative providers
│
├── language/                   # Language processing & modeling
│   ├── shahmukhi_normalizer.py # Deterministic Unicode, diacritics & variant normalization
│   ├── transliterator.py       # Gurmukhi -> Shahmukhi transliteration baseline
│   ├── kenlm_ranker.py         # Character 5-gram KenLM scoring & alpha/beta candidate reranking
│   ├── tts_text_processor.py   # Text sanitization for TTS (strips markdown, retains prosody)
│   └── text_utils.py           # Script detection & code-switching analysis
│
├── llm/                        # Conversational reasoning
│   ├── base.py                 # Abstract LLMEngine interface
│   ├── prompts.py              # Strict Pakistani Majhi Punjabi persona in Shahmukhi
│   ├── conversation.py         # Bounded rolling turn history (default 8 turns)
│   └── providers/              # OpenAI, vLLM, Ollama, and Mock providers
│
├── tts/                        # Text-to-Speech synthesis
│   ├── base.py                 # Abstract TTSEngine interface
│   ├── playback_manager.py     # Playback queue & echo controller synchronization
│   └── providers/              # Edge-TTS (Pakistani voices) and Mock providers
│
├── conversation/               # State machine and orchestrator
│   ├── state_machine.py        # IDLE, LISTENING, TRANSCRIBING, THINKING, SPEAKING, ERROR
│   └── orchestrator.py         # Central coordinator & structured turn logger
│
├── ros/                        # Robotics integration
│   └── conversational_node.py  # ROS 2 node publishing states, transcripts, and speaking flag
│
├── evaluation/                 # Research evaluation suite
│   ├── wer.py                  # Raw and Normalized Word Error Rate
│   ├── cer.py                  # Raw and Normalized Character Error Rate
│   ├── latency.py              # Percentile calculation (P50, P90, P95)
│   ├── evaluate_stt.py         # STT dataset benchmark runner
│   └── evaluate_pipeline.py    # Ablation runner (Baseline vs Normalization vs KenLM)
│
├── models/                     # KenLM binaries (shahmukhi_char_5gram.bin / .arpa)
├── logs/                       # JSON Lines turn logs & debug audio
├── tests/                      # Unit and integration test suite
└── samples/                    # Synthetic audio fixtures
```

---

## 3. Installation & Setup

### Requirements
- Ubuntu 22.04 LTS or 24.04 LTS
- Python 3.10+
- FFmpeg (for audio transcoding)
- Optional: CUDA-compatible GPU (e.g. NVIDIA T500, Jetson Orin 4GB)

### Clone and Install
```bash
cd /home/faiza/Punjabi_HARP
pip install -r requirements.txt
```

### Environment Configuration
Copy `.env.example` to `.env` and set your credentials:
```bash
cp .env.example .env
# Edit .env to add your OPENAI_API_KEY if using cloud LLMs
```

---

## 4. Running the Agent

### 1. List Available Audio Devices
```bash
python3 app.py --list-devices
```

### 2. Process a Test Audio File
```bash
python3 app.py --test-file samples/test_greeting.wav --mock-stt --mock-llm --mock-tts
```

### 3. Start Live Microphone Interaction
```bash
# Uses settings defined in config.yaml
python3 app.py
```

### 4. Run ROS 2 Node
```bash
source /opt/ros/humble/setup.bash  # or jazzy
python3 -m ros.conversational_node
```

The node publishes to:
- `/punjabi_agent/state` (`std_msgs/String`)
- `/punjabi_agent/transcript` (`std_msgs/String`)
- `/punjabi_agent/response` (`std_msgs/String`)
- `/punjabi_agent/speaking` (`std_msgs/Bool`)

---

## 5. Configuration (`config.yaml`)

```yaml
audio:
  sample_rate: 16000
  channels: 1
  chunk_duration_ms: 30

vad:
  enabled: true
  mode: "energy_fallback"  # options: webrtc, silero, energy_fallback
  energy_threshold: 0.015
  pre_roll_ms: 300
  silence_timeout_ms: 650

stt:
  engine: "faster_whisper"
  model_size: "tiny"
  language: "ur"           # Preserves Shahmukhi orthography
  device: "cuda"           # or "cpu"

kenlm:
  enabled: true
  model_path: "models/shahmukhi_char_5gram.bin"
  asr_weight: 1.0          # alpha
  lm_weight: 0.3           # beta

llm:
  backend: "mock"          # options: openai, vllm, ollama, mock
  model_name: "gpt-4o-mini"
  max_history_turns: 8

tts:
  backend: "gtts_punjabi"  # options: gtts_punjabi (native Punjabi tokenizer), edge_tts, mock
  voice: "pa"              # Native Punjabi acoustic model
```

---

## 6. KenLM Model Integration

KenLM scores and reranks N-best ASR hypotheses using:
$$\text{FinalScore} = \alpha \cdot \text{ASR\_Score} + \beta \cdot \text{LM\_Score}$$

Place your pre-trained character 5-gram model in:
```text
models/shahmukhi_char_5gram.bin
```
If the binary model is not yet placed in `models/`, the system automatically runs a character transition statistical scorer to preserve valid comparisons.

---

## 7. Testing & Evaluation

### Run Unit Tests
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### Run Pipeline Ablation Benchmark
```bash
python3 -c "
from evaluation.evaluate_pipeline import PipelineAblationRunner
runner = PipelineAblationRunner()
dataset = [{
    'reference': 'تسی کی کر رہے او؟',
    'candidates': [{'text': 'تو سی کی کر رہے او؟', 'asr_score': -0.5}, {'text': 'تسی کی کر رہے او؟', 'asr_score': -0.6}]
}]
print(runner.run_benchmark(dataset))
"
```

---

## 8. Structured Turn Logging

Every turn is automatically logged to `logs/session_<timestamp>.jsonl` with full latency breakdown:

```json
{
  "timestamp": "2026-09-22T04:52:09.810243",
  "audio_file": "samples/test_greeting.wav",
  "audio_duration_s": 2.5,
  "raw_stt": "تسی کی کر رہے او؟",
  "normalized_stt": "تسی کی کر رہے او؟",
  "stt_confidence": 0.95,
  "stt_candidates": [...],
  "selected_candidate": "تسی کی کر رہے او؟",
  "llm_response": "میں HARP روبوٹ آں، تہاڈی مدد لئی تیار آں۔",
  "sanitized_response": "میں HARP روبوٹ آں، تہاڈی مدد لئی تیار آں۔",
  "tts_audio_path": "logs/tts/tts_mock_1790034729786.wav",
  "stt_latency_ms": 10.1,
  "normalization_latency_ms": 2.42,
  "lm_latency_ms": 0.23,
  "llm_latency_ms": 0.02,
  "tts_latency_ms": 23.57,
  "total_latency_ms": 36.75
}
```

---

## 9. Known Limitations & Research Roadmap
1. **KenLM Pre-trained Binary**: The character 5-gram `.bin` file referenced in the research prompt should be placed in `models/` for full production decoding.
2. **Onboard Jetson/Pi Hardware Profiling**: Benchmarking RAM, VRAM, and thermal throttling should be performed after live microphone tests on the target platform.
