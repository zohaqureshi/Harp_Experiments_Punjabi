"""End-to-End Pipeline Integration Test for Orchestrator."""

import json
import os
from pathlib import Path
import unittest

from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from conversation.state_machine import ConversationState
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.mock_provider import MockLLMEngine
from stt.providers.mock_provider import MockSTTEngine
from tts.providers.mock_provider import MockTTSEngine


class TestPipelineIntegration(unittest.TestCase):

    def setUp(self):
        self.config = load_config()
        self.config.logging.log_dir = "logs/test_logs"
        self.config.audio.recordings_dir = "logs/test_recordings"
        self.config.tts.output_dir = "logs/test_tts"

        self.stt = MockSTTEngine(
            predefined_text="تو سی کی کر رہے او؟",
            alternatives=["تو سی کی کر رہے او؟", "تسی کی کر رہے او؟"]
        )
        self.llm = MockLLMEngine()
        self.tts = MockTTSEngine(output_dir=self.config.tts.output_dir)
        self.kenlm = KenLMRanker(asr_weight=1.0, lm_weight=0.5)
        self.normalizer = ShahmukhiNormalizer()
        self.tts_processor = TTSTextProcessor()

        self.orchestrator = ConversationalOrchestrator(
            config=self.config,
            stt_engine=self.stt,
            llm_engine=self.llm,
            tts_engine=self.tts,
            kenlm_ranker=self.kenlm,
            normalizer=self.normalizer,
            tts_processor=self.tts_processor,
        )

    def test_full_pipeline_turn(self):
        # Synthetic 16kHz PCM audio bytes (0.1s of silence)
        dummy_pcm = b"\x00\x00" * 1600

        turn_result = self.orchestrator.process_utterance(dummy_pcm)

        self.assertIsNotNone(turn_result)
        # Verify raw STT preserved
        self.assertEqual(turn_result["raw_stt"], "تو سی کی کر رہے او؟")
        # Verify normalized STT
        self.assertEqual(turn_result["normalized_stt"], "تسی کی کر رہے او؟")
        # Verify selected candidate was reranked to canonical Shahmukhi
        self.assertEqual(turn_result["selected_candidate"], "تسی کی کر رہے او؟")
        # Verify LLM response generated
        self.assertIn("HARP", turn_result["llm_response"])
        # Verify TTS file was created
        self.assertTrue(os.path.exists(turn_result["tts_audio_path"]))
        # Verify all latency fields are populated
        self.assertIn("stt_latency_ms", turn_result)
        self.assertIn("normalization_latency_ms", turn_result)
        self.assertIn("lm_latency_ms", turn_result)
        self.assertIn("llm_latency_ms", turn_result)
        self.assertIn("tts_latency_ms", turn_result)
        self.assertIn("total_latency_ms", turn_result)

        # Verify log file on disk
        self.assertTrue(os.path.exists(self.orchestrator.log_file))
        with open(self.orchestrator.log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            self.assertGreaterEqual(len(lines), 1)
            logged_turn = json.loads(lines[-1])
            self.assertEqual(logged_turn["selected_candidate"], "تسی کی کر رہے او؟")


if __name__ == "__main__":
    unittest.main()
