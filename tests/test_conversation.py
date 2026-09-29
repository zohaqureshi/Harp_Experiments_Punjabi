"""Unit tests for Conversation History and LLM Provider."""

import unittest
from llm.conversation import ConversationHistory
from llm.providers.mock_provider import MockLLMEngine


class TestConversation(unittest.TestCase):

    def test_conversation_rolling_history(self):
        history = ConversationHistory(max_history_turns=2)

        history.add_user_message("ہیلو 1")
        history.add_assistant_message("جواب 1")
        history.add_user_message("ہیلو 2")
        history.add_assistant_message("جواب 2")
        history.add_user_message("ہیلو 3")
        history.add_assistant_message("جواب 3")

        messages = history.get_messages()
        # System prompt + 2 turns (4 messages) = 5 messages total
        self.assertEqual(len(messages), 5)
        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[1]["content"], "ہیلو 2")
        self.assertEqual(messages[4]["content"], "جواب 3")

    def test_mock_llm_response(self):
        llm = MockLLMEngine()
        resp = llm.generate("تسی کی کر رہے او؟")
        self.assertIn("HARP", resp)

        resp2 = llm.generate("meeting کنے وجے اے؟")
        self.assertIn("تن وجے", resp2)


if __name__ == "__main__":
    unittest.main()
