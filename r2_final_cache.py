from pathlib import Path
import sys
from unittest.mock import patch
import r2_confidence_cache as cache

if __name__=="__main__":
    names = tuple(p.name for p in sorted(Path(".").glob("anchor[0-3].ogg")))
    if len(names)<2:
        raise ValueError("Need at least two performances")
    with patch.object(cache,"SOURCES",names), patch.object(cache,"OTHERS",()):
        cache.cache(Path(sys.argv[1]))
