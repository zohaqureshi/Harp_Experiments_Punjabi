# HARP Punjabi Conversational Agent — Detailed Architecture Guide (LLM as the Brain)

This document explains every component, data transformation, configuration setting, fallback path, and interaction in the **HARP (Humanoid Assistive Robotic Platform)** Pakistani Majhi Punjabi conversational voice architecture.

---

## 1. End-to-End Architecture Overview

HARP processes spoken Pakistani Majhi Punjabi through a modular pipeline coordinated by [`ConversationalOrchestrator`](conversation/orchestrator.py#L31-L265), with **Google Gemini (`gemini-3.5-flash`)** acting as the conversational reasoning brain and **Method 1 (`GTTSNativePunjabiEngine`, forced `lang="pa"`)** handling native Punjabi speech output.

```mermaid
flowchart TD
    MIC["1. Audio Input<br/>MicrophoneStream (16 kHz Mono PCM)<br/>or WAV File (--test-file)"] --> ECHO{"EchoController<br/>Robot speaking or<br/>400ms cooldown?"}
    ECHO -- Yes --> DROP["Discard Chunk"]
    ECHO -- No --> VAD["2. Endpointing<br/>VADDetector (30ms chunks,<br/>300ms pre-roll, 650ms silence)"]
    VAD -- Utterance Complete --> ASR

    subgraph ASR["3. Speech Recognition (Default: Arch 3 / IndicConformer)"]
        IC["IndicConformerSTTEngine<br/>(RNN-T + CTC Decoders, lang='pa')<br/>Gurmukhi Output"] --> SA["ScriptAdapter<br/>Lexicon + Subword Rules<br/>Gurmukhi → Shahmukhi"]
        SA --> DIS["MajhiDisambiguator<br/>Phrase Rules + Bigram Priors"]
        SA --> KLM["KenLMRanker<br/>(FallbackChar5GramScorer)"]
        DIS --> RESCORE["Shallow Fusion Rescoring<br/>S = α·ASR + β·LM + γ·Prior + 0.1·|W|"]
        KLM --> RESCORE
        RESCORE --> NORM["ShahmukhiNormalizer<br/>NFC, Char Map, Orthographic Unions"]
    end

    NORM --> ORCH_LM["4. Orchestrator KenLM Rerank<br/>KenLMRanker.select_best(alternatives)"]
    ORCH_LM --> HIST["5. Memory<br/>ConversationHistory<br/>(Rolling 8 Turns / 16 Messages)"]
    HIST --> LLM["6. LLM Brain<br/>GeminiLLMEngine (gemini-3.5-flash)<br/>HARP_SYSTEM_PROMPT (Majhi Shahmukhi)"]

    subgraph TTS["7. Method 1 Native Punjabi TTS"]
        PROC["TTSTextProcessor.sanitize()<br/>Strip Markdown/Emojis + Phonetic Respelling"]
        TRANS["transliterate_shahmukhi_to_gurmukhi()<br/>Majhi Word Map + Diacritic/Hiatus Rules"]
        MAJHI_G["enforce_majhi_gurmukhi_phonetics()<br/>/h/ Elision + Pause Punctuation"]
        GTTS["GTTSNativePunjabiEngine<br/>gTTS(lang='pa', tld='com') → miniaudio 16kHz WAV"]
        LLM --> PROC --> TRANS --> MAJHI_G --> GTTS
    end

    GTTS --> PLAY["8. AudioPlayer + TTSPlaybackManager<br/>paplay / pw-play / aplay + Echo Lock"]
    LLM --> LOG["9. Structured Turn Log<br/>logs/session_YYYYMMDD_HHMMSS.jsonl"]
```

---

## 2. Entrypoints & Configuration

### 2.1 Configuration (`config.yaml` & `config_loader.py`)
[`load_config`](config_loader.py#L136-L173) parses [config.yaml](config.yaml) into typed dataclasses inside [`AppConfig`](config_loader.py#L122-L134):

| Subsystem | Active `config.yaml` Value | Fallback Default (`config_loader.py`) |
| :--- | :--- | :--- |
| **Audio** | `16000 Hz`, `1 ch`, `30 ms` chunks, `save_recordings: true` | Same |
| **VAD** | `mode: "energy_fallback"`, `energy_threshold: 0.022`, `pre_roll_ms: 300`, `silence_timeout_ms: 650`, `speech_pad_ms: 200` | `energy_threshold: 0.015` |
| **STT** | `engine: "indicconformer"`, `decoder_type: "rnnt"`, checkpoint `models/indicconformer_pa/indicconformer_stt_pa_hybrid_rnnt_large.nemo`, `device: "cpu"` | `engine: "faster_whisper"` |
| **Language** | `target_script: "shahmukhi"`, `dialect: "majhi"`, `strip_diacritics: true`, `normalize_digits: false` | Same |
| **KenLM** | `enabled: true`, `model_path: "models/shahmukhi_char_5gram.bin"`, `asr_weight: 1.0`, `lm_weight: 0.3`, `character_level: true` | Same |
| **LLM (Brain)** | `backend: "gemini"`, `model_name: "gemini-3.5-flash"`, `api_key_env: "GEMINI_API_KEY"`, `max_history_turns: 8`, `temperature: 0.7`, `max_tokens: 256` | `backend: "mock"` |
| **TTS** | `backend: "gtts_punjabi"`, `voice: "pa"`, `alt_voice: "ur-PK-UzmaNeural"`, `output_dir: "logs/tts"` | `backend: "gtts_punjabi"`, `voice: "pa"` |
| **Conversation** | `barge_in: false`, `mute_input_while_speaking: true`, `idle_timeout_seconds: 60` | Same |
| **ROS 2** | `enabled: false`, `node_name: "harp_punjabi_conversational_node"` | Same |

### 2.2 Execution Entrypoints
1. **Main CLI ([app.py](app.py#L30-L231)):**
   - Supports `--architecture {whisper,indicconformer,arch3,rescored}`, `--decoder {rnnt,ctc}`, `--gemini`, `--test-file <wav>`, `--list-devices`, and `--mock-{stt,llm,tts}`.
   - Initializes STT → `KenLMRanker` → `ShahmukhiNormalizer` → `TTSTextProcessor` → LLM (`GeminiLLMEngine` by default since `config.llm.backend == "gemini"`) → TTS (`GTTSNativePunjabiEngine`) → `ConversationalOrchestrator`.
2. **ROS 2 Node ([ros/conversational_node.py](ros/conversational_node.py#L42-L164)):**
   - Wraps `ConversationalOrchestrator` inside `HARPPunjabiConversationalNode`, publishing `/punjabi_agent/state`, `/punjabi_agent/transcript`, `/punjabi_agent/response`, and `/punjabi_agent/speaking`. Falls back to console mock printing when `rclpy` is unavailable.
   - Note: `HARPPunjabiConversationalNode` uses `WhisperSTTEngine` for STT, while supporting `GeminiLLMEngine` and `GTTSNativePunjabiEngine`.
3. **Browser Recording Panel ([scripts/voice_web_panel.py](scripts/voice_web_panel.py)):**
   - Serves an HTTP UI (`:8080`) for live microphone recording or audio file upload, transcodes uploaded audio via `gst-launch-1.0` to 16 kHz mono WAV, and runs `ConversationalOrchestrator`.
   - Note: `voice_web_panel.py` currently initializes `WhisperSTTEngine` (Arch 1) alongside `GeminiLLMEngine` and `GTTSNativePunjabiEngine`.

---

## 3. Stage 1: Audio Capture, Echo Control & VAD

### 3.1 `MicrophoneStream` ([audio/microphone.py](audio/microphone.py#L15-L191))
- Captures **16 kHz, 1-channel, 16-bit signed PCM** in `30 ms` chunks (`480` samples = `960` bytes per chunk).
- Uses `sounddevice.InputStream` first; if unavailable or failing, falls back to spawning `arecord` (auto-detecting Intel SOF `DMIC` devices via `arecord -l`).
- Stores recent chunks in a bounded `deque(maxlen=1000)` and can write captured utterances to `logs/recordings/*.wav`.

### 3.2 `EchoController` ([audio/echo_control.py](audio/echo_control.py#L11-L43))
- Prevents HARP from transcribing its own spoken output.
- `should_ignore_input()` returns `True` if `mute_while_speaking=True` and either:
  1. `_is_robot_speaking` is `True`, or
  2. Less than `post_speech_cooldown_ms` (`400 ms`) has elapsed since `notify_speech_stopped()`.

### 3.3 `VADDetector` ([audio/vad.py](audio/vad.py#L13-L130))
- **Pre-roll buffer:** Circular `deque` holding `pre_roll_ms / 30 ms` (`10` chunks = `300 ms`) so word-initial phonemes are not clipped when speech triggers.
- **Speech frame detection:** Uses `webrtcvad.Vad(2)` when `mode="webrtc"` and installed; otherwise uses `energy_fallback` (`_compute_rms(chunk) >= energy_threshold`, normalized to `[0.0, 1.0]` against `32767`).
- **Endpointing:** Once speech onset is detected, frames accumulate until `silence_chunk_count >= silence_timeout_chunks` (`650 ms / 30 ms ≈ 21` chunks), then `process_chunk()` returns the concatenated PCM utterance bytes (`pre-roll + speech + trailing silence`) and resets state.

---

## 4. Stage 2: Speech Recognition & Cross-Script Language Adaptation

HARP supports three selectable ASR architectures in [app.py](app.py#L93-L124):

### 4.1 Architecture 3 (Rescored Hybrid — `--architecture arch3`)
Implemented in [`RescoredIndicConformerEngine`](architecture3/rescored_engine.py#L32-L246) wrapping [`IndicConformerSTTEngine`](architecture2/indicconformer_engine.py#L24-L131) (which loads the `499 MB` NeMo checkpoint `models/indicconformer_pa/indicconformer_stt_pa_hybrid_rnnt_large.nemo` on CPU):

1. **Dual-Decoder Acoustic Pass:**
   - Switches `IndicConformer` to **`rnnt`** (`language_id="pa"`) → emits primary Gurmukhi hypothesis + score (`rnnt_score`, default `-1.0`).
   - Switches `IndicConformer` to **`ctc`** (`language_id="pa"`) → emits auxiliary Gurmukhi hypothesis + score (`ctc_score`, default `-1.5`).
2. **Gurmukhi → Shahmukhi Conversion ([`ScriptAdapter`](architecture2/script_adapter.py#L232-L436)):**
   - Normalizes Unicode NFC and tokenizes Gurmukhi vs non-Gurmukhi spans.
   - Looks up each Gurmukhi token in `GURMUKHI_TO_SHAHMUKHI_LEXICON` (inverted `SHAHMUKHI_TO_GURMUKHI_WORDS` + `SUPPLEMENTARY_LEXICON`).
   - Falls back to deterministic subword/character rules for OOV words (nuqta consonants, subjoined `੍ਹ`/`੍ਰ`/`੍ਵ`, `ਿ`+vowel diphthongs, medial/final vowel matras `ੇ`/`ੈ` → `ی`/`ے`, bindi/tippi `ਂ`/`ੰ` → `ن`/`ں`, stripping Gurmukhi short-vowel `ਿ`/`ੁ` and `ੱ` for cleaner Shahmukhi).
   - Passes converted string through `ShahmukhiNormalizer`.
3. **Candidate Lattice Expansion ([`MajhiDisambiguator`](architecture3/majhi_disambiguator.py#L16-L107)):**
   - Applies regex `phrase_rules` to both `rnnt_shahmukhi` and `ctc_shahmukhi` (e.g., `دنے وچ → دن وچ`, `رولا پان → رولا پاون`, `لبھدی پئی آں → لبھدی پئی ہاں`, `ضایا`/`زایا` → `ضائع`).
   - Any modified output is added to `candidates_pool` (`rnnt_refined`, `ctc_refined`) with a `+0.1` ASR score bonus.
4. **Shallow Fusion Rescoring:**
   Each candidate is scored via:
   $$\text{FinalScore} = \alpha \cdot S_{\text{ASR}} + \beta \cdot S_{\text{LM}} + \gamma \cdot S_{\text{Prior}} + 0.1 \cdot |\text{words}|$$
   - Weights in `RescoredIndicConformerEngine`: $\alpha = 1.0$, $\beta = 0.35$, $\gamma = 0.25$.
   - $S_{\text{LM}}$ comes from [`KenLMRanker.score()`](language/kenlm_ranker.py#L133-L143).
     > **Current runtime note:** `models/shahmukhi_char_5gram.bin` and `.arpa` are not present on disk under `models/`, so `KenLMRanker` automatically runs [`FallbackChar5GramScorer`](language/kenlm_ranker.py#L17-L71), which computes `-0.5 * len(text)` plus weighted bonuses/penalties (`weight * 10.0`) for Majhi n-grams (e.g. `"تسی "`, `"ساڈا"`, `"تواڈا"`, penalizing split forms like `"تو سی"`).
   - $S_{\text{Prior}}$ comes from `MajhiDisambiguator.compute_prior_score()`, summing bigram transition weights (`2.4` to `3.5`) for authentic Majhi pairs (`("سارے", "دن")`, `("دن", "وچ")`, `("لبھدی", "پئی")`, `("پئی", "ہاں")`, etc.).
5. **Final Normalization ([`ShahmukhiNormalizer`](language/shahmukhi_normalizer.py#L113-L193)):**
   - Applies NFC normalization, removes zero-width directional controls (`\u200b-\u200f`, `\ufeff`, `\u202a-\u202e`), strips Arabic diacritics (`SHAHMUKHI_DIACRITICS`), maps Arabic/Persian character variants to canonical Urdu/Shahmukhi (`\u0643`/`\u06aa` → `ک`, `\u064a`/`\u0649` → `ی`, `\u0647` → `ہ`), applies `COMMON_ORTHOGRAPHIC_UNIONS` (`تو سی → تسی`, `آج → اج`, `کلم → قلم`, etc.), converts ASCII punctuation to Urdu/Shahmukhi punctuation (`،`, `؛`, `؟`, `۔`) when Arabic script is present, and cleans whitespace.

### 4.2 Architecture 2 & Architecture 1 Options
- **Architecture 2 (`indicconformer`, default in `config.yaml`):** Runs `IndicConformerSTTEngine` with a single decoder (`rnnt` or `ctc`) + `ScriptAdapter`.
- **Architecture 1 (`whisper`):** Runs [`WhisperSTTEngine`](stt/whisper_engine.py#L18-L175) (`faster-whisper` or `openai-whisper`, `language="ur"`, with a Majhi Shahmukhi `initial_prompt`).

---

## 5. Stage 3: Orchestration & Conversation State Machine

### 5.1 `ConversationStateMachine` ([conversation/state_machine.py](conversation/state_machine.py#L23-L81))
Enforces thread-safe (`threading.RLock`) transitions across `IDLE`, `LISTENING`, `TRANSCRIBING`, `THINKING`, `SPEAKING`, and `ERROR`:
- Normal turn path: `IDLE` → `LISTENING` → `TRANSCRIBING` → `THINKING` → `SPEAKING` → `LISTENING`.
- Illegal transitions are rejected with a warning log; registered state listeners receive `(old_state, new_state)`.

### 5.2 `ConversationalOrchestrator.process_utterance()` ([conversation/orchestrator.py](conversation/orchestrator.py#L110-L220))
For each incoming audio path or raw PCM `bytes`:
1. Saves raw PCM to `logs/recordings/` if enabled, transitions `IDLE/LISTENING` → `TRANSCRIBING`.
2. Calls `stt_engine.transcribe(audio_data)`. If `raw_text` is empty, transitions back to `LISTENING` and returns `None`.
3. Normalizes `normalized_text` (or `raw_text`) via `ShahmukhiNormalizer.normalize()`.
4. If `config.kenlm.enabled` and `stt_result.alternatives` are present, runs `kenlm_ranker.rank()` and `kenlm_ranker.select_best()` (`1.0 * asr_score + 0.3 * lm_score`) to choose `selected_candidate`.
5. Transitions `TRANSCRIBING` → `THINKING`.
6. Appends `selected_candidate` to [`ConversationHistory`](llm/conversation.py#L11-L52) (which retains up to `max_history_turns = 8` turns = `16` user/assistant messages) and calls `llm_engine.generate(selected_candidate, history=self.history.get_messages())`.
7. Appends `llm_response` to `ConversationHistory`.
8. Sanitizes `llm_response` with `TTSTextProcessor.sanitize()`. (Also forwards `llm_engine.last_gurmukhi_tts` to `tts_engine.pending_gurmukhi` only if dual-script mode is enabled.)
9. Transitions `THINKING` → `SPEAKING` and calls `tts_manager.speak(sanitized_speech, on_finish=..., blocking=False)`.
10. Writes a complete JSON line to `logs/session_<timestamp>.jsonl` with per-stage latencies (`stt_latency_ms`, `normalization_latency_ms`, `lm_latency_ms`, `llm_latency_ms`, `tts_latency_ms`, `total_latency_ms`), candidates, and audio path.

---

## 6. Stage 4: The Brain — Google Gemini LLM (`GeminiLLMEngine`)

Implemented in [`GeminiLLMEngine`](llm/providers/gemini_provider.py#L18-L138) implementing [`LLMEngine`](llm/base.py):

### 6.1 Credential & Config Loading
- Reads `api_key` from constructor argument, `os.getenv("GEMINI_API_KEY")`, or by scanning `.env` at the project root for `GEMINI_API_KEY=...`.
- Configured in `config.yaml` with `model_name: "gemini-3.5-flash"`, `temperature: 0.7`, `max_output_tokens: 1024` (provider default), `dual_script: false` (locked to Method 1), and `timeout: 20.0` seconds.

### 6.2 System Persona (`HARP_SYSTEM_PROMPT`)
Defined in [llm/prompts.py](llm/prompts.py#L7-L17). It instructs the model in Shahmukhi Punjabi to:
1. Respond in natural, colloquial **Pakistani Majhi Punjabi** using **Shahmukhi script** (never Gurmukhi).
2. Avoid stiff literary/bookish Punjabi.
3. Understand and allow natural Urdu and English **code-switching** (preserving technical terms like `robotics lab`, `meeting`, `schedule`, `battery`, `sensor`, `navigation`, `project`).
4. Output **TTS-clean plain text** with no markdown, bolding, asterisks, tables, bullet lists, or emojis.
5. Keep replies brief and conversational (**1–2 sentences**).

### 6.3 Request Construction, Model Fallback & Error Resilience
1. Builds `contents` from `history`, mapping `"user"` → `"user"` and any non-`"user"` role → `"model"`, and ensures the latest `message` is appended at the end.
   > **Implementation detail:** `ConversationHistory.get_messages()` prepends `{"role": "system", "content": ...}` at index 0. Because `GeminiLLMEngine` sends `HARP_SYSTEM_PROMPT` via `system_instruction` and maps non-`"user"` roles in `history` to `"model"`, turn 0 of `history` currently forwards that system prompt string as an initial `"model"` entry in `contents` alongside `system_instruction`.
2. Sends a `POST` request (`urllib.request`) to:
   `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=...`
3. Iterates over deduplicated `candidate_models`: `[self.model_name, "gemini-3.5-flash", "gemini-flash-latest"]`.
4. Extracts `candidates[0].content.parts[0].text`.
   - With `dual_script=False` (current default), returns clean Shahmukhi text directly.
   - If `dual_script=True` is enabled, `_parse_dual_script()` extracts `SHAHMUKHI:` and `GURMUKHI_TTS:`.
5. **Fallbacks:**
   - Missing `GEMINI_API_KEY`: returns `"جی میں تہاڈی گل سن لئی اے، پر فی الحال میرا انٹرنیٹ یا کنکشن بند اے۔"`.
   - All models fail / timeout / HTTP error: logs `last_error` and returns `"جی بلکل، میں تہاڈی گل سن لئی اے۔ دسو ہور کی خدمت کراں؟"`.
6. **Alternative LLM Backends:** [`OpenAILLMEngine`](llm/providers/api_provider.py#L13-L94) (OpenAI / vLLM / Ollama) and [`MockLLMEngine`](llm/providers/mock_provider.py).

---

## 7. Stage 5: Speech Synthesis (Method 1) & Audio Playback

When Gemini returns a Shahmukhi reply, it passes through **Method 1** to guarantee native Punjabi pronunciation without Urdu phonology artifacts:

### 7.1 `TTSTextProcessor.sanitize()` ([language/tts_text_processor.py](language/tts_text_processor.py#L125-L168))
Runs 9 steps:
1. Strips fenced code blocks (` ```...``` `) and unwraps inline code.
2. Unwraps markdown links `[text](url)` and removes bare URLs.
3. Strips markdown headers (`#`), bullets, numbered lists, and `*_~` formatting.
4. Removes Unicode emoji ranges.
5. Collapses repeated punctuation (`??` → `؟`) and normalizes whitespace.
6. Applies `_PUNJABI_PHONETIC_MAP` regex respellings for Majhi vowel/gemination cues (e.g., `تہاڈا → تَواڈا`, `مینوں → مَینوں`, `ہوندا → ہُندا`, `دسو → دَسّو`, `وچ → وِچّ`).
7. Appends sentence-ending pause punctuation (`۔` if Arabic script, else `.`) when missing.

### 7.2 Method 1 Phonetic Conversion ([language/transliterator.py](language/transliterator.py#L112-L426))
1. **`transliterate_shahmukhi_to_gurmukhi(text)`:**
   - Strips surrounding punctuation per token while keeping it attached.
   - Looks up diacritic-stripped and raw tokens in `SHAHMUKHI_TO_GURMUKHI_WORDS` (covering Majhi pronouns with `/h/` elision like `تہاڈے → ਤੁਆਡੇ`, `تہاڈا → ਤੁਆਡਾ`, `تہاڈی → ਤੁਆਡੀ`, `TTSTextProcessor` respelled stems like `ہندی → ਹੁੰਦੀ`, `بلکل → ਬਿਲਕੁਲ`, and conversational/loanword vocabulary like `ریسٹ → ਰੈਸਟ`, `بیٹری → ਬੈਟਰੀ`, `ہوسٹل → ਹੋਸਟਲ`, `مبارکاں → ਮੁਬਾਰਕਾਂ`, `انتظار → ਇੰਤਜ਼ਾਰ`, `تاکہ → ਤਾਂਕਿ`).
   - For unknown words, runs character-level fallback that preserves Zer (`\u0650` → `ਿ`), Pesh (`\u064F` → `ੁ`), Tashdeed (`\u0651` → pre-consonant Adhak `ੱ`), aspirated digraphs (`SHAHMUKHI_ASPIRATED_MAP`), initial vowel digraphs (`ای`/`او`), medial `ی` hiatus prevention (`پایا → ਪਾਇਆ` instead of invalid `ਪਾੀਾ`), and silent word-final `ہ`.
2. **`enforce_majhi_gurmukhi_phonetics(gurmukhi_text)`:**
   - Enforces Pakistani Majhi `/h/` elision (`ਤੁਹਾਡੇ → ਤੁਆਡੇ`, etc.) and converts Shahmukhi/Devanagari punctuation (`۔`, `।`, `،`, `؛`, `؟`) to ASCII (`.`, `,`, `?`) for cleaner `gTTS` clause phrasing.

### 7.3 `GTTSNativePunjabiEngine` ([tts/providers/gtts_punjabi_provider.py](tts/providers/gtts_punjabi_provider.py#L25-L96))
- Strictly enforces **`self.lang = "pa"`** (Punjabi tokenizer) regardless of caller arguments, using `tld="com"` (verified byte-for-byte identical in output to `tld="co.in"`, with lower latency).
- Synthesizes MP3 via `gTTS(text=gurmukhi_phonetic, lang="pa", tld=self.tld, slow=self.slow)`, then decodes in memory with `miniaudio.decode_file(..., nchannels=1, sample_rate=16000)` and writes a **16 kHz 16-bit mono WAV**.
- **Offline fallback:** On network failure, copies a cached Punjabi WAV from `logs/tts/` (`pen_handover_tuaday.wav` for pen-related phrases or `tts_punjabi_1790151268955.wav`) or falls back to `MockTTSEngine` (`440 Hz` decaying sine WAV).

### 7.4 `TTSPlaybackManager` & `AudioPlayer` ([tts/playback_manager.py](tts/playback_manager.py), [audio/playback.py](audio/playback.py))
- Calls `echo_controller.notify_speech_started()` before playing the WAV.
- Plays non-blocking in a daemon thread via `paplay`, `pw-play`, or `aplay`.
- On completion, calls `echo_controller.notify_speech_stopped()` (starting the 400 ms cooldown) and transitions the state machine `SPEAKING` → `LISTENING`. Supports immediate `stop()` for barge-in.

---

## 8. Embodied Robotic Grounding (`GroundedMajhiAgent`)

[`GroundedMajhiAgent`](conversation/grounded_agent.py#L32-L181) maps canonical Shahmukhi utterances using regex intent rules into structured ROS 2 body-controller payloads:
- `COMFORT_EMPATHY` (`EXHAUSTED_DEMORALIZED`) → `HARP_EMPATHETIC_NOD_AND_LEAN` (`head_pitch: 5.0`)
- `RECREATION_OUTING` (`PLAYFUL_SOCIAL`) → `HARP_OUTDOOR_ESCORT_PREPARATION` (`mobility_mode: "ESCORT"`)
- `ASSIST_ACCOMMODATION` (`HOPEFUL_EXCITED`) → `HARP_DISPLAY_INFO_AND_GESTURE` (`arm_gesture: "OPEN_PALM"`)
- `GREETING_RESPECT` (`WARM_POLITE`) → `HARP_BOW_AND_ARM_WAVE` (`arm_gesture: "WAVE"`)
- `EMERGENCY_ASSIST` (`URGENT_DISTRESSED`) → `HARP_EMERGENCY_ALERT_AND_APPROACH` (`speaker_urgency: "HIGH"`)

> **Integration boundary:** `GroundedMajhiAgent` is currently standalone (verified by [tests/test_grounded_agent.py](tests/test_grounded_agent.py) and its `__main__` demo) and is not yet called inside `ConversationalOrchestrator.process_utterance()`; Gemini handles conversational replies directly via `HARP_SYSTEM_PROMPT`.

---

## 9. Verification, Dashboards & Test Suite

- **Automated Tests (`python3 -m unittest discover -s tests -q`):** 62 unit tests covering VAD, state machine, orchestrator, ScriptAdapter, MajhiDisambiguator, KenLMRanker, ShahmukhiNormalizer, TTSTextProcessor, forced `lang="pa"` TTS, transliterator phonetics, GroundedMajhiAgent, and GeminiLLMEngine.
- **Interactive Dashboard:**
  - [punjabi_interactive_dashboard.html](punjabi_interactive_dashboard.html) (generated by [scripts/build_audio_player_ui.py](scripts/build_audio_player_ui.py), served via [scripts/serve_dashboard.py](scripts/serve_dashboard.py)) — showcases all 3 Architecture 3 + Gemini samples with Method 1 audio and live browser microphone/upload intake.
