"""Unit tests for Conversation State Machine."""

import unittest
from conversation.state_machine import ConversationState, ConversationStateMachine


class TestStateMachine(unittest.TestCase):

    def setUp(self):
        self.sm = ConversationStateMachine()

    def test_initial_state(self):
        self.assertEqual(self.sm.current_state, ConversationState.IDLE)

    def test_valid_turn_progression(self):
        # IDLE -> LISTENING -> TRANSCRIBING -> THINKING -> SPEAKING -> LISTENING
        self.assertTrue(self.sm.transition_to(ConversationState.LISTENING))
        self.assertTrue(self.sm.transition_to(ConversationState.TRANSCRIBING))
        self.assertTrue(self.sm.transition_to(ConversationState.THINKING))
        self.assertTrue(self.sm.transition_to(ConversationState.SPEAKING))
        self.assertTrue(self.sm.transition_to(ConversationState.LISTENING))

    def test_illegal_transitions_prevented(self):
        # IDLE -> SPEAKING directly is illegal
        self.assertFalse(self.sm.transition_to(ConversationState.SPEAKING))
        self.assertEqual(self.sm.current_state, ConversationState.IDLE)

        # IDLE -> TRANSCRIBING directly is illegal
        self.assertFalse(self.sm.transition_to(ConversationState.TRANSCRIBING))
        self.assertEqual(self.sm.current_state, ConversationState.IDLE)

    def test_state_listener(self):
        events = []

        def listener(old_s, new_s):
            events.append((old_s, new_s))

        self.sm.add_state_listener(listener)
        self.sm.transition_to(ConversationState.LISTENING)
        self.sm.transition_to(ConversationState.TRANSCRIBING)

        self.assertEqual(len(events), 2)
        self.assertEqual(events[0], (ConversationState.IDLE, ConversationState.LISTENING))
        self.assertEqual(events[1], (ConversationState.LISTENING, ConversationState.TRANSCRIBING))


if __name__ == "__main__":
    unittest.main()
