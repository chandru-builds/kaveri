# Kaveri

[![][Fontspector]](https://chandru-builds.github.io/kaveri/fontspector/fontspector-report.html)
[![][OpenType]](https://chandru-builds.github.io/kaveri/fontspector/fontspector-report.html)
[![][Universal]](https://chandru-builds.github.io/kaveri/fontspector/fontspector-report.html)
[![][Google Fonts]](https://chandru-builds.github.io/kaveri/fontspector/fontspector-report.html)
[![][Glyphset]](https://chandru-builds.github.io/kaveri/fontspector/fontspector-report.html)

[Fontspector]: https://img.shields.io/endpoint?url=https%3A%2F%2Fchandru-builds.github.io%2Fkaveri%2Fbadges%2FFontspectorQA.json
[OpenType]: https://img.shields.io/endpoint?url=https%3A%2F%2Fchandru-builds.github.io%2Fkaveri%2Fbadges%2FOpentypeSpecificationChecks.json
[Universal]: https://img.shields.io/endpoint?url=https%3A%2F%2Fchandru-builds.github.io%2Fkaveri%2Fbadges%2FUniversalProfileChecks.json
[Google Fonts]: https://img.shields.io/endpoint?url=https%3A%2F%2Fchandru-builds.github.io%2Fkaveri%2Fbadges%2FFontFileChecks.json
[Glyphset]: https://img.shields.io/endpoint?url=https%3A%2F%2Fchandru-builds.github.io%2Fkaveri%2Fbadges%2FGlyphsetChecks.json

Kaveri is a modulated, approachable Kannada and Latin display typeface crafted by Chandru C, featuring open counters, broad-nib calligraphic entry strokes, a gentle forward slant, and clear conjunct legibility. Designed to balance editorial warmth with everyday reading comfort across headlines and short-to-medium passages.

It includes full OpenType Kannada shaping alongside a matching minimal Latin kernel covering uppercase and lowercase letters, numerals, currency symbols, and everyday punctuation.

![Kaveri Specimen](documentation/image1.png)

## Details

- **Style:** Regular (static TTF)
- **Primary script:** Kannada (`Knda`)
- **Subsets:** `kannada`, `latin`, `menu`
- **Glyphs:** 906 glyphs (`UPM = 1000`)
- **Category:** Display

## About

Designed and engineered by [Chandru C](https://github.com/chandru-builds).

## Building

Fonts are built automatically by GitHub Actions — take a look in the "Actions" tab for the latest build.

To build and check locally:

- `make build` will compile the font files into `fonts/`.
- `make test` will run [Fontspector](https://fonttools.github.io/fontspector/)'s quality assurance tests.
- `make proof` will generate HTML proof files.

To reuse an existing shared virtual environment instead of creating a local `venv/`, override `VENV`:

```bash
make build VENV=/path/to/your/venv
```

Proof files and QA reports are published automatically via GitHub Actions at `https://chandru-builds.github.io/kaveri`.

## Changelog

**22 Dec 2026. Version 1.000**

- Initial release of Kaveri Regular with full Kannada OpenType shaping and minimal Latin kernel.

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is available with a FAQ at https://openfontlicense.org

## Repository Layout

This font repository structure is inspired by [Unified Font Repository v0.3](https://github.com/unified-font-repository/Unified-Font-Repository), modified for the Google Fonts workflow.
