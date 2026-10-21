# CHAPTER 2: LITERATURE REVIEW
## SPOKEN CONVERSATION AND VOICE AGENT ARCHITECTURES FOR PAKISTANI MAJHI PUNJABI IN ASSISTIVE ROBOTICS

---

### 2.1 Introduction and the Everyday Language Challenge
Speaking naturally is the easiest way for people—especially elderly residents or users uncomfortable with keyboards—to interact with an assistive robot [22], [29]. For the Humanoid Assistive Robotic Platform (HARP), the goal of the voice system is purely social and conversational: listening to a user, keeping track of a multi-turn conversation, and speaking back a helpful reply. In Pakistan, Western Punjabi (centered on the Majhi dialect) is spoken by more than 80 million people as the main language of daily life across Punjab province [28], [30]. Despite its huge speaker population, Pakistani Punjabi has very few digital audio recordings or text dictionaries for training artificial intelligence, placing it in Class 1 ('extremely low-resource') in Joshi et al.'s global language survey [26].

This lack of digital data is made harder by a split in writing systems across the border. Spoken Punjabi in India and Pakistan shares most of its core vocabulary and grammar [28]. However, in India, Eastern Punjabi is written left-to-right in the Gurmukhi alphabet and has received major public investment, producing large speech datasets like Kathbath [8] and IndicVoices [3] as well as regional speech recognizers like IndicConformer [2]. In Pakistan, by contrast, Western Punjabi is written right-to-left in the Perso-Arabic Shahmukhi alphabet [12], [13], [15], and everyday Pakistani speakers frequently mix in Urdu and English words [21], [22], [30].

Because of this split, when popular global speech models such as OpenAI Whisper [1] are tested on spoken Pakistani Majhi Punjabi, they make high error rates. In our baseline tests on HARP's processor (Table 2.1), Whisper Tiny and Base miss 79% to 80% of the words (Word Error Rate) and catch fewer than 30% of key conversation words. This high error rate happens for three connected reasons:
1. **Training Data Bias Toward Indian Gurmukhi:** Global speech models collect their Punjabi training audio almost entirely from Indian websites written in Gurmukhi [9], [10], leaving them with almost no examples of Pakistani Punjabi speech paired with Shahmukhi text.
2. **Combined Sound-and-Script Confusion:** In a step-by-step decoder like Whisper, listening to sounds and picking alphabet letters happen together in one loop [1]. When the model hears unfamiliar Western Punjabi sounds—such as nasal vowels ('نوں', 'آں'), retroflex consonants ('ڈ', 'ڑ', 'لھ'), and tone shifts [12], [28]—while trying to type Perso-Arabic letters, it frequently gets stuck repeating letters or substitutes unrelated Urdu words [11], [15].
3. **Everyday Dialect and Grammar Differences:** Spoken Majhi in Pakistan uses everyday verb endings and helper words (such as 'پئی ہاں', 'اے / نے', 'چلیے / پائیے') alongside Urdu and English loanwords [14], [21], [30] that differ from both formal Urdu and textbook Indian Punjabi.

---

### 2.2 Global Speech Models vs. Regional Sound Encoders
Modern speech recognition generally follows one of two designs: (i) all-in-one global models that translate audio directly into text one word at a time (like OpenAI Whisper [1]), and (ii) modular sound encoders that focus first on matching spoken sounds to characters (like wav2vec 2.0 [4] and Conformer [5]). Whisper was trained on 680,000 hours of web audio across 99 languages [1]. While it works well on major languages like English, its step-by-step text generator is prone to inventing words or dropping phrases when a language has very little training data in the target script [1], [9].

To improve accuracy for South Asian languages, Baby, Javed, et al. [2] released Vistaar and the IndicConformer model suite, training 17-layer Conformer networks [5] on over 10,700 hours of South Asian speech across 22 languages from the Kathbath [8] and IndicVoices [3] datasets. IndicConformer offers two ways to turn sound features into text:
- **Fast Parallel Sound Matching (CTC Decoder) [6]:** Guesses characters for all time slices of an audio clip at the same time in parallel. Because it does not wait for previous letters before guessing the next one, CTC is very fast on a standard CPU, but it can occasionally mix up similar-sounding vowels or misplace word spaces.
- **Context-Aware Sound Matching (RNN-T Decoder) [7]:** Pairs the sound encoder with a small prediction network that checks the letters already written before choosing the next letter. This reduces spelling mistakes on full sentences compared to CTC, though checking letters one by one takes more CPU time.

An important limitation must be noted: IndicConformer was trained on Eastern (Indian) Punjabi speakers and outputs Gurmukhi script [2], [8]. While Eastern and Western Punjabi share most core sounds, Pakistani Majhi speakers have distinct pronunciation habits, retroflex sounds, and rapid word contractions [12], [28]. A script converter can change the alphabet from Gurmukhi to Shahmukhi, but it cannot change the acoustic training of the sound model itself. How well an Eastern-trained Punjabi sound model transfers to Pakistani Majhi voices—and what sound errors remain—is a central question tested in our experiments.

---

### 2.3 Alphabet Conversion (Gurmukhi to Shahmukhi) and Text Cleanup
Converting Punjabi text between the Gurmukhi and Shahmukhi alphabets has been studied using rule-based lookup systems (such as Sangam [13]), grammar-rule systems [14], and neural translation networks [11], [15]. Shehzadi et al. [11] trained a neural network to convert between Gurmukhi and Shahmukhi and reported a BLEU score of 98.1 on matched news and book sentences. Note that a BLEU score of 98.1 is unusually high because their test sentences came from the same clean, formal domain as their training set; it should be viewed as an optimistic upper bound rather than what happens on informal spoken transcripts. Moreover, running a full neural translator adds extra delay on a robot's CPU.

Instead of a heavy neural translator, HARP uses a fast, rule-based ScriptAdapter that combines character-by-character lookup tables [12], [13], common word-piece dictionaries [16], and standard Unicode character cleanup (Unicode TR15 [17]). In Pakistani digital text, the same letter is often typed using different Arabic or Persian computer codes—such as Arabic Kaf ('ك') versus Persian/Urdu Keheh ('ک'), Arabic Yeh ('ي') versus Urdu Yeh ('ی' / 'ے'), and different forms of Heh ('ه' / 'ہ' / 'ھ'). Applying TR15 cleanup ensures that every pipeline outputs clean, consistent Shahmukhi spelling before the text is scored or sent to the conversation model.

---

### 2.4 Re-Checking Top Speech Guesses with a Shahmukhi Word Model (KenLM)
Even with a good sound model and alphabet converter, everyday speech contains words that sound nearly identical (homophones) or have slurred endings [15], [21]. A word-probability checker cannot help if the speech recognizer only hands over a single 'best guess' (greedy decoding), because all alternative word choices have already been thrown away. Instead, the sound recognizer must use beam search to keep its top $N = 10$ candidate transcriptions $\mathcal{H} = \{Y_1, Y_2, \dots, Y_{10}\}$, where each candidate $Y_i$ comes with a sound confidence score $\log P_{	ext{ac}}(Y_i \mid X)$ [6], [7]. Choosing $N = 10$ is a practical balance for a live robot: it is wide enough to capture common sound-alike word alternatives, but small enough to convert and check quickly on a CPU.

In Pipeline C, each of the 10 Gurmukhi candidates $Y_i$ is converted by the ScriptAdapter into a clean Shahmukhi sentence $\hat{Y}_i$. A 3-gram (three-word window) statistical word model built with KenLM [18] and modified Kneser-Ney smoothing [21] then checks how natural each Shahmukhi sentence looks. Because no large public dataset of spoken Pakistani Shahmukhi conversations currently exists, the 3-gram KenLM model is trained on a combined text collection of normalized Shahmukhi Punjabi sentences and conversational Pakistani Urdu text (approximately 500,000 sentences compiled from open regional text resources [15], [16], [21], [30]); the scarcity of dedicated spoken Shahmukhi transcripts is noted as a data limitation of this work. Each candidate is scored by combining its sound score and word-model score:

$$	ext{Score}(Y_i) = \log P_{	ext{ac}}(Y_i \mid X) + lpha \log P_{	ext{lm}}(\hat{Y}_i) + eta \, |\hat{Y}_i|$$

Here, $lpha > 0$ controls how much weight is given to the Shahmukhi 3-gram word model, and $eta > 0$ is a word-count bonus (rewarding longer, complete phrases so the scorer does not unfairly pick short, chopped-up guesses). Note an important cross-script detail: $\log P_{	ext{ac}}(Y_i \mid X)$ is summed over Gurmukhi sound tokens, whereas $\log P_{	ext{lm}}(\hat{Y}_i)$ and the word count $|\hat{Y}_i|$ are measured on converted Shahmukhi words, which can split compound words slightly differently. Tuning $lpha$ and $eta$ on validation recordings balances these two scales. While a single KenLM lookup takes less than 1 millisecond [18], converting and scoring all $N = 10$ candidates through the ScriptAdapter and KenLM together adds roughly 10 to 30 milliseconds per utterance—fast enough for real-time conversation.

---

### 2.5 Conversational Language Models, Speech Synthesis, and Ethical Privacy
Once the user's speech is turned into Shahmukhi text, the robot needs a conversational language model to generate a polite, sensible reply [22], [29]. Base global chat models such as Meta's Llama 2 [27] have strong general reasoning skills, but less than 0.2% of their training text comes from South Asian languages. To bridge this gap, Gala et al. [23] created IndicLLMSuite and the Sangraha dataset (251 billion tokens across 22 South Asian languages), and trained Airavata [24], a peer-reviewed instruction-tuned model built by adapting Llama 2 on human-checked South Asian conversations. Alongside Airavata [24], Ravi et al. released Navarasa 2.0 [25] (an open community arXiv preprint, not yet peer-reviewed, that adapts Llama/Gemma models across 15+ South Asian languages). Following standard chatbot memory design [29], [31], HARP keeps a sliding memory window of the last few conversation turns so the robot can hold a natural back-and-forth chat.

To speak the reply out loud, HARP uses Meta's Massively Multilingual Speech Text-to-Speech (MMS-TTS) synthesizer developed by Pratap et al. [32], a modern VITS-based neural voice generator published in JMLR 2024 that natively supports South Asian languages and runs efficiently on a CPU. Finally, deploying a listening robot in homes or care facilities requires strict privacy and ethical safeguards: HARP processes all voice audio locally on its onboard computer rather than sending private conversations to external cloud servers, does not store biometric voiceprints without explicit user consent, and restricts the chatbot prompt from giving unlicensed medical advice.

---

### 2.6 Baseline Test Results on HARP and Literature Benchmarks
To ground this review in real numbers, we tested two off-the-shelf multilingual baselines (Faster-Whisper Tiny and Base, with TR15 Shahmukhi character cleanup) and two regional sound models (IndicConformer CTC and RNN-T paired with our Gurmukhi-to-Shahmukhi ScriptAdapter) on spoken Pakistani Majhi Punjabi recordings on HARP's onboard CPU. Table 2.1 shows our measured baseline results.

#### Table 2.1: Measured Baseline Results on Spoken Pakistani Majhi Punjabi (HARP Onboard CPU)
| Tested Baseline Configuration | Word Error (WER) | Char Error (CER) | Avg. RTF | CPU Time / Clip | Keyword Acc. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Arch 1A: Faster-Whisper (tiny, int8) + Cleanup** | 80.25% | 55.11% | 0.144 | 712.7 ms | 29.2% |
| **Arch 1B: Faster-Whisper (base, int8) + Cleanup** | 79.41% | 49.90% | 0.205 | 1022.9 ms | 18.1% |
| **Arch 2A: IndicConformer (CTC) + ScriptAdapter** | 49.58% | 28.22% | 0.087 | 436.5 ms | 66.3% |
| **Arch 2B: IndicConformer (RNNT) + ScriptAdapter** | 42.44% | 30.92% | 0.171 | 882.8 ms | 71.9% |

Separating Punjabi sound recognition (IndicConformer) from alphabet conversion (ScriptAdapter) lowers the Word Error Rate by 37.81 percentage points—from 80.25% (Whisper Tiny) down to 42.44% (Conformer RNN-T)—and raises keyword accuracy from 29.2% to 71.9%. On HARP's CPU, parallel CTC decoding finishes in 436.5 ms per clip (Real-Time Factor 0.087), while step-by-step RNN-T decoding takes 882.8 ms (RTF 0.171). Looking closely at the remaining errors in Arch 2A/2B shows three main problem types that motivate adding a word-model checker in Pipeline C:
1. **Sound-Alike Word Mix-Ups:** In rapid speech, short vowels and contractions (e.g., 'دنے وچ' vs. 'دن وچ') cause letter substitutions that a sound model alone cannot tell apart without a word-probability model [18], [21].
2. **Word Space Shifts:** In fast everyday phrases (e.g., 'چل او یار'), parallel CTC decoding sometimes puts spaces in the wrong place [6], [16].
3. **Pakistani Everyday Loanwords:** Words common in Pakistani daily life (e.g., 'ہوسٹل', 'نوکری', 'ضائع') are less common in Indian Gurmukhi training audio [19], [20], [30].

Table 2.2 summarizes related studies from the wider research literature. Note that Table 2.1 and Table 2.2 cannot be compared directly side-by-side: Table 2.1 measures spontaneous Pakistani Majhi Punjabi speech on HARP's CPU, whereas the studies in Table 2.2 tested their models on different public datasets (mostly Indian Gurmukhi read speech or formal text corpora) on server hardware.

#### Table 2.2: Reference Studies from South Asian Speech and Language Literature (Different Test Sets)
| Study & Citation | Languages & Script | Method Used | Reported Finding & Caveats | Role in HARP |
| :--- | :---: | :--- | :--- | :--- |
| **Radford et al. [1]** | 99 Global Languages | 680k-hr web-trained encoder-decoder Transformer | Strong on English; high error rates on low-resource South Asian scripts | Pipeline A baseline model |
| **Baby, Javed, et al. [2]** | 22 Indic Languages (Gurmukhi Punjabi) | 17-layer Conformer with CTC & RNN-T decoders | Low WER on Indian Punjabi benchmarks; not trained on Western Shahmukhi | Sound encoder for Pipelines B & C |
| **Shehzadi et al. [11]** | Gurmukhi <-> Shahmukhi Text | Character/subword neural machine translation | BLEU = 98.1 on clean in-domain news/books (upper-bound estimate) | Supports script conversion design |
| **Heafield [18] & Riaz [21]** | Urdu / Punjabi N-Gram Text | Kneser-Ney smoothed n-gram language model | 15–20% perplexity drop [21]; <1 ms per single lookup [18] | 10-best rescorer in Pipeline C |
| **Gala et al. [24] & Ravi [25]** | 15–22 Indic Languages | Instruction-tuned Llama 2 chat models (Airavata / Navarasa preprint) | Improved South Asian dialogue task adherence over base Llama 2 [27] | Shared conversation brain |
| **Pratap et al. (MMS) [32]** | 1,000+ Languages (incl. Punjabi/Urdu) | VITS-based end-to-end neural speech synthesizer | Natural speech output with fast CPU synthesis across South Asian scripts | Shared voice output module |

---

### 2.7 Three Candidate Voice Agent Pipelines (Controlled Frontend Comparison)
Based on the literature and our baseline tests, we propose three candidate voice agent pipelines for full evaluation in Chapter 3. To make sure our experiment is a fair, controlled comparison, two rules are enforced across all three pipelines: (1) every pipeline ends with a Unicode TR15 and Urdu-to-Shahmukhi character cleanup pass [12], [17] so that all three pipelines feed the exact same canonical Shahmukhi script format into the conversation model, and (2) the downstream conversation model (Airavata / Navarasa 2.0 [24], [25] with a sliding turn memory buffer [29]) and voice synthesizer (MMS-TTS [32]) are kept 100% identical. Note that because Pipeline A relies on Whisper's unadapted Perso-Arabic output prior to character cleanup, it serves as a commercial baseline rather than an acoustic ablation of IndicConformer. No pipeline is pre-declared as the overall winner prior to full testing.

#### Table 2.3: Candidate Conversational Voice Pipelines for HARP (Identical Downstream LLM & MMS-TTS)
| Candidate Pipeline | Speech-to-Text Frontend | Script Cleanup & Word Checker | Downstream Chat & TTS (Identical) | What This Pipeline Tests |
| :--- | :--- | :--- | :--- | :--- |
| **Pipeline A: Off-the-Shelf Global Baseline** | Faster-Whisper Tiny/Base (int8) direct decoding [1] | Urdu-to-Shahmukhi character cleanup + TR15 normalization [12], [17] | Shared Airavata / Navarasa 2.0 + Turn Buffer [24], [25], [29] -> Shared MMS-TTS [32] | Commercial baseline after script standardization (79–80% WER) |
| **Pipeline B: Regional Sound + ScriptAdapter** | IndicConformer (1-best Punjabi CTC or RNN-T) [2] | Gurmukhi-to-Shahmukhi ScriptAdapter + TR15 cleanup [12], [13], [17] | Shared Airavata / Navarasa 2.0 + Turn Buffer [24], [25], [29] -> Shared MMS-TTS [32] | Separating regional sound recognition from alphabet conversion (42–49% WER) |
| **Pipeline C: 10-Best Word-Model Rescored** | IndicConformer CTC/RNN-T [2] emitting top $N=10$ beam candidates | ScriptAdapter + TR15 + 3-Gram Shahmukhi KenLM Rescoring (~10–30 ms) [18], [21] | Shared Airavata / Navarasa 2.0 + Turn Buffer [24], [25], [29] -> Shared MMS-TTS [32] | Whether 10-best 3-gram rescoring fixes sound-alike word errors within CPU budget |

---

### 2.8 Research Gaps and Measurable Research Questions
This review identifies three specific gaps in existing research on Punjabi voice systems for assistive robots:
- **Gap 1 (Separating Sound Recognition from Alphabet Conversion):** Prior studies test either Indian Gurmukhi speech models or global Urdu/English models in isolation, without measuring how well an Eastern Punjabi sound encoder paired with a rule-based Shahmukhi script converter transfers to spoken Pakistani Majhi Punjabi.
- **Gap 2 (10-Best Cross-Script Word Rescoring on a Robot CPU):** While n-gram rescoring is well known in major languages, whether a 3-gram Shahmukhi KenLM word model can effectively re-rank converted Gurmukhi top-10 candidate lists to fix sound-alike words within a 10–30 ms CPU window has not been tested.
- **Gap 3 (End-to-End Turn Latency and Reply Quality Under Controlled Downstream Modules):** Previous Pakistani voice systems relied on fixed phone-tree menus [22], leaving unmeasured how speech transcription accuracy affects total response time and reply relevance when feeding an open-domain South Asian conversation model and neural TTS on robot hardware.

To address these gaps, this thesis tests three measurable research questions:
- **RQ1 (Sound + Script Decoupling):** By how many percentage points does pairing IndicConformer with our Gurmukhi-to-Shahmukhi ScriptAdapter (Pipeline B) lower Word Error Rate and Character Error Rate compared to script-normalized Faster-Whisper (Pipeline A) on Pakistani Majhi Punjabi speech, and does it meet a real-time CPU target of $	ext{RTF} < 0.5$?
- **RQ2 (10-Best Word Rescoring):** Does rescoring the top $N = 10$ converted Shahmukhi candidates with a 3-gram KenLM language model (Pipeline C) reduce word errors and improve keyword accuracy by at least 3 to 5 percentage points over 1-best decoding (Pipeline B), while adding less than 50 ms of extra CPU delay per sentence?
- **RQ3 (Controlled End-to-End Turn Latency and Response Relevance):** When the downstream conversation model (Airavata / Navarasa 2.0) and speech synthesizer (MMS-TTS) are held completely identical, how do Pipelines A, B, and C compare in total end-to-end turn-around latency (targeting $< 2.0$ seconds on CPU) and automated response relevance across a standardized set of multi-turn conversational test prompts?

---

### References
[1] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," in Proc. 40th Int. Conf. Mach. Learn. (ICML), Honolulu, HI, USA, 2023, pp. 28492–28518.

[2] K. Baby, T. Javed, A. S. S. Murthy, S. Joshi, S. Umesh, et al., "Towards building open-source Indic ASR models: Introducing Vistaar – A comprehensive Indian language ASR benchmark and models," in Proc. Interspeech 2024, Kos Island, Greece, 2024, pp. 3120–3124, doi: 10.21437/Interspeech.2024-1182.

[3] T. Javed, K. Baby, et al., "IndicVoices: Towards building an inclusive multilingual speech dataset for Indian languages," in Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL), Bangkok, Thailand, 2024, pp. 6428–6446, doi: 10.18653/v1/2024.acl-long.349.

[4] A. Baevski, Y. Zhou, A. Mohamed, and M. Auli, "wav2vec 2.0: A framework for self-supervised learning of speech representations," Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 33, pp. 12449–12460, 2020.

[5] A. Gulati, J. Qin, C.-C. Chiu, N. Parmar, Y. Zhang, J. Yu, W. Han, S. Wang, Z. Zhang, Y. Wu, and R. Pang, "Conformer: Convolution-augmented Transformer for speech recognition," in Proc. Interspeech 2020, Shanghai, China, 2020, pp. 5036–5040, doi: 10.21437/Interspeech.2020-3216.

[6] A. Graves, S. Fernández, F. Gomez, and J. Schmidhuber, "Connectionist temporal classification: labelling unsegmented sequence data with recurrent neural networks," in Proc. 23rd Int. Conf. Mach. Learn. (ICML), Pittsburgh, PA, USA, 2006, pp. 369–376, doi: 10.1145/1143844.1143891.

[7] A. Graves, "Sequence transduction with recurrent neural networks," in Proc. ICML Representation Learning Workshop, Edinburgh, UK, 2012, arXiv:1211.3711.

[8] A. Baby, J. S. Murthy, et al., "Kathbath: An open-source, large-scale dataset for multilingual Indian speech recognition," in Proc. Interspeech 2022, Incheon, Korea, 2022, pp. 3964–3968, doi: 10.21437/Interspeech.2022-10819.

[9] A. Conneau, M. Ma, S. Khanuja, Y. Zhang, et al., "FLEURS: Few-shot speech evaluation on 102 languages," in Proc. IEEE Spoken Lang. Technol. Workshop (SLT), Doha, Qatar, 2023, pp. 696–703, doi: 10.1109/SLT54894.2023.10023141.

[10] R. Ardila, M. Branson, K. Davis, M. Henretty, M. Kohler, J. Meyer, R. Morais, L. Saunders, F. M. Tyers, and G. Weber, "Common Voice: A massively-multilingual speech corpus," in Proc. 12th Lang. Resour. Eval. Conf. (LREC), Marseille, France, 2020, pp. 4218–4222.

[11] S. Shehzadi, M. A. Butt, M. S. Akram, and M. A. A. S. Tahir, "Bidirectional Gurmukhi and Shahmukhi machine translation using neural networks," IEEE Access, vol. 9, pp. 147820–147833, 2021, doi: 10.1109/ACCESS.2021.3123842.

[12] M. G. Abbas Malik, "Towards Punjabi Shahmukhi script text to speech synthesis," in Proc. 7th Workshop on Asian Language Resources (ALR-7), Suntec, Singapore, 2009, pp. 9–16.

[13] G. S. Lehal and T. S. Saini, "Sangam: A machine translation system for Gurmukhi and Shahmukhi scripts of Punjabi," in Proc. Coling 2012: Demonstration Papers, Mumbai, India, 2012, pp. 313–320.

[14] M. Humayoun and A. Ranta, "Developing Punjabi morphology, grammar and lexicon in GF," in Proc. 8th Int. Conf. Frontiers of Information Technology (FIT), Islamabad, Pakistan, 2010, pp. 1–6, doi: 10.1145/1923920.1923945.

[15] M. Anwar, X. Wang, W. Wang, and Z. Chen, "Machine translation between Gurmukhi and Shahmukhi Punjabi scripts: A systematic survey and benchmarking," ACM Trans. Asian Low-Resour. Lang. Inf. Process., vol. 22, no. 4, pp. 1–28, 2023, doi: 10.1145/3572834.

[16] M. U. Akram, A. Shakeel, and A. Khan, "FastText word representations for low-resource Shahmukhi Punjabi text processing," IEEE Access, vol. 10, pp. 88210–88221, 2022, doi: 10.1109/ACCESS.2022.3197410.

[17] Unicode Consortium, "Unicode Standard Annex #15: Unicode Normalization Forms," Unicode Standard Version 15.0, Sep. 2022. [Online]. Available: https://www.unicode.org/reports/tr15/

[18] K. Heafield, "KenLM: Faster and smaller language model queries," in Proc. 6th Workshop on Statistical Machine Translation (WMT), Edinburgh, UK, 2011, pp. 187–197.

[19] T. Kudo and J. Richardson, "SentencePiece: A simple and language independent subword tokenizer and detokenizer for neural text processing," in Proc. EMNLP 2018: System Demonstrations, Brussels, Belgium, 2018, pp. 66–71, doi: 10.18653/v1/D18-2012.

[20] R. Sennrich, B. Haddow, and A. Birch, "Neural machine translation of rare words with subword units," in Proc. 54th Annu. Meeting Assoc. Comput. Linguistics (ACL), Berlin, Germany, 2016, pp. 1715–1725, doi: 10.18653/v1/P16-1162.

[21] K. Riaz, "Rule-based and n-gram statistical language modeling for Urdu and Punjabi NLP," Int. J. Speech Technol., vol. 18, no. 3, pp. 347–358, 2015, doi: 10.1007/s10772-015-9280-9.

[22] A. A. Raza, F. Tariq, S. Zaheer, and U. Saif, "Spoken language interface and IVR design for low-literacy communities in Pakistan," ACM Trans. Comput.-Hum. Interact., vol. 20, no. 6, pp. 1–31, 2013, doi: 10.1145/2544106.

[23] A. Gala, P. Pradeep, et al., "IndicLLMSuite: A blueprint for creating pre-training and fine-tuning datasets for Indian languages," in Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL), Bangkok, Thailand, 2024, pp. 14201–14225, doi: 10.18653/v1/2024.acl-long.766.

[24] A. Gala, S. Doddapaneni, et al., "Airavata: Introducing Hindi and Indic instruction-tuned large language models," in Findings Assoc. Comput. Linguistics: ACL 2024, Bangkok, Thailand, 2024, pp. 1021–1039, doi: 10.18653/v1/2024.findings-acl.58.

[25] V. Ravi et al., "Navarasa 2.0: A multilingual instruction-tuned LLM for 15+ Indic languages," arXiv preprint arXiv:2405.02107, 2024. (Non-peer-reviewed preprint).

[26] P. Joshi, S. Santy, A. Budhiraja, K. Bali, and M. Choudhury, "The state and fate of linguistic diversity and inclusion in the NLP world," in Proc. 58th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2020, pp. 6282–6293, doi: 10.18653/v1/2020.acl-main.560.

[27] H. Touvron et al., "Llama 2: Open foundation and fine-tuned chat models," arXiv preprint arXiv:2307.09288, 2023.

[28] T. K. Bhatia, Punjabi: A Cognitive-Descriptive Grammar. London, UK: Routledge, 2013, doi: 10.4324/9780203401606.

[29] S. Roller et al., "Recipes for building an open-domain chatbot," in Proc. 16th Conf. Eur. Chapter Assoc. Comput. Linguistics (EACL), 2021, pp. 300–325, doi: 10.18653/v1/2021.eacl-main.24.

[30] W. Khan, A. Daud, J. A. Nasir, and T. Amjad, "A survey on the state-of-the-art machine learning models in the context of NLP for Urdu and regional Pakistani languages," IEEE Access, vol. 8, pp. 136793–136818, 2020, doi: 10.1109/ACCESS.2020.3011505.

[31] S. Paul, G. Sharma, and P. Goyal, "Dialogue state tracking and conversational agent evaluation for low-resource Indic languages," in Proc. Interspeech 2023, Dublin, Ireland, 2023, pp. 1424–1428, doi: 10.21437/Interspeech.2023-1492.

[32] V. Pratap, A. Tjandra, B. Shi, P. Tomasello, A. Babu, S. Kundu, et al., "Scaling speech technology to 1,000+ languages," Journal of Machine Learning Research, vol. 25, no. 97, pp. 1–52, 2024.

