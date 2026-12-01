"""ROS 2 Node Wrapper for HARP Punjabi Conversational Agent.

Publishes:
- /punjabi_agent/state (std_msgs/String): IDLE, LISTENING, TRANSCRIBING, THINKING, SPEAKING, ERROR
- /punjabi_agent/transcript (std_msgs/String): Raw & Normalized Shahmukhi transcription
- /punjabi_agent/response (std_msgs/String): Conversational Shahmukhi response
- /punjabi_agent/speaking (std_msgs/Bool): True when HARP is currently speaking

Subscribes:
- /punjabi_agent/audio_in (optional audio stream input topic)
"""

import json
import os
import sys
import threading
from typing import Optional

from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from conversation.state_machine import ConversationState
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.api_provider import OpenAILLMEngine
from llm.providers.mock_provider import MockLLMEngine
from stt.whisper_engine import WhisperSTTEngine
from tts.providers.edge_tts_provider import EdgeTTSEngine
from tts.providers.mock_provider import MockTTSEngine

# Attempt ROS 2 rclpy import
try:
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import Bool, String
    ROS2_AVAILABLE = True
except ImportError:
    ROS2_AVAILABLE = False
    Node = object


class HARPPunjabiConversationalNode(Node if ROS2_AVAILABLE else object):
    """ROS 2 Node wrapper for HARP Conversational Agent."""

    def __init__(self, config_path: Optional[str] = None):
        self.config = load_config(config_path)

        if ROS2_AVAILABLE:
            super().__init__(self.config.ros.node_name)
            self.get_logger().info("Initializing HARP Punjabi Conversational Node...")

            # Publishers
            self.state_pub = self.create_publisher(String, self.config.ros.state_topic, 10)
            self.transcript_pub = self.create_publisher(String, self.config.ros.transcript_topic, 10)
            self.response_pub = self.create_publisher(String, self.config.ros.response_topic, 10)
            self.speaking_pub = self.create_publisher(Bool, self.config.ros.speaking_topic, 10)

        # Initialize core components
        stt = WhisperSTTEngine(
            model_size=self.config.stt.model_size,
            language=self.config.stt.language,
            device=self.config.stt.device,
            compute_type=self.config.stt.compute_type,
            beam_size=self.config.stt.beam_size,
            temperature=self.config.stt.temperature,
            initial_prompt=self.config.stt.initial_prompt,
        )

        if self.config.llm.backend == "mock":
            llm = MockLLMEngine()
        elif self.config.llm.backend == "gemini":
            from llm.providers.gemini_provider import GeminiLLMEngine
            llm = GeminiLLMEngine(
                model_name=self.config.llm.model_name,
                temperature=self.config.llm.temperature,
            )
        else:
            llm = OpenAILLMEngine(
                model_name=self.config.llm.model_name,
                api_base_url=self.config.llm.api_base_url,
                api_key_env=self.config.llm.api_key_env,
                temperature=self.config.llm.temperature,
            )

        if self.config.tts.backend == "mock":
            tts = MockTTSEngine(output_dir=self.config.tts.output_dir)
        elif self.config.tts.backend == "gtts_punjabi":
            from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine
            tts = GTTSNativePunjabiEngine(output_dir=self.config.tts.output_dir)
        else:
            tts = EdgeTTSEngine(
                voice=self.config.tts.voice,
                rate=self.config.tts.rate,
                volume=self.config.tts.volume,
                pitch=self.config.tts.pitch,
                output_dir=self.config.tts.output_dir,
            )

        self.orchestrator = ConversationalOrchestrator(
            config=self.config,
            stt_engine=stt,
            llm_engine=llm,
            tts_engine=tts,
        )

        # Connect state transitions to ROS publishers
        self.orchestrator.state_machine.add_state_listener(self._on_state_change)
        self.orchestrator.set_turn_callback(self._on_turn_complete)

    def _on_state_change(self, old_state: ConversationState, new_state: ConversationState) -> None:
        """Publish updated state to ROS 2 topic."""
        is_speaking = (new_state == ConversationState.SPEAKING)

        if ROS2_AVAILABLE:
            msg = String()
            msg.data = new_state.value
            self.state_pub.publish(msg)

            speak_msg = Bool()
            speak_msg.data = is_speaking
            self.speaking_pub.publish(speak_msg)
        else:
            print(f"[ROS2 Node (Mock)] State changed: {old_state.value} -> {new_state.value} | Speaking: {is_speaking}")

    def _on_turn_complete(self, turn_data: dict) -> None:
        """Publish completed turn transcript and response to ROS 2 topics."""
        if ROS2_AVAILABLE:
            trans_msg = String()
            trans_msg.data = json.dumps({
                "raw": turn_data["raw_stt"],
                "normalized": turn_data["normalized_stt"],
                "selected": turn_data["selected_candidate"],
                "confidence": turn_data["stt_confidence"],
            }, ensure_ascii=False)
            self.transcript_pub.publish(trans_msg)

            resp_msg = String()
            resp_msg.data = turn_data["llm_response"]
            self.response_pub.publish(resp_msg)
        else:
            print(f"[ROS2 Node (Mock)] Published transcript: {turn_data['selected_candidate']}")
            print(f"[ROS2 Node (Mock)] Published response: {turn_data['llm_response']}")

    def start(self) -> None:
        """Start conversation listening loop."""
        self.orchestrator.start_listening_loop()


def main(args=None):
    if ROS2_AVAILABLE:
        rclpy.init(args=args)
        node = HARPPunjabiConversationalNode()
        try:
            node.start()
            rclpy.spin(node)
        except KeyboardInterrupt:
            node.orchestrator.stop()
            node.destroy_node()
            rclpy.shutdown()
    else:
        print("[ROS 2] rclpy is not available in current python environment. Running in standalone mode.")
        node = HARPPunjabiConversationalNode()
        try:
            node.start()
            while True:
                threading.Event().wait(1.0)
        except KeyboardInterrupt:
            node.orchestrator.stop()


if __name__ == "__main__":
    main()
