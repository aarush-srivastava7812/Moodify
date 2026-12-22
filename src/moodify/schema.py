"""Versioned public data contract for the B1 recording explorer."""
from pydantic import BaseModel, Field, ConfigDict

class Contract(BaseModel):
    model_config = ConfigDict(extra="allow", allow_inf_nan=False)

class Estimate(Contract):
    label: str
    margin: float

class Segment(Contract):
    start_s: float
    end_s: float
    dominant_pitch_hz: int | None
    dominant_midi: int | None
    chord: Estimate | None

class Rhythm(Contract):
    bpm: float | None
    beats_s: list[float]
    downbeats_s: list[float]
    periodicity: float | None

class Analysis(Contract):
    segments: list[Segment]
    rhythm: Rhythm
    key: Estimate | None
    centroid_hz: float | None
    balance: tuple[float,float,float] | None
    spectrum_db: list[list[int]]
    band_centers_hz: list[float]

class Part(Contract):
    peaks: list[float]
    rms_dbfs: list[float]

class Moment(Contract):
    start_s: float
    end_s: float
    peak_s: int
    stem: str
    peak_dbfs: float

class Measurements(Contract):
    waveform: list[tuple[float,float]]
    waveform_step_s: float
    integrated_lufs: float | None
    peak_amplitude: float
    rms_dbfs_p95_minus_p05: float

class Report(Contract):
    id: str = Field(pattern="^[a-f0-9]{64}$")
    schema_version: int
    engine_version: str
    sha256: str
    sample_rate_hz: int
    duration_s: float
    channels: int
    format: str
    analysis: Analysis
    measurements: Measurements
    parts: dict[str,Part]
    moments: list[Moment]
    stems: list[str]
    spectral_embedding: list[float] = Field(min_length=128,max_length=128)
    evidence: dict[str,str]
