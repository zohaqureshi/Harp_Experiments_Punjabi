"""Unit tests for GroundedMajhiAgent."""

import unittest
from conversation.grounded_agent import GroundedMajhiAgent


class TestGroundedMajhiAgent(unittest.TestCase):

    def setUp(self):
        self.agent = GroundedMajhiAgent()

    def test_empathy_grounding(self):
        text = "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں۔"
        res = self.agent.ground(text)
        self.assertEqual(res.primary_intent, "COMFORT_EMPATHY")
        self.assertEqual(res.affective_state, "EXHAUSTED_DEMORALIZED")
        self.assertEqual(res.robot_action, "HARP_EMPATHETIC_NOD_AND_LEAN")
        self.assertIn("سست ہو جاندا اے", res.spoken_reply_majhi)
        self.assertEqual(res.ros2_payload["parameters"]["head_pitch"], 5.0)

    def test_outing_grounding(self):
        text = "رولا پاون چلو، باہر چلیے رولا پائیے"
        res = self.agent.ground(text)
        self.assertEqual(res.primary_intent, "RECREATION_OUTING")
        self.assertEqual(res.affective_state, "PLAYFUL_SOCIAL")
        self.assertEqual(res.robot_action, "HARP_OUTDOOR_ESCORT_PREPARATION")
        self.assertEqual(res.ros2_payload["parameters"]["mobility_mode"], "ESCORT")

    def test_job_hostel_grounding(self):
        text = "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں"
        res = self.agent.ground(text)
        self.assertEqual(res.primary_intent, "ASSIST_ACCOMMODATION")
        self.assertEqual(res.affective_state, "HOPEFUL_EXCITED")
        self.assertIn("مبارکاں", res.spoken_reply_majhi)


if __name__ == "__main__":
    unittest.main()
