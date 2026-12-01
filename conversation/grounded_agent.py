"""Grounded Conversational Agent & Affective Intent Engine for HARP.

Bridges Pakistani Majhi Punjabi Spoken Language Understanding into Embodied
Assistive Robotics:
1. Intent Classification (Empathy, Recreation, Navigation, Assistance, Emergency)
2. Affective Valence & Emotion Detection (Demoralized, Playful, Stressed, Cheerful)
3. Physical Robot Action Mapping (GENTLE_APPROACH, EMPATHETIC_NOD, OUTDOOR_ESCORT, INFO_DISPLAY)
4. ROS 2 Structured Payload Generation
"""

from dataclasses import dataclass, field
import json
import re
import time
from typing import Any, Dict, List, Optional


@dataclass
class GroundedIntentResult:
    """Structured result of robot intention and affective analysis."""
    raw_text: str
    canonical_shahmukhi: str
    primary_intent: str
    affective_state: str
    confidence: float
    robot_action: str
    ros2_payload: Dict[str, Any]
    spoken_reply_majhi: str
    spoken_reply_phonetic: str


class GroundedMajhiAgent:
    """Embodied Robotic Dialogue & Intent Grounding Engine for HARP."""

    def __init__(self):
        # Intent signatures mapped to Majhi phrases and linguistic markers
        self.intent_rules = [
            {
                "intent": "COMFORT_EMPATHY",
                "patterns": [
                    r"\bضائع\s+کر\s+دتا\b",
                    r"\bکجھ\s+نئیں\s+کیتا\b",
                    r"\bتھک\s+گیا\b",
                    r"\bپریشان\b",
                    r"\bدل\s+اداس\b",
                    r"\bاکلاپا\b",
                    r"\bسارا\s+دن\b",
                ],
                "affective_state": "EXHAUSTED_DEMORALIZED",
                "robot_action": "HARP_EMPATHETIC_NOD_AND_LEAN",
                "reply": "کوئی گل نئیں جی! کدی کدی انسان سست ہو جاندا اے، تسیں اج آرام کرو تے کل توں نوی شروعات کریو۔",
                "reply_phonetic": "کوئی گَل نَئیں جی! کَدی کَدی اِنسان سُست ہو جاندا اے، تُسیں اَج آرام کرو۔",
            },
            {
                "intent": "RECREATION_OUTING",
                "patterns": [
                    r"\bرولا\s+پاون\b",
                    r"\bرولا\s+پائیے\b",
                    r"\bباہر\s+چلیے\b",
                    r"\bسیر\s+کرن\b",
                    r"\bچلو\s+باہر\b",
                    r"\bہلا\s+گلا\b",
                ],
                "affective_state": "PLAYFUL_SOCIAL",
                "robot_action": "HARP_OUTDOOR_ESCORT_PREPARATION",
                "reply": "ہاں جی چلو! باہر چلیے، تھوڑا ہلا گلا تے رولا پانے آں، رونق لائیے!",
                "reply_phonetic": "ہاں جی چَلو! باہَر چَلِیے، تھوڑا ہَلا گُلا تے رَولا پانے آں، رَونَق لائِیے!",
            },
            {
                "intent": "ASSIST_ACCOMMODATION",
                "patterns": [
                    r"\bہوسٹل\b",
                    r"\bنوکری\s+لگی\b",
                    r"\bرہن\s+واسطے\b",
                    r"\bنویں\s+نویں\b",
                    r"\bلبھدی\s+پئی\b",
                    r"\bکرایہ\b",
                ],
                "affective_state": "HOPEFUL_EXCITED",
                "robot_action": "HARP_DISPLAY_INFO_AND_GESTURE",
                "reply": "مبارکاں جی! نوکری دی بہت بہت ودھائی۔ تہاڈے رہن واسطے صاف ستھرا تے محفوظ ہوسٹل لبھن وچ میں تہاڈی پوری مدد کرنی آں۔",
                "reply_phonetic": "مُبارَکاں جی! نَوکری دی بَہُت بَہُت وَدھائی۔ تُہاڈے رَہَن واسطے ہوسٹَل لَبھن وِچ مَیں مَدَد کرنی آں۔",
            },
            {
                "intent": "GREETING_RESPECT",
                "patterns": [
                    r"\bسلام\b",
                    r"\bکداں\s+او\b",
                    r"\bکی\s+حال\b",
                    r"\bست\s+سری\s+اکال\b",
                    r"\bجی\s+آیاں\s+نوں\b",
                ],
                "affective_state": "WARM_POLITE",
                "robot_action": "HARP_BOW_AND_ARM_WAVE",
                "reply": "وعلیکم السلام جی! میں HARP روبوٹ آں۔ دسو جی میں تہاڈی کی خدمت کر سکدا آں؟",
                "reply_phonetic": "وَعَلَیکُم السَّلام جی! مَیں ہارپ روبوٹ آں۔ دَسّو جی کی خِدمَت کراں؟",
            },
            {
                "intent": "EMERGENCY_ASSIST",
                "patterns": [
                    r"\bمدد\b",
                    r"\bڈاکٹر\b",
                    r"\bدوائی\b",
                    r"\bچکر\b",
                    r"\bدرد\b",
                    r"\bڈگ\s+پیا\b",
                ],
                "affective_state": "URGENT_DISTRESSED",
                "robot_action": "HARP_EMERGENCY_ALERT_AND_APPROACH",
                "reply": "فکر نہ کرو جی! میں فوراً مدد لئی رابطہ کر رہیا آں۔ تسیں سکون نال بیٹھ جاؤ۔",
                "reply_phonetic": "فِکَر نہ کرو جی! مَیں فوراً مَدَد لَئی رابِطہ کر رَہیا آں۔",
            },
        ]

    def ground(self, canonical_text: str) -> GroundedIntentResult:
        """Analyze canonical Majhi text and produce grounded robotic intent."""
        text = canonical_text.strip()
        matched_intent = "OPEN_CASUAL_DIALOGUE"
        matched_affect = "NEUTRAL"
        matched_action = "HARP_ATTENTIVE_IDLE"
        reply = "جی بلکل، میں تہاڈی گل سن لئی اے۔ دسو ہور کی خدمت کراں؟"
        reply_phonetic = "جی بِلکُل، مَیں تُہاڈی گَل سُن لَئی اے۔ دَسّو ہور کی خِدمَت کراں؟"
        confidence = 0.5

        for rule in self.intent_rules:
            for pattern in rule["patterns"]:
                if re.search(pattern, text, re.UNICODE | re.IGNORECASE):
                    matched_intent = rule["intent"]
                    matched_affect = rule["affective_state"]
                    matched_action = rule["robot_action"]
                    reply = rule["reply"]
                    reply_phonetic = rule["reply_phonetic"]
                    confidence = 0.95
                    break
            if confidence > 0.8:
                break

        # Generate ROS 2 Action Payload
        ros2_payload = {
            "timestamp": time.time(),
            "target_node": "harp_body_controller",
            "action": matched_action,
            "affective_state": matched_affect,
            "intent": matched_intent,
            "parameters": {
                "head_yaw": 0.0,
                "head_pitch": 5.0 if "NOD" in matched_action else 0.0,
                "arm_gesture": "WAVE" if "WAVE" in matched_action else "OPEN_PALM",
                "mobility_mode": "ESCORT" if "OUTDOOR" in matched_action else "STATIONARY",
                "speaker_urgency": "HIGH" if "EMERGENCY" in matched_intent else "NORMAL",
            },
        }

        return GroundedIntentResult(
            raw_text=text,
            canonical_shahmukhi=text,
            primary_intent=matched_intent,
            affective_state=matched_affect,
            confidence=confidence,
            robot_action=matched_action,
            ros2_payload=ros2_payload,
            spoken_reply_majhi=reply,
            spoken_reply_phonetic=reply_phonetic,
        )


if __name__ == "__main__":
    agent = GroundedMajhiAgent()
    samples = [
        "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں۔",
        "رولا پاون چلو، باہر چلیے رولا پائیے",
        "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
    ]
    for s in samples:
        res = agent.ground(s)
        print(f"\n[Input]:  {res.canonical_shahmukhi}")
        print(f"[Intent]: {res.primary_intent} ({res.affective_state})")
        print(f"[Action]: {res.robot_action}")
        print(f"[Reply]:  {res.spoken_reply_majhi}")
        print(f"[ROS 2]:  {json.dumps(res.ros2_payload['parameters'])}")
