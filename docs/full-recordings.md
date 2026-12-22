# Full recording library

Run ./Start-Moodify.ps1 from this checkout. The development server listens on 127.0.0.1 port 8011. The library and analysis caches are under E:/Moodify-Data. The existing explorer still has its previous hardcoded sample caption. The backend serves the complete local recording.

## Listen and analyze

GET /v1/tracks?q=sitar searches the title, artist, mood words, instrument descriptions, publisher tempo, recording ID and publisher links. Use offline=true for local files. Limit is 1–100 and offset is zero based. GET /v1/tracks/{id} returns a playable audio URL, provenance, offline availability and any prepared report links. Remote playback goes to Incompetech. Audio is fetched to the laptop when requested for analysis. Local uploads stay on the laptop.

POST /v1/tracks/{id}/jobs?mode=quick performs a signal analysis. Studio adds part separation and optional inference. The binary upload endpoint /v1/jobs accepts the same modes and defaults to studio. Each mode can run one job at a time. HTTP 429 means that lane is occupied. Poll GET /v1/jobs/{job} for stage, fraction and final export. Quick reports contain no stems. Cached reports can be opened without another POST. Audio, analysis and generated parts persist until removed. A quick job can run during studio analysis.

~~~powershell
$base = "http://127.0.0.1:8011"
$track = (Invoke-RestMethod "$base/v1/tracks?q=Vadodora").items[0]
$task = Invoke-RestMethod -Method Post "$base$($track.analyze)?mode=studio"
do {
  Start-Sleep -Milliseconds 400
  $state = Invoke-RestMethod "$base/v1/jobs/$($task.job)"
} while ($state.status -in "running","queued")
$state
~~~

Studio metadata includes ready-to-play karaoke, vocals and rhythm links for Demucs outputs. GET /v1/mix/{recording}?bass=0.7&drums=1 streams a stereo or mono 16-bit WAV in bounded blocks. Adjust levels from 0 to 1.5. Peaks above full scale clip. The endpoint supports byte ranges for seeking. Keep harmonic and percussive mixes separate from the instrument group.

## Catalog maintenance

Run the following once on another machine with the backend installed to populate the local index. Restart the API after refreshing. The publisher can change the available list. Offline songs survive a restart as long as the catalog and source audio are retained.

~~~powershell
$env:PYTHONPATH="src"
$env:MOODIFY_LIBRARY="E:/Moodify-Data/library"
.venv/Scripts/python.exe -m moodify.library --refresh --search sitar
~~~

The [publisher catalog](https://incompetech.com/music/royalty-free/) supplies metadata and recordings by Kevin MacLeod. Include the track title, Kevin MacLeod (incompetech.com), the source URL and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with any shared adaptation and identify changes such as separation or remixing. The two local recordings have separate provenance. The index is limited to tracks up to ten minutes. No streaming account integration is included.

The studio metadata distinguishes the estimated BPM from the publisher value. A double-time flag includes an alternate beat grid at half the inferred rate. It does not establish meter or verify the publisher's annotations.

## Player integration

Start with GET /v1/ready for prepared tracks. Each entry includes session, audio and available mix links. GET /v1/session/{code} returns the best complete cached result, preferring Studio over Quick. Use report.duration_s for the timeline, track.title for display and parts for the individual WAV URLs. An unprepared response includes the track and its analysis endpoint. If an artifact is missing, request another Studio job to regenerate it. The ready list excludes incomplete exports.

DELETE /v1/jobs/{job} requests cooperative cancellation. Keep polling until cancelled, failed or complete. An active model window or network read can finish before cancellation takes effect. A job already committed can complete normally. A cancelled job releases its worker. Concurrent Quick and Studio jobs for the same remote song share the first successful download.

Run python benchmarks/check_library.py with this server running to verify the local collection. It checks report fingerprints, sample alignment, range playback and prepared mixes.
