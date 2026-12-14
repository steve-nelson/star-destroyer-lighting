# tools/docs - rebuilding the build-pack PDFs

The PDFs in `build/` are generated. Don't edit them by hand: the next run overwrites them.

- `base/` - the original build pack (November 2026, the Bluetooth version). The source scripts for
  it were never saved, so these PDFs are the starting point.
- `build_docs.py` - copies each base PDF, applies the changes listed in it, and writes the result
  to `build/`. Each change is one readable line: swap a piece of text, rewrite a paragraph in place,
  drop a page, or regenerate a whole page in the same style. The build guide's appendix is printed
  straight from `build/main_nano_esp32.ino`, so it always matches the sketch.
- `pdfedit.py` - the in-place helpers. They keep the original font, size, colour and position, and
  stop with an error if the text isn't found or a new paragraph won't fit.
- `style.py` - ReportLab styles measured from the originals (margins, fonts, colours, tables,
  footer), for regenerated pages.

## Run it

```
python3 -m venv .venv && .venv/bin/pip install -r tools/docs/requirements.txt   # once (Python 3.10+)
.venv/bin/python tools/docs/build_docs.py                                       # writes build/*.pdf
DOCS_OUT=/tmp/docs .venv/bin/python tools/docs/build_docs.py                    # trial run elsewhere
```

Check the pages you changed by eye before committing.

The breadboard test diagrams (`testing/breadboard_test_diagrams.pdf`) didn't need any changes, so
they aren't rebuilt.
