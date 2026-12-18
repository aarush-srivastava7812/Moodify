"""Candidate-only ranking over independent, pre-annotated recordings."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Tag = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=60)]
Score = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Dimension = Literal["genre", "language", "instrument", "vocals", "lyrics", "style",
                    "mood", "tempo", "loudness", "energy", "bass", "context", "artist", "year"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Song(Record):
    id: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=200)
    features: dict[Dimension, dict[Tag, Score]] = Field(default_factory=dict)


class Clause(Record):
    field: Dimension
    tag: Tag
    alternatives: list[Tag] = Field(default_factory=list, max_length=10)
    mode: Literal["require", "exclude", "prefer", "avoid"]
    weight: float = Field(default=1, ge=0.1, le=3)
    source: str = Field(min_length=1, max_length=500)


class Intent(Record):
    clauses: list[Clause] = Field(max_length=32)
    unresolved: list[str] = Field(default_factory=list, max_length=32)

    @model_validator(mode="after")
    def check_conflicts(self):
        required = {(c.field, c.tag) for c in self.clauses if c.mode == "require"}
        banned = {(c.field, t) for c in self.clauses if c.mode == "exclude"
                  for t in [c.tag, *c.alternatives]}
        if any(c.alternatives and c.mode == "require" for c in self.clauses):
            raise ValueError("Clarify required alternatives")
        if required & banned or {("vocals", "instrumental"), ("vocals", "sung")} <= required:
            raise ValueError("Conflicting requirements. Clarify which one to keep.")
        return self


def prepare(songs: list[Song]) -> dict[str, Song]:
    result = {}
    for song in songs:
        if result.setdefault(song.id, song) != song:
            raise ValueError(f"Conflicting annotations for recording {song.id}")
    return result


def rank(collection: dict[str, Song], intent: Intent, limit: int = 20):
    if not 1 <= limit <= 500:
        raise ValueError("Limit must be between 1 and 500")
    if intent.unresolved or not intent.clauses:
        return {"status": "clarify", "results": [], "unresolved": intent.unresolved}
    rows = []
    counts = {"unknown": 0, "excluded": 0, "weak": 0}
    for song in collection.values():
        total = points = 0
        reasons, missing = [], []
        rejected = None
        for c in intent.clauses:
            features = song.features.get(c.field, {})
            values = [features.get(t) for t in [c.tag, *c.alternatives]]
            value = max((v for v in values if v is not None), default=None)
            if c.mode in ("exclude", "avoid") and None in values and (value or 0) < .5:
                value = None
            strict = c.mode in ("require", "exclude")
            if not strict:
                total += c.weight
            if value is None:
                missing.append(c.source)
                if strict:
                    rejected = "unknown"
                    break
                continue
            if strict and ((value >= .5) != (c.mode == "require")):
                rejected = "excluded"
                break
            match = 1 - value if c.mode in ("exclude", "avoid") else value
            if not strict:
                points += c.weight * match
            reasons.append({"phrase": c.source, "fit": round(match, 3)})
        if rejected:
            counts[rejected] += 1
            continue
        fit = points / total if total else 1
        if fit < .5:
            counts["weak"] += 1
            continue
        rows.append({"id": song.id, "title": song.title, "fit": round(fit, 4),
                     "evidence": reasons, "unknown": missing})
    rows.sort(key=lambda row: (-row["fit"], row["id"]))
    return {"status": "ok", "version": "weighted-v1", "results": rows[:limit],
            "eligible": len(rows), "skipped": counts}
