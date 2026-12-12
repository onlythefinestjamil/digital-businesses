# One entry point for the Milo interior.
# The default book is the 2pt letter PDF. Other targets are options.

PYTHON ?= python3
BOOK := Coloring_Books/Milo_36_Page_Prototype

.PHONY: help syntax test build preflight proof build-4pt proof-4pt interiors

help:
	@echo "make build       2pt pages and the letter PDF (the book)"
	@echo "make preflight   check the book SVG pages and the letter PDF"
	@echo "make proof       page PNGs and a contact sheet under $(BOOK)/proof/"
	@echo "make test        unit tests"
	@echo "make syntax      node --check and py_compile"
	@echo "make build-4pt   optional 4pt interior, PDF, and preflight"
	@echo "make proof-4pt   PNGs for /tmp/milo-4pt.pdf"
	@echo "make interiors   letter, 8x10, and 8.25x11 interiors with placeholder front matter"

syntax:
	node --check Milo_Prototype/generate_prototype.js
	node --check Milo_Prototype/complete_pages.js
	node --check Milo_Prototype/make_contact_sheet.js
	node --check Milo_Prototype/build_prototype.js
	$(PYTHON) -m py_compile $(BOOK)/generate_v2.py
	$(PYTHON) -m py_compile $(BOOK)/generate_v3.py
	$(PYTHON) -m py_compile $(BOOK)/generate_v3_plain.py
	$(PYTHON) -m py_compile $(BOOK)/make_pdf.py
	$(PYTHON) -m py_compile $(BOOK)/preflight.py
	$(PYTHON) -m py_compile $(BOOK)/render_proof.py
	$(PYTHON) -m py_compile $(BOOK)/stroke_samples.py
	$(PYTHON) -m py_compile $(BOOK)/cover_template.py
	$(PYTHON) -m py_compile $(BOOK)/regions.py

test:
	$(PYTHON) -m unittest discover -s tests -q

build:
	$(PYTHON) $(BOOK)/generate_v3.py
	$(PYTHON) $(BOOK)/make_pdf.py

preflight:
	$(PYTHON) $(BOOK)/preflight.py

proof:
	$(PYTHON) $(BOOK)/render_proof.py

build-4pt:
	$(PYTHON) $(BOOK)/generate_v3.py --outline 4
	$(PYTHON) $(BOOK)/make_pdf.py --pages $(BOOK)/pages_4pt --output /tmp/milo-4pt.pdf
	$(PYTHON) $(BOOK)/preflight.py --pages $(BOOK)/pages_4pt --pdf /tmp/milo-4pt.pdf --max-outline 4.6

proof-4pt:
	$(PYTHON) $(BOOK)/render_proof.py --pdf /tmp/milo-4pt.pdf --out $(BOOK)/proof/4pt

interiors:
	$(PYTHON) $(BOOK)/make_pdf.py --bleed 0.125 --gutter 0.375 --marks --output /tmp/milo-proof.pdf
	$(PYTHON) $(BOOK)/preflight.py --pdf /tmp/milo-proof.pdf --bleed 0.125 --marks
	$(PYTHON) $(BOOK)/make_pdf.py --trim 8.5x11 --front-matter --output /tmp/milo-letter-fm.pdf
	$(PYTHON) $(BOOK)/preflight.py --pdf /tmp/milo-letter-fm.pdf --pdf-pages 40
	$(PYTHON) $(BOOK)/make_pdf.py --trim 8x10 --bleed 0.125 --outside-bleed --front-matter --output /tmp/milo-8x10.pdf
	$(PYTHON) $(BOOK)/preflight.py --pdf /tmp/milo-8x10.pdf --trim 8x10 --bleed 0.125 --outside-bleed --pdf-pages 40
	$(PYTHON) $(BOOK)/make_pdf.py --trim 8.25x11 --bleed 0.125 --outside-bleed --front-matter --single-sided --output /tmp/milo-8.25x11.pdf
	$(PYTHON) $(BOOK)/preflight.py --pdf /tmp/milo-8.25x11.pdf --trim 8.25x11 --bleed 0.125 --outside-bleed --pdf-pages 77
