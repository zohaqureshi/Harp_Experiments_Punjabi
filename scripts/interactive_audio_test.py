#!/usr/bin/env python3
"""Interactive Audio and Live Microphone Diagnostics for HARP.

Provides interactive tools to:
1. Test microphone sensitivity with live ASCII VU meter & VAD detection
2. Record a 5-second sample and play it back (Echo loopback test)
3. Test TTS Pakistani Punjabi speech synthesis playback
4. Run an interactive live conversational turn with real microphone input
5. Inspect ALSA & sound hardware devices
"""

import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from audio.echo_control import EchoController
from audio.microphone import MicrophoneStream
from audio.playback import AudioPlayer
from audio.vad import VADDetector
from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from conversation.state_machine import ConversationState
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.mock_provider import MockLLMEngine
from stt.providers.mock_provider import MockSTTEngine
from tts.providers.mock_provider import MockTTSEngine


def compute_rms(pcm_chunk: bytes) -> float:
    """Calculate normalized RMS energy from raw 16-bit PCM bytes."""
    num_samples = len(pcm_chunk) // 2
    if num_samples == 0:
        return 0.0
    shorts = struct.unpack(f"<{num_samples}h", pcm_chunk)
    sum_sq = sum(s * s for s in shorts)
    return math.sqrt(sum_sq / num_samples) / 32767.0


def draw_vu_meter(rms: float, is_speech: bool, threshold: float = 0.015, bar_len: int = 30) -> str:
    """Format an ASCII volume meter with threshold indicator."""
    pct = min(1.0, rms * 5.0)  # Scale for visual dynamics
    filled = int(pct * bar_len)
    empty = bar_len - filled

    status = "\033[92m[SPEECH DETECTED]\033[0m" if is_speech else "\033[90m[silence]\033[0m"
    bar_color = "\033[92m" if is_speech else "\033[94m"
    bar = f"{bar_color}{'█' * filled}{'░' * empty}\033[0m"

    return f"\rLevel: [{bar}] RMS: {rms:.4f} (Thresh: {threshold:.3f}) {status}   "


def option_1_live_vu_meter(config):
    """Real-time microphone monitor with animated VU bar."""
    print("\n--- 1. Live Microphone Monitor & VU Meter ---")
    print("Speak into your microphone. Watch the level bar react.")
    print("Adjust your speaking volume and distance to verify VAD triggering.")
    print("Press Ctrl+C to return to main menu.\n")

    vad = VADDetector(
        sample_rate=config.audio.sample_rate,
        energy_threshold=config.vad.energy_threshold,
        pre_roll_ms=config.vad.pre_roll_ms,
        silence_timeout_ms=config.vad.silence_timeout_ms,
    )
    mic = MicrophoneStream(sample_rate=config.audio.sample_rate)

    def on_chunk(chunk):
        rms = compute_rms(chunk)
        is_speech = vad.is_speech_frame(chunk)
        sys.stdout.write(draw_vu_meter(rms, is_speech, threshold=config.vad.energy_threshold))
        sys.stdout.flush()

    mic.start(callback=on_chunk)
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        mic.stop()
        print("\n\nMonitor stopped.\n")


def option_2_record_and_playback(config):
    """Records 5 seconds of audio and plays it back immediately."""
    print("\n--- 2. Record & Playback Loopback Test ---")
    duration = 5
    print(f"Preparing to record {duration} seconds of audio...")
    for i in range(3, 0, -1):
        print(f"Recording in {i}...", end="\r")
        time.sleep(1)
    print("\n\033[91m● RECORDING NOW... Speak into microphone!\033[0m")

    recorded_chunks = []
    mic = MicrophoneStream(sample_rate=config.audio.sample_rate)

    def on_chunk(chunk):
        recorded_chunks.append(chunk)

    mic.start(callback=on_chunk)
    start_time = time.time()
    while time.time() - start_time < duration:
        elapsed = int(time.time() - start_time)
        remaining = duration - elapsed
        print(f"Time remaining: {remaining}s | Captured: {len(recorded_chunks)} chunks", end="\r")
        time.sleep(0.1)

    mic.stop()
    print("\n\033[92m✔ Recording finished.\033[0m")

    pcm_data = b"".join(recorded_chunks)
    out_file = mic.save_wav(pcm_data, filename="test_mic_loopback.wav")
    print(f"Saved audio to: {out_file} ({len(pcm_data)} bytes)")

    print("\nPlaying back through speaker now...")
    player = AudioPlayer()
    player.play_wav(out_file, blocking=True)
    print("\nPlayback complete! Did you clearly hear your recorded voice?")


def option_3_test_tts(config):
    """Test Punjabi TTS synthesis and speaker playback."""
    print("\n--- 3. Pakistani Punjabi TTS Speech Playback Test ---")
    test_phrase = "تسی کیویں او؟ میں ہارپ روبوٹ آں، تہاڈی گل سن رہیا آں۔"
    print(f"Shahmukhi Test Phrase: {test_phrase}")

    try:
        if config.tts.backend == "gtts_punjabi":
            from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine
            tts = GTTSNativePunjabiEngine(output_dir=config.tts.output_dir)
        elif config.tts.backend == "mock":
            tts = MockTTSEngine(output_dir=config.tts.output_dir)
        else:
            from tts.providers.edge_tts_provider import EdgeTTSEngine
            tts = EdgeTTSEngine(voice=config.tts.voice, output_dir=config.tts.output_dir)
    except Exception:
        tts = MockTTSEngine(output_dir=config.tts.output_dir)

    print("Synthesizing audio...")
    wav_path = tts.synthesize(test_phrase)
    print(f"Generated WAV file: {wav_path}")

    print("Playing synthesized speech...")
    player = AudioPlayer()
    player.play_wav(wav_path, blocking=True)
    print("Playback complete.\n")


def option_4_live_conversation_turn(config, timeout_seconds: int = 20):
    """Interactive single-turn voice interaction."""
    print("\n--- 4. Interactive Live Conversational Turn ---")
    print("The agent will listen for your voice.")
    print("Speak a phrase in Pakistani Punjabi (e.g. 'تسی کی کر رہے او؟' or 'meeting کنے وجے اے؟')")
    print(f"Waiting for speech input (timeout in {timeout_seconds} seconds)...")
    print("When you stop speaking, HARP will automatically transcribe and respond.\n")

    stt = MockSTTEngine(predefined_text="تسی کی کر رہے او؟")
    llm = MockLLMEngine()
    tts = MockTTSEngine(output_dir=config.tts.output_dir)
    kenlm = KenLMRanker()
    normalizer = ShahmukhiNormalizer()
    tts_processor = TTSTextProcessor()

    orchestrator = ConversationalOrchestrator(
        config=config,
        stt_engine=stt,
        llm_engine=llm,
        tts_engine=tts,
        kenlm_ranker=kenlm,
        normalizer=normalizer,
        tts_processor=tts_processor,
    )

    print("\033[94m[HARP] Listening... (Speak now)\033[0m")
    mic = orchestrator.mic_stream
    vad = orchestrator.vad

    captured_utterance = None
    max_rms_seen = 0.0
    start_time = time.time()

    def audio_handler(chunk):
        nonlocal captured_utterance, max_rms_seen
        rms = compute_rms(chunk)
        if rms > max_rms_seen:
            max_rms_seen = rms
        is_speech = vad.is_speech_frame(chunk)
        sys.stdout.write(draw_vu_meter(rms, is_speech, threshold=config.vad.energy_threshold))
        sys.stdout.flush()

        res = vad.process_chunk(chunk)
        if res:
            captured_utterance = res

    mic.start(callback=audio_handler)
    try:
        while captured_utterance is None:
            if time.time() - start_time > timeout_seconds:
                break
            time.sleep(0.05)
    except KeyboardInterrupt:
        mic.stop()
        print("\nAborted.")
        return

    mic.stop()

    if captured_utterance is None:
        print(f"\n\n\033[93m[Timeout] No complete speech utterance detected within {timeout_seconds}s.\033[0m")
        print(f"Max audio RMS detected: {max_rms_seen:.4f} (Threshold: {config.vad.energy_threshold})")
        if max_rms_seen < config.vad.energy_threshold:
            print("Tip: If you spoke, increase your microphone input gain in system settings or lower 'energy_threshold' in config.yaml.")
        return

    print(f"\n\n\033[92m[HARP] Utterance captured ({len(captured_utterance)} bytes)! Processing...\033[0m")

    turn = orchestrator.process_utterance(captured_utterance)
    if turn:
        print("\n" + "=" * 50)
        print("  CONVERSATIONAL TURN RESULT")
        print("=" * 50)
        print(f"Raw STT Transcript:    {turn['raw_stt']}")
        print(f"Normalized Shahmukhi:  {turn['normalized_stt']}")
        print(f"Selected Candidate:    {turn['selected_candidate']}")
        print(f"LLM Response:          {turn['llm_response']}")
        print(f"Sanitized for TTS:     {turn['sanitized_response']}")
        print(f"TTS Audio Generated:   {turn['tts_audio_path']}")
        print(f"Total Turn Latency:    {turn['total_latency_ms']} ms")
        print("=" * 50 + "\n")


def option_5_hardware_info():
    """Display system ALSA hardware cards."""
    print("\n--- 5. Audio Hardware & ALSA Configuration ---")
    print("Available capture hardware (arecord -l):")
    subprocess.run(["arecord", "-l"])
    print("\nAvailable playback hardware (aplay -l):")
    subprocess.run(["aplay", "-l"])
    print()


def main_menu():
    config = load_config()

    while True:
        print("\n" + "=" * 55)
        print("   HARP Interactive Audio & Microphone Test Suite")
        print("=" * 55)
        print("1. Live Microphone Monitor & ASCII VU Meter")
        print("2. Record 5s & Playback (Echo Loopback Test)")
        print("3. Test Pakistani Punjabi Speech Synthesis (TTS)")
        print("4. Test Live Conversational Voice Turn")
        print("5. Inspect Hardware Devices (ALSA / Sound Cards)")
        print("6. Exit")
        print("=" * 55)

        try:
            choice = input("Select an option (1-6): ").strip()
            if choice == "1":
                option_1_live_vu_meter(config)
            elif choice == "2":
                option_2_record_and_playback(config)
            elif choice == "3":
                option_3_test_tts(config)
            elif choice == "4":
                option_4_live_conversation_turn(config)
            elif choice == "5":
                option_5_hardware_info()
            elif choice in ["6", "q", "exit"]:
                print("Exiting test suite. Goodbye!")
                break
            else:
                print("Invalid choice, please select 1-6.")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting. Goodbye!")
            break


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="HARP Interactive Audio Test Suite")
    parser.add_argument("--option", type=int, choices=[1, 2, 3, 4, 5], help="Run option directly")
    parser.add_argument("--timeout", type=int, default=20, help="Listening timeout in seconds for option 4")
    cli_args = parser.parse_args()

    cfg = load_config()
    if cli_args.option == 1:
        option_1_live_vu_meter(cfg)
    elif cli_args.option == 2:
        option_2_record_and_playback(cfg)
    elif cli_args.option == 3:
        option_3_test_tts(cfg)
    elif cli_args.option == 4:
        option_4_live_conversation_turn(cfg, timeout_seconds=cli_args.timeout)
    elif cli_args.option == 5:
        option_5_hardware_info()
    else:
        main_menu()
