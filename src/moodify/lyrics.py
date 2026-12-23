"""Opt-in local transcription and conservative, time-aligned lyric cues."""

from functools import lru_cache
import re

LEXICON = {
    "en": {
        "affection": "love adore kiss heart",
        "loss": "alone goodbye lost tears cry pain",
        "hope": "dream hope joy smile",
    },
    "es": {
        "affection": "amor beso corazón",
        "loss": "adiós lágrimas dolor llorar",
        "hope": "sueño esperanza alegría",
    },
    "hi": {
        "affection": "प्यार दिल मोहब्बत",
        "loss": "दर्द आँसू अकेला",
        "hope": "खुशी आशा सपना",
    },
}


@lru_cache(maxsize=1)
def load(path):
    from faster_whisper import WhisperModel

    return WhisperModel(
        str(path),
        device="cpu",
        compute_type="int8",
        local_files_only=True,
        cpu_threads=3,
    )


def align(words, language, windows):
    themes = []
    for word in words:
        text = re.sub(r'[.,!?;:।"¿¡]', "", word["text"].casefold()).strip()
        for theme, tokens in LEXICON.get(language, {}).items():
            if text not in tokens.split():
                continue
            time = word["start_s"]
            window = next((w for w in windows if w["start_s"] <= time < w["end_s"]), {})
            v = window.get("emotion", {}).get("valence")
            contrast = (
                None
                if v is None
                else bool((theme == "loss" and v >= 6) or (theme != "loss" and v <= 4))
            )
            themes.append(
                dict(
                    theme=theme,
                    start_s=time,
                    word=text,
                    valence=v,
                    possible_contrast=contrast,
                )
            )
    return themes


def transcribe(x, path, windows):
    if not path or not (path / "model.bin").is_file():
        return dict(status="unavailable")
    try:
        segments, info = load(path).transcribe(
            x, word_timestamps=True, condition_on_previous_text=False, beam_size=2
        )
        lang = info.language if info.language_probability >= 0.5 else None
        words = []
        for s in segments:
            if (
                s.no_speech_prob > 0.6
                or s.avg_logprob < -1
                or s.compression_ratio > 2.4
            ):
                continue
            for w in s.words or []:
                start = max(0.0, float(w.start))
                end = min(len(x) / 16000, float(w.end))
                if w.probability >= 0.5 and start < end:
                    words.append(
                        dict(
                            text=w.word.strip(),
                            start_s=start,
                            end_s=end,
                            score=float(w.probability),
                        )
                    )
    except (ImportError, RuntimeError, ValueError, OSError):
        return dict(status="unavailable")
    if len(words) < 3:
        return dict(status="insufficient_speech")
    return dict(
        status="experimental",
        language=lang,
        language_score=float(info.language_probability),
        words=words,
        themes=align(words, lang, windows),
        theme_language_supported=lang in LEXICON,
        warning="Speech recognition can invent or omit sung words. Themes are keyword cues.",
    )


def local_transcript(x, folder, windows):
    if folder is not None:
        for name in ("whisper-small", "whisper-tiny"):
            path = folder / name
            if (path / "model.bin").is_file():
                result = transcribe(x, path, windows)
                if result["status"] != "unavailable":
                    return dict(result, model=name, requires_review=True)
    return {"status": "unavailable"}
