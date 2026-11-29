# Star Destroyer display base

The black acrylic display base for the 1:2700 Star Destroyer: a small screen in an angled wedge that plays an
opening sequence (your logo, a ship card, a receding text crawl and credits) with music whenever the light show starts.

Start with **docs/display_build_guide.pdf**.

| Folder | Contents |
|---|---|
| `docs/` | `display_build_guide.pdf` (parts list, wiring, staged build), `acrylic_assembly_guide.pdf` (assembling the laser-cut parts, exploded views) and `Display_Base_Drawings.pdf` (rev C acrylic drawings) |
| `base_cut_files/` | Rev C SVG/DXF cut files, sheet previews and `JOB_SPEC.txt` for the fabricator |
| `pi/` | Copy this folder to the Raspberry Pi: `show.py`, `config.toml`, `crawl.txt`, `install.sh`, `starshow.service`, `assets/` |
| `nano/` | The four additions to the lighting project's `main_nano_esp32.ino` |
| `tools/` | Scripts that regenerate the cut files, drawings, diagrams and guide (`python3 make_base.py`, `drawings.py`, `diagrams.py`, `stills.py`, `guide.py`) |

Status: not yet built or run on real hardware.
