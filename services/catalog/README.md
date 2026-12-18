# Catalog service

Imported from Aarush Srivastava's moodify-core at 41a3dfc. The application in apps/web comes from moodify-web at 1c69efd with its existing credits and font licenses. Original repositories retain their histories. No deployment configuration was transferred.

Run python -m uvicorn service:app --host 127.0.0.1 --port 8765 from this directory with requirements.txt installed. The service uses the public sample in apps/web/site. Run python -m unittest discover here to check playlist rules.

The private database, predictions, annotations, credentials, checkpoints and evaluation artifacts are excluded. Full library queries require a locally built library.db. The offline importer expects authorized dataset.csv, popular_tracks.csv and extra_tracks.zip under the repository data directory. Optional local editions, Hindi labels, predictions and measurements can enhance results. Existing hosted demo links still point to the original deployment.
