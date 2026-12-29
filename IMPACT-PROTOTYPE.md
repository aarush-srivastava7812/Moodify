# Moodify impact prototype

This local command-line prototype asks what changed around an arrival. It compares equal windows before and after a timestamp. It can also scan a recording and suggest places worth hearing in context.

## Development observations

| Reference | Listener’s account | What to check |
| --- | --- | --- |
| *Kaen*, linked recording | Buildup at 0:54–0:56 recalls the anime’s dread. The shift near 0:57 feels like the main character is about to get up and fight. It used to bring goosebumps. The listener still remembers it and likes the song. | Inspect 0:57 with three seconds on each side. On the same recording, see where an unprompted scan ranks the shift and what ranks above it. |
| *Haruka Mirai* | The listener associated the opening with Asta getting up to fight and recalled a similar energy at the *Kaen* arrival. | Keep the shared feeling as a listener observation. A specific comparison in the recording awaits a timestamp. |
| *Memories* | The track still feels heavy and calls up dark scenes from *4 Cut Hero*. The listener is unsure how that association formed. | Keep this as an example of personal context. There is no marked transition to score. |

[Listening reference for *Kaen*](https://youtu.be/FgQR2O8PGf4?t=54)

## Run locally

Use Python with NumPy. The tool was verified with Python 3.13 and NumPy 2.4.6. Supply a local, permission-cleared 16-bit mono or stereo PCM WAV.

```powershell
python .\impact_probe.py .\local-recording.wav --at 57 --window 3
python .\impact_probe.py .\local-recording.wav --limit 5
```

The JSON includes the two listening spans, signed RMS level change in dB, changes in broad frequency balance and changes in a rough pitch-class distribution. The last two are distances from 0 to 1, with higher values indicating a larger difference. A null means the comparison had inadequate signal for that measure. Windows use complete frames of roughly 0.2 seconds. Spectrum power combines channels without summing their waveforms.

The ranking adds the magnitude of the RMS change divided by 12 dB (capped at 1) and the two distribution distances. The fixed scan settings skip scores below 0.05 and keep candidates at least three seconds apart. These are starting settings for a contrast baseline. Pitch-class changes can come from harmony, instrumentation or noisy energy. The score measures signal changes, and a listener judges their impact and meaning.

## First comparison

Keep the owner’s three English tracks reserved. Before learning the answers, save each full-song scan using an exact permitted recording version and the same settings. Capture the listener’s preferred moment independently. Compare its timestamp with the frozen scan, include misses and sample some high-scoring moments the listener did not pick. Report each case with its version and the time gap. The three tracks are a personal check, and broader usefulness remains an open question. The prototype has been checked using test signals. Song-level results are pending local recordings.

## Freeze and review a blind batch

The batch runner uses the same scan settings for each local recording. Give it 16-bit PCM WAV files or use FFmpeg for MP3, FLAC, M4A, Ogg and Opus. The report records the exact source file fingerprint, scanner revision, transition rankings and any unavailable cases. Use a fresh output filename for each batch.

```powershell
python .\impact_trial.py freeze --out .\blind-report.json .\first.mp3 .\second.flac .\third.m4a
```

For an independent check, keep the report unopened until you have marked the songs. The terminal lists the case IDs in input order. In a separate JSON file, enter the time in seconds for each marked case. Use `null` for a reviewed track with no single favorite moment, and omit cases you have yet to review.

```json
{
  "case-01": 87.5,
  "case-02": null
}
```

```powershell
python .\impact_trial.py review .\blind-report.json .\my-marks.json
```

The review reports the nearest time gap and the rank of the first candidate within the selected tolerance. The default is three seconds. Keep the raw counts for hits, misses, unreviewed and unavailable cases and tracks with no distinct moment. Review reads the saved predictions and marks locally.
