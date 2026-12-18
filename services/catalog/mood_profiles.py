"""Heuristic targets for soft preferences only. Never certify a restriction."""

# BPM, energy, danceability, valence, acousticness, instrumentalness.
# None leaves a dimension unconstrained.
PROFILES = {
    "party": (124,.88,.86,.85,.08,None),
    "adrenaline": (151,.95,.57,.47,.06,None),
    "aggressive electronic": (145,.98,.64,.17,.01,.68),
    "groovy": (106,.63,.91,.61,None,None),
    "cinematic excitement": (135,.82,.32,.38,.36,.84),
    "energetic": (134,.9,None,None,.13,None),
    "happy": (116,.68,.72,.94,None,None),
    "sad": (78,.32,.4,.1,.69,None),
    "calm": (76,.18,.43,.49,.83,None),
    "angry": (148,.96,.38,.12,.05,None),
    "romantic": (89,.43,.57,.58,.54,.02),
    "melancholic": (93,.41,.48,.21,.54,None),
    "focused": (94,.36,.58,.42,None,.88),
    "dreamy": (85,.34,.37,.55,.52,.55),
    "nostalgic": (101,.51,.55,.46,.43,None),
    "uplifting": (127,.79,.62,.78,.19,None),
    "study": (84,.26,.49,.48,.6,.91),
    "workout": (143,.91,.72,.54,.07,None),
    "driving": (117,.74,.66,.51,.19,None),
    "cinematic": (108,.59,.29,.4,.51,.83),
}


def similarity(features, name):
    keys = ("tempo","energy","danceability","valence","acousticness","instrumentalness")
    weights = (1.5,2,1.5,1.5,1,1)
    error = mass = 0
    for key, target, weight in zip(keys, PROFILES[name], weights):
        if target is None:
            continue
        scale = 85 if key == "tempo" else 1
        error += weight * min(1, abs(features[key]-target)/scale)**2
        mass += weight
    fit = 1 - (error/mass)**.5
    # Reduce overlap with club tracks when synthetic and highly danceable.
    if name.startswith("cinematic"):
        fit -= .7 * max(0,features["danceability"]-.4) * (1-features["acousticness"])
    return max(0,fit)
