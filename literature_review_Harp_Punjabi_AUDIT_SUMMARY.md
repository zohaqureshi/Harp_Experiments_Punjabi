# HARP Punjabi Voice Agent Literature Review: Revision & Audit Summary

**Review Topic:** Spoken Conversation and Voice Agent Architectures for Pakistani Majhi Punjabi in Assistive Robotics  
**Total References:** 32

---

## Summary of Fixes Applied from Academic Critique

1. **Plain, Layman-Friendly Language Throughout:** Removed dense speech-processing jargon ("non-autoregressive token alignments", "orthographic and geographic divide", "conditional independence assumption") and replaced them with clear everyday explanations ("fast parallel sound matching", "split in writing systems across the border", "guessing letters at the same time without waiting for previous letters").
2. **Fixed Pipeline A Controlled Variable Issue (Critique 2.1):** Added a Unicode TR15 and Urdu-to-Shahmukhi character standardization step to Pipeline A so all three pipelines feed the exact same canonical Shahmukhi script format into the shared conversation model, and explicitly noted Pipeline A's role as a commercial baseline.
3. **Specified KenLM Training Corpus & N-Gram Order (Critique 2.2):** Defined Pipeline C's word model as a 3-gram KenLM model with modified Kneser-Ney smoothing trained on an open combined collection of normalized Shahmukhi Punjabi and conversational Pakistani Urdu text (~500,000 sentences [15], [16], [21], [30]), while explicitly acknowledging the lack of a dedicated large spoken Shahmukhi corpus as a study limitation.
4. **Fixed Shallow Fusion Equation Sign & Cross-Script Token Space Note (Critique 2.3):** Clarified that $\beta > 0$ is a word-count bonus (rewarding complete phrases rather than penalizing them) and explicitly explained the cross-script scoring detail (acoustic score in Gurmukhi tokens vs. language score and length bonus in converted Shahmukhi words).
5. **Defined Beam Width $N = 10$ (Critique 2.4):** Specified $N = 10$ as the candidate list size and justified why 10 balances word-alternative coverage against real-time CPU speed.
6. **Acknowledged Eastern vs. Western Punjabi Pronunciation Transfer Limitation (Critique 2.5):** Added a clear discussion in Section 2.2 explaining that IndicConformer was trained on Eastern (Indian) Punjabi voices, so Western Majhi pronunciation differences remain an acoustic transfer limitation that our experiments measure directly.
7. **Qualified Shehzadi et al. [11] BLEU 98.1 Score (Critique 2.6):** Added an explicit caveat that BLEU 98.1 was measured on clean, in-domain formal news/book text and represents an optimistic upper bound rather than spoken conversation performance.
8. **Replaced Outdated VoiceLoop (2018) with Modern Meta MMS-TTS (2024) (Critique 2.7):** Replaced reference [32] with Pratap et al. (Meta MMS-TTS, JMLR 2024), a modern VITS-based neural speech synthesizer that natively supports South Asian languages on CPU.
9. **Flagged Navarasa 2.0 as an Unreviewed Preprint & Removed Unverified '8+ Turns' Claim (Critique 2.8):** Explicitly labeled Navarasa 2.0 [25] as an arXiv preprint alongside peer-reviewed Airavata (ACL 2024) [24] and removed the unverified '8+ turns' claim.
10. **Added Citations for >80 Million Speakers & Removed Unused Padding Refs (Critique 2.9, 2.14):** Replaced unused padding refs [28] (IndicBART) and [30] (OPT) with Bhatia (Routledge Punjabi Grammar, documenting >80M Western Punjabi speakers) [28] and Khan et al. (IEEE Access survey on Pakistani regional languages) [30], and explained Llama 2 [27] specifically as the base model adapted by Airavata/Navarasa.
11. **Consolidated Whisper Failure Reasons (Critique 2.10):** Merged overlapping phonetic and orthographic points into 3 clear, non-overlapping causes.
12. **Redesigned Research Questions to Be Measurable Without an Unscheduled User Study (Critique 2.11):** Scoped RQ1, RQ2, and RQ3 around concrete, testable benchmarks (WER/CER drop, RTF < 0.5, 3–5% keyword gain in <50 ms, and <2.0 s total turn latency + automated reply relevance on standardized test prompts).
13. **Added Explicit Non-Comparability Caveat Between Table 2.1 and Table 2.2 (Critique 2.12):** Clarified that Table 2.1 (HARP's own Pakistani Majhi audio on onboard CPU) and Table 2.2 (public Indian/global datasets on server hardware) cannot be compared directly side-by-side.
14. **Provided Realistic Total Rescoring Latency (10–30 ms) (Critique 2.13):** Distinguished single KenLM lookup time (<1 ms) from total 10-best ScriptAdapter + KenLM rescoring time (~10–30 ms per sentence).
15. **Added Voice Privacy & Ethical Safeguards (Critique 3.1):** Added local CPU processing (no cloud upload of private home/care conversations), no biometric voiceprint storage, and medical-advice safety filtering.
