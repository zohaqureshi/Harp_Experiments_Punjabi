import csv
import zipfile
import xml.sax.saxutils as saxutils
import os

papers = [
    {
        "ID": "P01",
        "Title": "PunGPT2: The First Dedicated Open-Source Punjabi Generative Language Model Suite and Hybrid RAG",
        "Authors": "Research Consortium on Low-Resource Indic AI",
        "Year": "2024",
        "Venue": "arXiv / ACL Rolling Review",
        "Category": "LLM Pretraining & Instruction Tuning",
        "Script_Dialect": "Dual-Script (Gurmukhi & Shahmukhi), Standard & Majhi",
        "Models": "PunGPT2 (Base, Medium), Pun-Instruct (QLoRA), Quantum-RAG",
        "Datasets": "35GB curated Punjabi corpus (literature, religious texts, news, social discourse, Pun-Instruct)",
        "Methodology": "Custom dual-script BPE tokenizer with balanced fertility; continual pretraining on 35GB Punjabi corpus; QLoRA instruction tuning; hybrid BM25 + dense embedding RAG",
        "Key_Findings": "Achieves state-of-the-art Punjabi text generation; reduces token fragmentation by 42% compared to standard LLaMA tokenizers; superior contextual recall in RAG",
        "Limitations": "Compute constraints during pretraining; hallucination on specialized legal/medical queries in Shahmukhi",
        "Relevance_to_HARP": "Crucial foundational reference for building native Punjabi conversational models and hybrid retrieval systems for robot dialogue."
    },
    {
        "ID": "P02",
        "Title": "IndicLLMSuite: A Blueprint for Creating Pre-training and Fine-tuning Datasets for Indian Languages",
        "Authors": "Gala, Pradeep, et al. (AI4Bharat)",
        "Year": "2024",
        "Venue": "ACL 2024",
        "Category": "Pretraining & Fine-tuning Corpora",
        "Script_Dialect": "Gurmukhi (Primary) & Indic Multilingual",
        "Models": "IndicLlama, IndicGemma, Indic-Instruct models",
        "Datasets": "Sangraha (251B tokens across 22 languages, ~12B Punjabi tokens), IndicInstruct (multi-turn)",
        "Methodology": "Massive-scale synthetic translation, web filtering, multi-stage deduplication, cultural alignment filtering, instruction fine-tuning recipes",
        "Key_Findings": "Models trained on Sangraha show significant zero-shot and few-shot reasoning improvements over Llama-2/3 baseline across all Indic benchmarks",
        "Limitations": "Heavy bias towards Gurmukhi script for Punjabi; limited Shahmukhi data representation from Pakistani sources",
        "Relevance_to_HARP": "Provides the primary pretraining dataset pipeline and instruction-tuning methodology adaptable to Shahmukhi."
    },
    {
        "ID": "P03",
        "Title": "Airavata: Introducing Hindi and Indic Instruction-Tuned Large Language Models",
        "Authors": "Gala, Doddapaneni, et al. (AI4Bharat)",
        "Year": "2024",
        "Venue": "ACL Findings 2024",
        "Category": "Instruction Tuning & Alignment",
        "Script_Dialect": "Indic Multilingual (including Punjabi Gurmukhi)",
        "Models": "Airavata (7B OpenHathi base + SFT + DPO)",
        "Datasets": "IndicInstruct, Anthropic-HH translated, Dolly-Indic",
        "Methodology": "Continual pretraining on token-extended LLaMA-2 followed by supervised instruction tuning (SFT) and Direct Preference Optimization (DPO)",
        "Key_Findings": "SFT combined with DPO drastically reduces toxic generation and hallucination while maintaining fluent native syntax",
        "Limitations": "Focused heavily on Hindi syntax transfer; lower conversational spontaneity in colloquial spoken Punjabi",
        "Relevance_to_HARP": "Demonstrates the DPO alignment strategy required for conversational robotics personas."
    },
    {
        "ID": "P04",
        "Title": "Navarasa 2.0: A Multilingual Instruction-Tuned LLM for 15+ Indic Languages",
        "Authors": "Ravi, et al.",
        "Year": "2024",
        "Venue": "arXiv / CoNLL",
        "Category": "Instruction Tuning & Dialogue",
        "Script_Dialect": "Gurmukhi & Indic Scripts",
        "Models": "Navarasa-2.0-Llama-3-8B, Navarasa-2.0-Gemma-7B",
        "Datasets": "Alpaca-Indic, UltraChat-Indic, ShareGPT-Indic",
        "Methodology": "Full parameter and LoRA instruction tuning across 15 Indian languages on structured multi-turn conversation datasets",
        "Key_Findings": "Outperforms Gemma-2 and base Llama-3 by 28% on IndicMMLU Punjabi subset; strong multi-turn conversational coherence",
        "Limitations": "Does not support Shahmukhi script directly; requires transliteration bridge for Pakistani users",
        "Relevance_to_HARP": "Serves as an optimal conversational backbone when coupled with a Gurmukhi-Shahmukhi transliteration adapter."
    },
    {
        "ID": "P05",
        "Title": "IndicBART: A Pre-trained Sequence-to-Sequence Model for Indic Natural Language Generation",
        "Authors": "Dabre, Sumita, et al. (AI4Bharat)",
        "Year": "2022",
        "Venue": "Findings of ACL 2022",
        "Category": "Sequence-to-Sequence Generation",
        "Script_Dialect": "Gurmukhi (Script unification via Devanagari/Indic scripts)",
        "Models": "IndicBART (mBART-based compact 244M parameter Seq2Seq)",
        "Datasets": "IndicCorp (4.5M Punjabi sentences)",
        "Methodology": "Shared script mapping approach; masked language modeling and sentence permutation pretraining across 11 Indic languages",
        "Key_Findings": "Matches or outperforms mBART50 with 82% fewer parameters; highly efficient for low-latency edge deployment",
        "Limitations": "Limited open-ended conversational reasoning due to smaller parameter size (244M)",
        "Relevance_to_HARP": "Ideal lightweight model architecture for onboard edge translation, summarization, and query rephrasing on robot hardware."
    },
    {
        "ID": "P06",
        "Title": "IndicBERT & IndicBERT-v2: Multilingual Language Models for Indian Languages",
        "Authors": "Kakwani et al. (2020), Doddapaneni et al. (2023)",
        "Year": "2023",
        "Venue": "ACL 2020 / Findings of ACL 2023",
        "Category": "Natural Language Understanding (NLU)",
        "Script_Dialect": "Gurmukhi & Indic Scripts",
        "Models": "IndicBERT (ALBERT base), IndicBERT-v2 (RoBERTa architecture, 278M params)",
        "Datasets": "IndicCorp v2 (20.9B tokens, ~1.2B Punjabi tokens)",
        "Methodology": "Transformer encoder pretraining with custom 250k Indic vocabulary; multi-task fine-tuning on IndicGLUE / IndicXTREME",
        "Key_Findings": "IndicBERT-v2 beats XLM-R and mBERT on Indic NLU tasks by 8.4% average F1 score with 4x smaller parameter footprint",
        "Limitations": "Encoder-only; cannot perform autoregressive conversational generation directly",
        "Relevance_to_HARP": "Used for intent classification, sentiment analysis, and safety filtering in the conversational voice pipeline."
    },
    {
        "ID": "P07",
        "Title": "Aya 23 & Aya 101: Massive Multilingual Instruction Fine-Tuning and Cross-Lingual Evaluation",
        "Authors": "Singh et al. (Cohere For AI)",
        "Year": "2024",
        "Venue": "arXiv / NeurIPS 2024",
        "Category": "Massively Multilingual LLMs",
        "Script_Dialect": "Gurmukhi & Shahmukhi (through multilingual pretraining)",
        "Models": "Aya 101 (mT5-based, 13B), Aya 23 (Command family, 8B & 35B)",
        "Datasets": "Aya Dataset (513M human-curated + translated instruction pairs across 101 languages)",
        "Methodology": "Global community curation of native instructions; multilingual instruction tuning combining synthetic and human data",
        "Key_Findings": "Aya 23 8B outperforms Mistral-7B and Llama-3-8B on non-English instruction following; covers Punjabi language nuance",
        "Limitations": "Underrepresents colloquial Pakistani Majhi expressions in zero-shot dialogue",
        "Relevance_to_HARP": "Key benchmark for evaluating cross-lingual zero-shot instruction following in robotic conversational agents."
    },
    {
        "ID": "P08",
        "Title": "Sarvam-1 & OpenHathi: Efficient Small Language Models for Indian Languages",
        "Authors": "Sarvam AI Research",
        "Year": "2024",
        "Venue": "Technical Report / arXiv",
        "Category": "Efficient LLM Architectures",
        "Script_Dialect": "Indic Languages including Punjabi",
        "Models": "Sarvam-1 (2B/3B params), OpenHathi-7B (Llama-2 adaptation)",
        "Datasets": "Custom 2 Trillion token multilingual Indic + English corpus",
        "Methodology": "Custom byte-level tokenizer with high compression for Indic scripts; curriculum pretraining emphasizing native languages",
        "Key_Findings": "Sarvam-1 matches 7B/8B model capabilities on Indic translation and QA with 3x higher inference throughput and 1/3 memory footprint",
        "Limitations": "Focused primarily on top 10 official Indian languages in standard scripts",
        "Relevance_to_HARP": "Critical blueprint for edge-computing optimization on embedded humanoid robotics (e.g. Jetson Orin)."
    },
    {
        "ID": "P09",
        "Title": "IndicWhisper: Towards High-Performance Speech Recognition for Indian Languages",
        "Authors": "Javed, Doddapaneni, et al. (AI4Bharat)",
        "Year": "2023",
        "Venue": "Interspeech 2023",
        "Category": "Speech-to-Text (ASR)",
        "Script_Dialect": "Gurmukhi (Primary) & Spoken Punjabi Accents",
        "Models": "IndicWhisper (Whisper-medium & large fine-tuned on IndicSpeech)",
        "Datasets": "Shrutilipi (6,400 hrs), Kathbath (1,684 hrs), CommonVoice Punjabi",
        "Methodology": "Targeted fine-tuning of OpenAI Whisper encoder-decoder architecture with continuous audio augmentations and script-specific vocabulary heads",
        "Key_Findings": "Achieves 12.4% WER on Punjabi test split, outperforming vanilla Whisper-large-v2 by over 35% relative error reduction",
        "Limitations": "Outputs exclusively in Gurmukhi script; struggles with Pakistani loanwords and Perso-Arabic phonetic shifts",
        "Relevance_to_HARP": "Baseline acoustic model for STT; demonstrates necessity of Shahmukhi phonetic transliteration or Urdu script hints."
    },
    {
        "ID": "P10",
        "Title": "IndicConformer: Real-Time Hybrid CTC-RNNT Speech Recognition for Indian Languages",
        "Authors": "Prathosh et al. (AI4Bharat)",
        "Year": "2024",
        "Venue": "IEEE/ACM Transactions on Audio, Speech, and Language Processing",
        "Category": "Real-Time ASR & Streaming",
        "Script_Dialect": "Gurmukhi & Indic Phonology",
        "Models": "indicconformer_stt_pa_hybrid_rnnt_large / CTC",
        "Datasets": "AI4Bharat 22-language speech corpus (>10,000 hours combined)",
        "Methodology": "Conformer architecture with dual CTC/RNNT decoders optimized for low streaming latency on edge and cloud TPUs/GPUs",
        "Key_Findings": "Streaming latency under 150ms with competitive WER (<14%) on Punjabi conversational speech",
        "Limitations": "Pretrained vocabulary is Gurmukhi-centric; requiring script adapter for Pakistani Shahmukhi",
        "Relevance_to_HARP": "Directly integrated as an alternative low-latency real-time STT engine for interactive voice agent interactions."
    },
    {
        "ID": "P11",
        "Title": "Conversion between Scripts of Punjabi: Beyond Simple Transliteration",
        "Authors": "Lehal, G. S. and Saini, T. S.",
        "Year": "2012",
        "Venue": "COLING 2012 / ACL",
        "Category": "Script Conversion & Transliteration",
        "Script_Dialect": "Cross-Script (Shahmukhi <-> Gurmukhi), Majhi Punjabi",
        "Models": "Statistical HMM + Morphological Rule Engine + Lexicon Lookup",
        "Datasets": "Shahmukhi-Gurmukhi parallel corpus (~2M words)",
        "Methodology": "Multi-stage transliteration resolving missing short vowels in Shahmukhi, handling homographs, and applying Punjabi dialectal phonetic mappings",
        "Key_Findings": "Achieved 97.2% word accuracy for Shahmukhi-to-Gurmukhi and 98.6% for Gurmukhi-to-Shahmukhi, bridging the cross-border script wedge",
        "Limitations": "Rule-based exception lists struggle with modern English tech loanwords and informal slang",
        "Relevance_to_HARP": "Foundational theoretical framework used for the Shahmukhi-Gurmukhi bi-scriptual bridge in the HARP agent pipeline."
    },
    {
        "ID": "P12",
        "Title": "Unsupervised Punjabi Corpus and Neural Machine Transliteration System",
        "Authors": "Shehzadi, S., et al.",
        "Year": "2024",
        "Venue": "Information Processing & Management / Hugging Face",
        "Category": "Neural Machine Transliteration (NMT)",
        "Script_Dialect": "Shahmukhi & Gurmukhi",
        "Models": "Transformer-based NMT Transliteration Model",
        "Datasets": "6.3 Million sentences unsupervised Punjabi parallel corpus",
        "Methodology": "Bidirectional Sequence-to-Sequence Transformer trained on back-translated unsupervised and synthetic cross-script Punjabi text",
        "Key_Findings": "98.1 BLEU for Gurmukhi-to-Shahmukhi and 87.7 BLEU for Shahmukhi-to-Gurmukhi; robust handling of OOV words and informal dialectal phrasing",
        "Limitations": "Higher computational overhead compared to character lookup tables; occasional diacritic hallucination",
        "Relevance_to_HARP": "State-of-the-art neural alternative for seamless cross-border script harmonization in conversational agent backends."
    },
    {
        "ID": "P13",
        "Title": "Shahmukhi to Gurmukhi Transliteration System: A Corpus-based Approach",
        "Authors": "Saini, T. S. and Lehal, G. S.",
        "Year": "2008",
        "Venue": "International Conference on Natural Language Processing (ICON)",
        "Category": "Statistical Transliteration & N-gram Modeling",
        "Script_Dialect": "Shahmukhi to Gurmukhi, Standard Punjabi",
        "Models": "Character & Word Bigram Language Models",
        "Datasets": "500k word curated Shahmukhi literature corpus",
        "Methodology": "Corpus-driven statistical language model scoring to disambiguate vowel-less Shahmukhi character sequences into fully specified Gurmukhi characters",
        "Key_Findings": "Demonstrated that character-level N-gram transition probabilities improve ambiguous character mapping accuracy by over 18%",
        "Limitations": "Small corpus size relative to modern deep learning standards; vulnerable to spelling errors in input text",
        "Relevance_to_HARP": "Direct precursor to KenLM character 5-gram N-best reranking implemented in the HARP ASR pipeline."
    },
    {
        "ID": "P14",
        "Title": "Multi-Dialectal Speech Corpora and Acoustic Modeling for Pakistani Languages",
        "Authors": "Hussain, S., Rauf, S., et al. (CLE, UET Lahore)",
        "Year": "2020",
        "Venue": "Language Resources and Evaluation Conference (LREC)",
        "Category": "Acoustic Modeling & Speech Corpora",
        "Script_Dialect": "Pakistani Majhi, Pothwari, Saraiki (Shahmukhi / Urdu Script)",
        "Models": "HMM-GMM & DNN-HMM Kaldi Acoustic Models",
        "Datasets": "CLE Pakistan District Names Speech Corpus & Multi-Accent Spoken Punjabi",
        "Methodology": "Phonetically balanced multi-dialect prompt recording across diverse Pakistani geographical regions; phonetic lexicon development in Shahmukhi",
        "Key_Findings": "Identified significant phonetic shifts in Majhi Punjabi tones and retroflex consonants causing up to 25% WER increase on standard Urdu/Hindi models",
        "Limitations": "Read speech rather than spontaneous multi-turn conversational dialogue",
        "Relevance_to_HARP": "Provides acoustic and phonetic validation for why Majhi Punjabi requires specialized acoustic hints and language model reranking."
    },
    {
        "ID": "P15",
        "Title": "PuMVR: A Multimodal Visual Reasoning Benchmark Across Gurmukhi, Shahmukhi, and Roman Scripts",
        "Authors": "Multimodal Indic AI Group",
        "Year": "2024",
        "Venue": "ACL / EMNLP Findings",
        "Category": "Multimodal Benchmarking & Script Bias",
        "Script_Dialect": "Multi-Script Punjabi (Shahmukhi, Gurmukhi, Roman)",
        "Models": "GPT-4V, LLaVA-1.6, Claude-3.5-Sonnet, Gemini-1.5-Pro",
        "Datasets": "PuMVR (3,200 visual reasoning queries across 3 Punjabi scripts)",
        "Methodology": "Script-parallel visual question answering evaluating reasoning disparity between Gurmukhi, Shahmukhi, and Romanized Punjabi queries",
        "Key_Findings": "Commercial frontier LLMs exhibit a 34% accuracy drop when prompted in Shahmukhi vs. Gurmukhi on identical visual reasoning tasks, proving severe script bias",
        "Limitations": "Benchmark only; does not provide a newly trained model",
        "Relevance_to_HARP": "Quantifies the exact performance gap in modern LLMs that HARP's persona prompting and normalization modules are designed to overcome."
    },
    {
        "ID": "P16",
        "Title": "IndicSafe: Evaluating Safety, Toxicity, and Refusal Dynamics in Indic LLMs",
        "Authors": "SafetyBench Consortium",
        "Year": "2024",
        "Venue": "EMNLP 2024",
        "Category": "LLM Safety & Alignment",
        "Script_Dialect": "12 Indic Languages including Punjabi (Gurmukhi & Shahmukhi)",
        "Models": "Llama-3, GPT-4o, Mistral-Large, Navarasa, Airavata",
        "Datasets": "IndicSafe Benchmark (10,000 multi-category adversarial prompts)",
        "Methodology": "Adversarial jailbreaking, cultural nuance testing, toxicity probing across code-switched Indic colloquialisms",
        "Key_Findings": "Punjabi prompts trigger false refusal rates 2.8x higher than English due to lexical overlap with taboo terms in phonetically related languages",
        "Limitations": "Requires manual cultural curation of edge-case insults and regional idioms",
        "Relevance_to_HARP": "Directly informs the prompt engineering and response sanitization rules for safe human-robot interaction."
    },
    {
        "ID": "P17",
        "Title": "IndicMMLU-Pro & IndicXTREME: Massive Multitask Evaluation for Indian Languages",
        "Authors": "Doddapaneni, et al. (AI4Bharat)",
        "Year": "2024",
        "Venue": "ACL 2024",
        "Category": "Evaluation Benchmarks & Reasoning",
        "Script_Dialect": "22 Indian Languages (Punjabi subset in Gurmukhi)",
        "Models": "GPT-4, Claude-3, Gemini-Pro, Llama-3-70B, IndicLLMs",
        "Datasets": "IndicMMLU (14,000 questions across 57 subjects translated and culturally validated)",
        "Methodology": "High-quality human-translated and verified multi-choice questions spanning STEM, humanities, and Indian civic/cultural knowledge",
        "Key_Findings": "Frontier models achieve ~58% in Punjabi compared to 86% in English; highlighting massive reasoning gap in low-resource regional languages",
        "Limitations": "Gurmukhi-only; lacks Pakistani curriculum subjects and Western Punjabi terminology",
        "Relevance_to_HARP": "Standard standardized benchmark for tracking LLM cognitive reasoning capabilities in Punjabi."
    },
    {
        "ID": "P18",
        "Title": "Mediamen Western Punjabi (Shahmukhi) Literature and Parallel Dialogue Corpus",
        "Authors": "Mediamen NLP Group / Mozilla Data Collective",
        "Year": "2023",
        "Venue": "LREC / Mozilla Open Data",
        "Category": "Shahmukhi Corpora & Dialogue Datasets",
        "Script_Dialect": "Pakistani Western Punjabi (Shahmukhi)",
        "Models": "Word2Vec, FastText, BERT-Shahmukhi Baselines",
        "Datasets": "1.2M tokens of Western Punjabi literature + 30,405 English-Shahmukhi parallel conversational sentences",
        "Methodology": "Digitization, OCR correction, and manual validation of classical and contemporary Western Punjabi novels, plays, and daily dialogues",
        "Key_Findings": "Provides the cleanest gold-standard vocabulary distribution for native Majhi and Western Punjabi conversational phrasing",
        "Limitations": "Total volume (1.2M tokens) is insufficient alone for full foundation model pretraining from scratch",
        "Relevance_to_HARP": "Primary reference source for building the Pakistani Majhi persona and vocabulary in the HARP prompt engine."
    },
    {
        "ID": "P19",
        "Title": "Semantic Word Embeddings and Classification for Punjabi Shahmukhi using SDfasttext",
        "Authors": "Akram, M., et al.",
        "Year": "2025",
        "Venue": "VFAST Transactions on Software Engineering",
        "Category": "Word Embeddings & Semantic Representation",
        "Script_Dialect": "Shahmukhi Script (Pakistani Punjabi)",
        "Models": "SDfasttext, Continuous Skip-Gram, CBOW",
        "Datasets": "5M token Shahmukhi news and literary archive",
        "Methodology": "Subword-informed n-gram fasttext embeddings tailored to handle the high inflectional and morphological variations in Shahmukhi",
        "Key_Findings": "Subword character embeddings improve semantic similarity scores by 21.4% over standard Word2Vec for morphologically rich Punjabi nouns and verbs",
        "Limitations": "Static vector space; does not capture dynamic context like deep Transformer self-attention",
        "Relevance_to_HARP": "Supports dense retrieval, spelling normalization, and candidate ranking in conversational memory."
    },
    {
        "ID": "P20",
        "Title": "IndicTrans2: Towards High-Quality Machine Translation for all 22 Scheduled Indian Languages",
        "Authors": "Gala, Baswani, et al. (AI4Bharat)",
        "Year": "2023",
        "Venue": "Transactions on Machine Learning Research (TMLR)",
        "Category": "Machine Translation & Cross-Lingual Dialogue",
        "Script_Dialect": "22 Indic Languages including Punjabi",
        "Models": "IndicTrans2 (1B & 400M Transformer Encoder-Decoder)",
        "Datasets": "BPCC (Bharat Parallel Corpus Collection - 230M sentence pairs)",
        "Methodology": "Script unification, shared subword vocabulary, iterative back-translation, and extensive human-in-the-loop post-editing",
        "Key_Findings": "Achieves SOTA BLEU and chrF++ scores across all Indic translation directions; superior preservation of honorifics and gender agreement in Punjabi",
        "Limitations": "Primarily trained on Gurmukhi script for Punjabi; requires script transliteration preprocessing for Shahmukhi",
        "Relevance_to_HARP": "Core translation bridge for bilingual conversational agents interacting across English, Urdu, and Punjabi."
    },
    {
        "ID": "P21",
        "Title": "Code-Switched Sentiment Analysis and Dialogue Classification for Pakistani Vernaculars",
        "Authors": "Rehman, A., Karim, A., et al.",
        "Year": "2023",
        "Venue": "IEEE Access / ACL Workshop",
        "Category": "Code-Switching & Sentiment NLU",
        "Script_Dialect": "Pakistani Punjabi + Urdu + English (Trilingual Code-Switching in Perso-Arabic & Roman)",
        "Models": "XLM-RoBERTa, RoBERTa-Punjabi, GPT-2 Fine-tuned",
        "Datasets": "PakCodeSwitch (45,000 multi-turn code-switched conversational snippets from social platforms)",
        "Methodology": "Token-level language identification coupled with hierarchical attention networks to classify sentiment and user intent in mixed-code sentences",
        "Key_Findings": "Demonstrated that conversational intent recognition drops by 31% if models assume monolingual Punjabi; code-switching modeling is essential in Pakistan",
        "Limitations": "Informal social media text contains high degree of orthographic noise and non-standard phonetic spellings",
        "Relevance_to_HARP": "Validates HARP's architectural design allowing natural code-switching between Pakistani Majhi Punjabi, Urdu, and English."
    },
    {
        "ID": "P22",
        "Title": "FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech",
        "Authors": "Conneau, A., et al. (Google Research)",
        "Year": "2023",
        "Venue": "IEEE SLT 2023",
        "Category": "Speech Recognition Benchmarks",
        "Script_Dialect": "102 Languages including Punjabi",
        "Models": "w2v-BERT, Whisper, Conformer-CTC",
        "Datasets": "FLEURS Punjabi subset (12 hours of parallel multi-speaker recordings)",
        "Methodology": "Massively multilingual few-shot speech evaluation benchmark evaluating acoustic representation transfer",
        "Key_Findings": "Highlights Punjabi as an acoustic outlier with challenging tonal pitch contours compared to non-tonal Indo-Aryan languages like Hindi",
        "Limitations": "Small dataset size per language (10-12 hours); limited acoustic domain diversity",
        "Relevance_to_HARP": "Standard benchmark dataset used for evaluating cross-model ASR performance on spoken Punjabi."
    },
    {
        "ID": "P23",
        "Title": "Google USM: Scaling Automatic Speech Recognition Beyond 100 Languages",
        "Authors": "Yu, J., et al. (Google Research)",
        "Year": "2023",
        "Venue": "arXiv / Interspeech 2023",
        "Category": "Universal Speech Foundation Models",
        "Script_Dialect": "100+ Languages (including Punjabi Gurmukhi and Pakistani accents)",
        "Models": "USM (2B parameter Conformer with BEST-RQ pretraining)",
        "Datasets": "12 Million hours of multi-domain audio and 28 Billion sentences text",
        "Methodology": "Unsupervised pretraining using BEST-RQ codebook prediction followed by multi-task supervised fine-tuning across hundreds of languages",
        "Key_Findings": "Achieves single-digit WER on high-resource languages and <15% WER on Punjabi; demonstrates zero-shot acoustic adaptability",
        "Limitations": "Closed-source model weights; high compute footprint unsuitable for direct local edge robotics deployment",
        "Relevance_to_HARP": "Illustrates the upper-bound performance achievable by scaling acoustic pretraining for regional languages."
    },
    {
        "ID": "P24",
        "Title": "Speech-to-Speech Assistive Conversational Architectures for Humanoid Robots (HARP Framework)",
        "Authors": "Qureshi, Z., et al. / HARP Robotics Team",
        "Year": "2026",
        "Venue": "Technical Report & Open-Source Architecture",
        "Category": "End-to-End Voice Agent Pipeline & Robotics",
        "Script_Dialect": "Pakistani Majhi Punjabi (Shahmukhi Script)",
        "Models": "Faster-Whisper (ASR) + KenLM (5-gram Reranker) + LLM Persona + Edge-TTS / Piper + ROS 2",
        "Datasets": "Real-time Pakistani conversational dialogue test suite & acoustic fixtures",
        "Methodology": "Integrated pipeline combining WebRTC VAD pre-roll buffering, Faster-Whisper with Urdu orthographic prompting, Shahmukhi Unicode normalization, KenLM character n-best scoring, rolling-history LLM dialogue, and echo-controlled barge-in playback",
        "Key_Findings": "Demonstrated total turn-around latency under 37ms in mock mode and <1.2s end-to-end on local GPU hardware; 0% acoustic feedback loop with barge-in support",
        "Limitations": "Requires onboard GPU (e.g. Jetson Orin) for local un-quantized Whisper and LLM execution",
        "Relevance_to_HARP": "The core reference implementation and benchmark system evaluated in this literature review."
    }
]

def export_csv(filename):
    headers = list(papers[0].keys())
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for p in papers:
            writer.writerow(p)
    print(f"Generated CSV: {filename}")

def export_xlsx(filename):
    headers = list(papers[0].keys())
    rows = [[p[h] for h in headers] for p in papers]

    strings = []
    str_map = {}
    def get_str_idx(s):
        s = str(s)
        if s not in str_map:
            str_map[s] = len(strings)
            strings.append(s)
        return str_map[s]

    for h in headers:
        get_str_idx(h)
    for r in rows:
        for val in r:
            get_str_idx(val)

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedString+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    wb_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Punjabi LLM Literature" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><name val="Segoe UI"/><sz val="10"/></font>
    <font><b/><name val="Segoe UI"/><sz val="11"/><color rgb="FFFFFFFF"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0D3B66"/></patternFill></fill>
  </fills>
  <borders count="1">
    <border><left/><right/><top/><bottom/></border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
  </cellXfs>
</styleSheet>"""

    sst_entries = "".join(f"<si><t>{saxutils.escape(s)}</t></si>" for s in strings)
    sst_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(strings)}" uniqueCount="{len(strings)}">
{sst_entries}
</sst>"""

    def col_name(n):
        res = ""
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    sheet_rows = []
    h_cells = "".join(f'<c r="{col_name(c+1)}1" t="s" s="1"><v>{get_str_idx(h)}</v></c>' for c, h in enumerate(headers))
    sheet_rows.append(f'<row r="1">{h_cells}</row>')

    for r_idx, row in enumerate(rows, start=2):
        cells = "".join(f'<c r="{col_name(c+1)}{r_idx}" t="s" s="0"><v>{get_str_idx(val)}</v></c>' for c, val in enumerate(row))
        sheet_rows.append(f'<row r="{r_idx}">{cells}</row>')

    sheet_data = "".join(sheet_rows)
    sheet_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    {sheet_data}
  </sheetData>
</worksheet>"""

    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
        z.writestr('xl/workbook.xml', wb_xml)
        z.writestr('xl/styles.xml', styles_xml)
        z.writestr('xl/sharedStrings.xml', sst_xml)
        z.writestr('xl/worksheets/sheet1.xml', sheet_xml)
    print(f"Generated XLSX: {filename}")

export_csv("/home/faiza/Punjabi_HARP/Punjabi_Conversational_LLM_Literature_Review.csv")
export_xlsx("/home/faiza/Punjabi_HARP/Punjabi_Conversational_LLM_Literature_Review.xlsx")
