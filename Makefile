SOURCES=$(shell python3 scripts/read-config.py --sources )
FAMILY=$(shell python3 scripts/read-config.py --family )
VENV ?= venv
DRAWBOT_SCRIPTS=$(wildcard documentation/*.py)
DRAWBOT_OUTPUT=$(DRAWBOT_SCRIPTS:.py=.png)

help:
	@echo "###"
	@echo "# Build targets for $(FAMILY)"
	@echo "###"
	@echo
	@echo "  make build:  Builds the fonts and places them in the fonts/ directory"
	@echo "  make test:   Tests the fonts with fontspector"
	@echo "  make proof:  Creates HTML proof documents in the out/proof/ directory"
	@echo "  make images: Creates PNG specimen images in the documentation/ directory"
	@echo

build: build.stamp

venv: $(VENV)/touchfile

build.stamp: $(VENV)/touchfile sources/config.yaml $(SOURCES)
	rm -rf fonts
	(for config in sources/config*.yaml; do . $(VENV)/bin/activate; gftools builder $$config; done) && . $(VENV)/bin/activate && python3 scripts/postprocess_font.py fonts/ttf/*.ttf && touch build.stamp

$(VENV)/touchfile: requirements.txt
	test -d $(VENV) || python3 -m venv $(VENV)
	. $(VENV)/bin/activate; pip install -Ur requirements.txt
	touch $(VENV)/touchfile

test: build.stamp
	which fontspector || (echo "fontspector not found. Please install it with 'cargo binstall fontspector'." && exit 1)
	TOCHECK=$$(find fonts/variable -type f 2>/dev/null); if [ -z "$$TOCHECK" ]; then TOCHECK=$$(find fonts/ttf -type f 2>/dev/null); fi ; \
	SLUG=$$(echo "$(FAMILY)" | tr '[:upper:]' '[:lower:]' | tr -cd 'a-z0-9'); \
	STAGE="out/check/$$SLUG"; \
	rm -rf "$$STAGE"; mkdir -p "$$STAGE" out/fontspector; \
	cp $$TOCHECK "$$STAGE/"; \
	test -f "ofl/$$SLUG/METADATA.pb" && cp "ofl/$$SLUG/METADATA.pb" "$$STAGE/" || true; \
	test -f "OFL.txt" && cp "OFL.txt" "$$STAGE/" || true; \
	test -f "documentation/DESCRIPTION.en_us.html" && cp "documentation/DESCRIPTION.en_us.html" "$$STAGE/" || true; \
	INPUTS="$$(echo $$STAGE/*.ttf)"; \
	test -f "$$STAGE/METADATA.pb" && INPUTS="$$INPUTS $$STAGE/METADATA.pb" || true; \
	test -f "$$STAGE/OFL.txt" && INPUTS="$$INPUTS $$STAGE/OFL.txt" || true; \
	test -f "$$STAGE/DESCRIPTION.en_us.html" && INPUTS="$$INPUTS $$STAGE/DESCRIPTION.en_us.html" || true; \
	fontspector --profile googlefonts -x unreachable_glyphs -x googlefonts/tofu -l warn --full-lists --succinct --html out/fontspector/fontspector-report.html --ghmarkdown out/fontspector/fontspector-report.md --badges out/badges $$INPUTS || echo '::warning file=sources/config.yaml,title=fontspector failures::The fontspector QA check reported errors in your font. Please check the generated report.'

proof: venv build.stamp
	which diff3proof || (echo "diff3proof not found. Please install it with 'cargo binstall diffenator3'." && exit 1)
	TOCHECK=$$(find fonts/variable -type f 2>/dev/null); if [ -z "$$TOCHECK" ]; then TOCHECK=$$(find fonts/ttf -type f 2>/dev/null); fi ; . $(VENV)/bin/activate; mkdir -p out/ out/proof; diff3proof $$TOCHECK --output out/proof

images: venv $(DRAWBOT_OUTPUT)

%.png: %.py build.stamp
	. $(VENV)/bin/activate; python3 $< --output $@

clean:
	rm -rf venv build.stamp out
	find . -name "*.pyc" -delete

update-project-template:
	npx update-template https://github.com/googlefonts/googlefonts-project-template/

update: venv
	$(VENV)/bin/pip install --upgrade pip-tools
	# See https://pip-tools.readthedocs.io/en/latest/#a-note-on-resolvers for
	# the `--resolver` flag below.
	$(VENV)/bin/pip-compile --upgrade --verbose --resolver=backtracking requirements.in
	$(VENV)/bin/pip-sync requirements.txt

	git commit -m "Update requirements" requirements.txt
	git push
