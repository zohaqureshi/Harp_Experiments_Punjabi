# HARP — Pakistani Punjabi Conversational Voice Agent

[![Python 3.10](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![Target: Majhi Punjabi](https://img.shields.io/badge/Language-Pakistani_Majhi_Punjabi-orange.svg)]()
[![Script: Shahmukhi](https://img.shields.io/badge/Script-Shahmukhi-purple.svg)]()
[![LLM: Google Gemini](https://img.shields.io/badge/LLM_Brain-Google_Gemini-4285F4.svg)]()

Modular speech-to-speech conversational voice architecture for **HARP (Humanoid Assistive Robotic Platform)**, built for native **Pakistani Majhi Punjabi** in **Shahmukhi** script with natural code-switching (Punjabi + Urdu + English) and a connected **Google Gemini LLM** reasoning brain.

For a full component-by-component technical breakdown, see [ARCHITECTURE_LLM_BRAIN.md](ARCHITECTURE_LLM_BRAIN.md).

---

## 1. Latest Pipeline Architecture (Architecture 3 + Gemini LLM Brain)

```text
Microphone (16 kHz Mono PCM) / Audio File / Browser Web UI
        ↓
Echo Control & VAD (Pre-roll Circular Buffer + Silence Endpointing)
        ↓
Speech-to-Text (Selectable):
  • Arch 3 (Rescored Hybrid): IndicConformer Dual RNN-T + CTC (lang="pa")
      → ScriptAdapter (Gurmukhi → Shahmukhi)
      → MajhiDisambiguator + KenLM Shallow Fusion Rescoring
  • Arch 2: IndicConformer (RNN-T or CTC) + ScriptAdapter
  • Arch 1: Faster-Whisper / OpenAI Whisper with Shahmukhi Prompting
        ↓
Shahmukhi Normalization (Unicode NFC, Diacritic & Variant Standardization)
        ↓
Connected LLM Brain (Google Gemini via GeminiLLMEngine; optional OpenAI/vLLM/Ollama)
  • Pakistani Majhi Punjabi Shahmukhi Persona + Rolling 8-Turn Context
  • Optional Embodied Intent & ROS 2 Action Grounding (GroundedMajhiAgent)
        ↓
Method 1 Native Punjabi TTS Pipeline:
  • TTSTextProcessor (Markdown/Emoji Stripping + Majhi Phonetic Respelling)
  • Shahmukhi → Gurmukhi Phonetic Transliteration & Majhi /h/ Elision
  • GTTSNativePunjabiEngine (forced lang="pa" → 16 kHz Mono WAV)
        ↓
Echo-Controlled Speaker Playback & JSONL Turn Logging
```

---

## 2. Repository Structure

```text
Harp_Experiments_Punjabi/
├── app.py                              # Main CLI runtime entrypoint (Arch 1/2/3 + Gemini + TTS)
├── config.yaml                         # Master pipeline configuration
├── config_loader.py                    # Typed configuration loader
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variables template (GEMINI_API_KEY, etc.)
├── ARCHITECTURE_LLM_BRAIN.md           # Full end-to-end architecture & data-flow documentation
├── benchmark_results_abc.json          # Architecture 1 vs 2 vs 3 benchmark results
├── punjabi_interactive_dashboard.html  # Interactive Arch 3 + Gemini demo & live intake UI
│
├── architecture2/                      # Architecture 2: AI4Bharat IndicConformer + ScriptAdapter
│   ├── indicconformer_engine.py        # Hybrid RNN-T / CTC Punjabi acoustic ASR
│   └── script_adapter.py               # Gurmukhi → Shahmukhi lexicon & subword adapter
│
├── architecture3/                      # Architecture 3: Rescored Hybrid Majhi ASR
│   ├── rescored_engine.py              # Dual RNN-T/CTC candidate fusion + KenLM rescoring
│   └── majhi_disambiguator.py          # Colloquial Majhi phrase rules & bigram priors
│
├── audio/                              # Audio I/O & endpointing
│   ├── microphone.py                   # 16 kHz PCM capture, ring buffer, WAV export
│   ├── vad.py                          # Energy & WebRTC voice activity detection
│   ├── playback.py                     # Non-blocking WAV playback with barge-in support
│   └── echo_control.py                 # Self-hearing suppression & cooldown lock
│
├── stt/                                # Base STT interfaces & Architecture 1 (Whisper)
│   ├── base.py                         # STTEngine interface & hypothesis dataclasses
│   ├── whisper_engine.py               # Faster-Whisper / OpenAI Whisper engine
│   ├── decoder.py                      # Candidate extraction for KenLM reranking
│   └── providers/mock_provider.py      # Deterministic mock STT for testing
│
├── language/                           # Shahmukhi NLP, scoring & TTS phonetics
│   ├── shahmukhi_normalizer.py         # Deterministic Unicode & orthographic normalization
│   ├── transliterator.py               # Shahmukhi ↔ Gurmukhi phonetic rules (Method 1 TTS)
│   ├── kenlm_ranker.py                 # Character 5-gram KenLM scorer & reranker
│   ├── tts_text_processor.py           # TTS text sanitization & Majhi phonetic cues
│   └── text_utils.py                   # Script detection & code-switching utilities
│
├── llm/                                # Connected LLM reasoning layer
│   ├── base.py                         # Abstract LLMEngine interface
│   ├── prompts.py                      # Pakistani Majhi Punjabi Shahmukhi system persona
│   ├── conversation.py                 # Bounded rolling conversation memory (8 turns)
│   └── providers/
│       ├── gemini_provider.py          # Google Gemini LLM Brain (default)
│       ├── api_provider.py             # OpenAI / vLLM / Ollama compatible provider
│       └── mock_provider.py            # Offline mock LLM for unit tests
│
├── tts/                                # Native Punjabi speech synthesis
│   ├── base.py                         # Abstract TTSEngine interface
│   ├── playback_manager.py             # Playback synchronization with EchoController
│   └── providers/
│       ├── gtts_punjabi_provider.py    # Method 1 forced lang="pa" native Punjabi TTS
│       ├── edge_tts_provider.py        # Edge-TTS Pakistani voice fallback
│       └── mock_provider.py            # Offline sine-wave WAV mock TTS
│
├── conversation/                       # Orchestration, state machine & grounding
│   ├── state_machine.py                # IDLE, LISTENING, TRANSCRIBING, THINKING, SPEAKING, ERROR
│   ├── orchestrator.py                 # Central turn coordinator & JSONL session logger
│   └── grounded_agent.py               # Affective intent & ROS 2 robotic action grounding
│
├── ros/                                # ROS 2 integration
│   └── conversational_node.py          # ROS 2 node publishing state, transcript, reply & speaking
│
├── evaluation/                         # Research metrics & ablation runners
│   ├── wer.py                          # Raw & normalized Word Error Rate
│   ├── cer.py                          # Raw & normalized Character Error Rate
│   ├── latency.py                      # Latency percentiles (P50, P90, P95)
│   ├── evaluate_stt.py                 # STT benchmark runner
│   └── evaluate_pipeline.py            # Pipeline ablation runner
│
├── scripts/                            # Dashboards, benchmarks & utilities
│   ├── serve_dashboard.py              # Live HTTP server for Arch 3 + Gemini web dashboard
│   ├── build_audio_player_ui.py        # Regenerates punjabi_interactive_dashboard.html
│   ├── voice_web_panel.py              # Browser start/stop microphone recording panel
│   ├── run_abc_benchmark.py            # Architecture 1 vs 2 vs 3 benchmark suite
│   ├── interactive_audio_test.py       # Mic, VAD, loopback & TTS diagnostic tool
│   ├── process_audio.py                # Single audio file CLI runner
│   └── test_all_samples_method1.py     # Method 1 TTS verification across benchmark samples
│
├── exported_audios/                    # Canonical Arch 3 + Gemini demo audio inputs & outputs
├── samples/                            # Synthetic audio fixtures
└── tests/                              # Unit & integration test suite (62 tests)
```

---

## 3. Setup

### Prerequisites
- Ubuntu 22.04 / 24.04 LTS, Python 3.10+
- Audio playback/transcoding utilities (`aplay` / `paplay` / `ffmpeg` / `gstreamer`)

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Configure Environment Variables
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=<your_google_gemini_api_key>
```

### Acoustic Model Checkpoint (Architectures 2 & 3)
Place the AI4Bharat IndicConformer Punjabi NeMo checkpoint at:
```text
models/indicconformer_pa/indicconformer_stt_pa_hybrid_rnnt_large.nemo
```
*(Optional)* Place a KenLM character 5-gram binary at `models/shahmukhi_char_5gram.bin`. If absent, `KenLMRanker` automatically uses its built-in Majhi character n-gram fallback scorer.

---

## 4. Usage

### Live Interactive Web Dashboard (Arch 3 + Gemini + Method 1 TTS)
```bash
python3 scripts/serve_dashboard.py
# Open http://localhost:8080 in your browser
```

### Run Main CLI with Architecture 3 + Connected Gemini LLM
```bash
# Live microphone loop
python3 app.py --architecture arch3 --gemini

# Process a single WAV file
python3 app.py --architecture arch3 --gemini --test-file exported_audios/test_audio_01_saara_din_zaya.wav

# Fully offline smoke test with mock engines
python3 app.py --test-file samples/test_greeting.wav --mock-stt --mock-llm --mock-tts

# List available microphone devices
python3 app.py --list-devices
```

### Run ROS 2 Conversational Node
```bash
source /opt/ros/humble/setup.bash
python3 -m ros.conversational_node
```
Publishes `/punjabi_agent/state`, `/punjabi_agent/transcript`, `/punjabi_agent/response`, and `/punjabi_agent/speaking`.

### Run Unit Tests
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### Run Architecture 1 vs 2 vs 3 Benchmark
```bash
python3 scripts/run_abc_benchmark.py
```
