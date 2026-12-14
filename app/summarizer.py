
import re
from collections import Counter

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

TRANSLATION_MODEL = "facebook/nllb-200-distilled-600M"
SUMMARY_MODEL = "sshleifer/distilbart-cnn-12-6"

LANGUAGE_MAP = {
    "en": "eng_Latn",
    "te": "tel_Telu",
    "kn": "kan_Knda",
    "hi": "hin_Deva"
}

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# --------------------------------------------------
# MODEL VARIABLES
# --------------------------------------------------

translation_tokenizer = None
translation_model = None

summary_tokenizer = None
summary_model = None


# --------------------------------------------------
# LOAD MODELS
# --------------------------------------------------

def load_models():
    """Load translation and summarization models once."""

    global translation_tokenizer, translation_model
    global summary_tokenizer, summary_model

    if translation_model is None:
        print("Loading translation model...")

        translation_tokenizer = AutoTokenizer.from_pretrained(
            TRANSLATION_MODEL
        )

        translation_model = AutoModelForSeq2SeqLM.from_pretrained(
            TRANSLATION_MODEL
        )

        translation_model.to(DEVICE)
        translation_model.eval()

        print("Translation model loaded!")

    if summary_model is None:
        print("Loading summarization model...")

        summary_tokenizer = AutoTokenizer.from_pretrained(
            SUMMARY_MODEL
        )

        summary_model = AutoModelForSeq2SeqLM.from_pretrained(
            SUMMARY_MODEL
        )

        summary_model.to(DEVICE)
        summary_model.eval()

        print("Summarization model loaded!")

    print(f"Models are ready on {DEVICE}.")


# --------------------------------------------------
# TEXT CLEANING
# --------------------------------------------------

def clean_text(text):
    """Remove unnecessary spaces and formatting."""

    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)

    return text.strip()


# --------------------------------------------------
# TOKEN-BASED TEXT CHUNKING
# --------------------------------------------------

def split_into_chunks(text, tokenizer, chunk_size=400):
    """Split long text into manageable token chunks."""

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    chunks = []

    for start in range(0, len(token_ids), chunk_size):
        chunk_ids = token_ids[start:start + chunk_size]

        chunk_text = tokenizer.decode(
            chunk_ids,
            skip_special_tokens=True
        )

        chunk_text = clean_text(chunk_text)

        if chunk_text:
            chunks.append(chunk_text)

    return chunks


# --------------------------------------------------
# TRANSLATE TO ENGLISH
# --------------------------------------------------

def translate_to_english(text, source_language):
    """Translate Telugu, Hindi and Kannada into English."""

    if source_language == "en":
        return clean_text(text)

    source_code = LANGUAGE_MAP.get(source_language)

    if not source_code:
        raise ValueError(
            f"Unsupported language: {source_language}"
        )

    translation_tokenizer.src_lang = source_code

    target_token_id = (
        translation_tokenizer.convert_tokens_to_ids(
            "eng_Latn"
        )
    )

    chunks = split_into_chunks(
        text,
        translation_tokenizer,
        chunk_size=400
    )

    translated_chunks = []

    for index, chunk in enumerate(chunks, start=1):

        print(
            f"Translating section {index}/{len(chunks)}"
        )

        inputs = translation_tokenizer(
            chunk,
            return_tensors="pt",
            truncation=True,
            max_length=448
        )

        inputs = {
            key: value.to(DEVICE)
            for key, value in inputs.items()
        }

        with torch.no_grad():
            output = translation_model.generate(
                **inputs,
                forced_bos_token_id=target_token_id,
                max_new_tokens=450,
                num_beams=4
            )

        translated = translation_tokenizer.decode(
            output[0],
            skip_special_tokens=True
        )

        translated_chunks.append(
            clean_text(translated)
        )

    result = clean_text(" ".join(translated_chunks))

    if not result:
        raise RuntimeError(
            "Translation did not produce any English text."
        )

    return result


# --------------------------------------------------
# SUMMARIZE ONE TEXT SECTION
# --------------------------------------------------

def summarize_single_text(
    text,
    max_new_tokens=150,
    min_new_tokens=25
):
    """Generate a summary using DistilBART."""

    text = clean_text(text)

    if not text:
        return ""

    inputs = summary_tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.no_grad():
        output = summary_model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            min_new_tokens=min_new_tokens,
            num_beams=4,
            length_penalty=2.0,
            no_repeat_ngram_size=3,
            early_stopping=True
        )

    result = summary_tokenizer.decode(
        output[0],
        skip_special_tokens=True
    )

    return clean_text(result)


# --------------------------------------------------
# EXTRACT IMPORTANT KEY POINTS
# --------------------------------------------------

def extract_key_points(text, maximum=5):
    """
    Rank transcript sentences using meaningful word frequency.
    Return the most relevant sentences in their original order.
    """

    text = clean_text(text)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    stop_words = {
        "the", "is", "are", "was", "were", "a", "an",
        "and", "or", "but", "to", "of", "in", "on",
        "for", "with", "by", "at", "from", "as",
        "it", "this", "that", "these", "those",
        "you", "your", "we", "our", "they", "their",
        "he", "she", "his", "her", "i", "me", "my",
        "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "will", "would", "can",
        "could", "should", "if", "then", "so", "just",
        "also", "very", "there", "here", "about",
        "which", "who", "what", "when", "where",
        "how", "all", "some", "not", "only"
    }

    valid_sentences = []

    for index, sentence in enumerate(sentences):
        sentence = clean_text(sentence)

        words = re.findall(
            r"\b[a-zA-Z]{3,}\b",
            sentence.lower()
        )

        if len(words) < 7:
            continue

        meaningful_words = [
            word for word in words
            if word not in stop_words
        ]

        if len(meaningful_words) < 3:
            continue

        valid_sentences.append({
            "index": index,
            "text": sentence,
            "words": meaningful_words
        })

    if not valid_sentences:
        return []

    word_frequency = Counter()

    for sentence in valid_sentences:
        word_frequency.update(
            set(sentence["words"])
        )

    scored_sentences = []

    for sentence in valid_sentences:

        words = sentence["words"]

        score = sum(
            word_frequency[word]
            for word in set(words)
        )

        # Prefer informative sentences over very long sentences.
        score = score / (len(words) ** 0.5)

        scored_sentences.append({
            "index": sentence["index"],
            "text": sentence["text"],
            "score": score
        })

    # Select the highest scoring sentences.
    selected = sorted(
        scored_sentences,
        key=lambda item: item["score"],
        reverse=True
    )[:maximum]

    # Restore original transcript order.
    selected.sort(
        key=lambda item: item["index"]
    )

    return [
        item["text"]
        for item in selected
    ]


# --------------------------------------------------
# GENERATE SHORT AND DETAILED SUMMARIES
# --------------------------------------------------

def generate_english_summary(transcript):
    """Generate short summary, detailed summary and key points."""

    transcript = clean_text(transcript)

    if not transcript:
        raise ValueError(
            "No usable transcript text found."
        )

    chunks = split_into_chunks(
        transcript,
        summary_tokenizer,
        chunk_size=850
    )

    if not chunks:
        raise ValueError(
            "Unable to split transcript."
        )

    chunk_summaries = []

    # Generate detailed summaries for every section.
    for index, chunk in enumerate(chunks, start=1):

        print(
            f"Summarizing section {index}/{len(chunks)}"
        )

        if len(chunk.split()) < 35:
            chunk_summaries.append(chunk)
        else:
            summary = summarize_single_text(
                chunk,
                max_new_tokens=180,
                min_new_tokens=30
            )

            if summary:
                chunk_summaries.append(summary)

    detailed_summary = clean_text(
        " ".join(chunk_summaries)
    )

    if not detailed_summary:
        raise RuntimeError(
            "Detailed summary generation failed."
        )

    # Compress the detailed summary into a short summary.
    short_input = detailed_summary

    token_count = len(
        summary_tokenizer.encode(
            short_input,
            add_special_tokens=False
        )
    )

    if token_count > 900:

        reduced_chunks = split_into_chunks(
            short_input,
            summary_tokenizer,
            chunk_size=850
        )

        reduced_summaries = []

        for chunk in reduced_chunks:
            reduced = summarize_single_text(
                chunk,
                max_new_tokens=100,
                min_new_tokens=20
            )

            if reduced:
                reduced_summaries.append(reduced)

        short_input = clean_text(
            " ".join(reduced_summaries)
        )

    short_summary = summarize_single_text(
        short_input,
        max_new_tokens=65,
        min_new_tokens=15
    )

    if not short_summary:
        raise RuntimeError(
            "Short summary generation failed."
        )

    # Extract important points from the full transcript.
    key_points = extract_key_points(
        transcript,
        maximum=5
    )

    return {
        "short_summary": clean_text(short_summary),
        "detailed_summary": detailed_summary,
        "key_points": key_points
    }


# --------------------------------------------------
# MAIN SUMMARY FUNCTION
# --------------------------------------------------

def generate_summary(transcript, language_code="en"):
    """Translate transcript and generate English summaries."""

    if not transcript or not transcript.strip():
        raise ValueError(
            "Transcript cannot be empty."
        )

    if language_code not in LANGUAGE_MAP:
        raise ValueError(
            f"Unsupported transcript language: {language_code}"
        )

    load_models()

    print("Preparing English transcript...")

    english_transcript = translate_to_english(
        transcript,
        language_code
    )

    if not english_transcript:
        raise RuntimeError(
            "English translation is empty."
        )

    print("Generating English summaries...")

    result = generate_english_summary(
        english_transcript
    )

    print("Summarization completed successfully!")

    return result
