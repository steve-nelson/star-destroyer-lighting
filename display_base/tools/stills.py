"""Render a few frames of the sequence for the guide (uses the real show.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pi'))
import show
from PIL import Image
cfg = show.load_config(os.path.join(HERE, '..', 'pi', 'config.toml'))
seq = show.Sequence(cfg)
out = os.path.join(HERE, '..', 'docs', 'img')
shots = [('logo', 0.5), ('logo', 4.5), ('ship', 9.0), ('crawl', 5.0), ('crawl', 17.0), ('crawl', 40.0), ('credits', 6.0), ('credits', 11.0)]
for i, (scene, t) in enumerate(shots):
    Image.fromarray(seq.render(seq.starts[scene] + t)).save(os.path.join(out, f'seq_{i}.png'))
print({n: round(s, 1) for n, s in seq.starts.items()}, round(seq.duration, 1))
