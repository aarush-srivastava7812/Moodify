# Public-domain transition pilot

The original Moodify scan ranked a large level drop at the end of every recording among its top three candidates. The optional interior scan removed all three of those candidates and filled the ranks with changes inside the estimated active audio.

## Recordings and results

| Recording | Duration | End drop in original scan | Highest-ranked interior change | Source |
| --- | ---: | --- | ---: | --- |
| *Livery Stable Blues*, Original Dixieland Jass Band (1917) | 190.38 s | 187.8 s, −29.76 dB, rank 1 | 98.8 s | [Wikimedia Commons recording](https://commons.wikimedia.org/wiki/File:ODJB_Livery_Stable_Blues_1917.ogg), [Library of Congress catalogue](https://www.loc.gov/item/jukebox-186254/) |
| *Vesti la giubba*, Enrico Caruso (1907) | 194.43 s | 191.8 s, −35.56 dB, rank 3 | 43.4 s | [Wikimedia Commons recording](https://commons.wikimedia.org/wiki/File:Vesti_La_Giubba.ogg), [Library of Congress registry](https://www.loc.gov/programs/national-recording-preservation-board/recording-registry/complete-national-recording-registry-listing/?loclr=blogfam) |
| *The Stars and Stripes Forever*, United States Marine Band (2017) | 214.14 s | 210.8 s, −20.12 dB, rank 1 | 120.4 s | [Wikimedia Commons recording](https://commons.wikimedia.org/wiki/File:Sousa%27s_%22The_Stars_and_Stripes_Forever%22_-_United_States_Marine_Band_%282017%29.ogg), [Marine Band release](https://www.marineband.marines.mil/Audio-Resources/The-Complete-Marches-of-John-Philip-Sousa/JPS-Volume-3/) |

The two historical recordings were published before 1923. The Sousa composition dates to the 1890s and its modern recording is a public-domain U.S. federal government work. [National Jukebox rights](https://www.loc.gov/collections/national-jukebox/about-this-collection/rights-and-access/), [Marine Band file rights](https://commons.wikimedia.org/wiki/File:Sousa%27s_%22The_Stars_and_Stripes_Forever%22_-_United_States_Marine_Band_%282017%29.ogg)

## Reproduce the comparison

Save each original Ogg file from its source page with the filename below. Run both commands from the Moodify Restart folder, pointing to the saved recordings.

```powershell
$tracks = 'livery-stable-blues-1917.ogg', 'vesti-la-giubba-1907.ogg', 'stars-and-stripes-forever-2017.ogg'
python .\impact_trial.py freeze --out .\baseline.json $tracks
python .\impact_trial.py freeze --interior --out .\interior.json $tracks
```

Each report stores the exact source fingerprint and the five ranked candidates. The optional filter estimates an active span from the first and last runs of three consecutive roughly 0.2-second frames above a level 24 dB below the 95th percentile of frame RMS power, with a minimum level of −80 dBFS. Both comparison windows must fit inside that span. The option also works in `impact_probe.py` with an individual WAV.

This pass checks one observable failure in three recordings. The active span is an energy estimate and may exclude a quiet musical opening or ending. The candidate times are ready for listening review. Their effect on listeners has yet to be measured.
