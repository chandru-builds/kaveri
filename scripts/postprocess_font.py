"""Post-process gftools-builder TTF outputs to preserve meta table & GDEF mark classes.

Auto-synced from FontCreation — edit only if changing post-compile binary tables.
"""

from __future__ import annotations

import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable


def postprocess(ttf_path: Path) -> None:
    tt = TTFont(str(ttf_path))

    # 1. Preserve OpenType meta ScriptLangTags (dlng/slng)
    meta_tbl = newTable("meta")
    meta_tbl.data = {"dlng": "Knda, Latn", "slng": "Knda, Latn"}
    tt["meta"] = meta_tbl

    # 2. Ensure combining marks (0x0300-0x036F) & Kannada U+0CE2/U+0CE3 are GDEF class 3 (Mark)
    if "GDEF" in tt and getattr(tt["GDEF"].table, "GlyphClassDef", None) is not None:
        cdefs = tt["GDEF"].table.GlyphClassDef.classDefs
        cmap = tt.getBestCmap() or {}
        for cp, gname in cmap.items():
            if (0x0300 <= cp <= 0x036F) or cp in (0x0CE2, 0x0CE3):
                cdefs[gname] = 3

    # 3. Set OVERLAP_COMPOUND (0x0400) ONLY on genuinely overlapping composite glyphs (requires pathops)
    try:
        import pathops
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        from fontTools.pens.transformPen import TransformPen

        if "glyf" in tt:
            gs = tt.getGlyphSet()
            glyf = tt["glyf"]
            for gname in tt.getGlyphOrder():
                g = glyf[gname]
                if not g.isComposite() or len(g.components) < 2:
                    continue
                paths = []
                for comp in g.components:
                    p = pathops.Path()
                    rec = DecomposingRecordingPen(gs)
                    gs[comp.glyphName].draw(rec)
                    m = (
                        comp.transform[0][0] if hasattr(comp, "transform") else 1,
                        comp.transform[0][1] if hasattr(comp, "transform") else 0,
                        comp.transform[1][0] if hasattr(comp, "transform") else 0,
                        comp.transform[1][1] if hasattr(comp, "transform") else 1,
                        getattr(comp, "x", 0),
                        getattr(comp, "y", 0),
                    )
                    rec.replay(TransformPen(p.getPen(), m))
                    if p.bounds is not None:
                        paths.append(p)
                has_ov = False
                for i in range(len(paths)):
                    for j in range(i + 1, len(paths)):
                        inter = pathops.Path()
                        pathops.intersection([paths[i]], [paths[j]], inter.getPen())
                        if inter.bounds is not None and abs(inter.area) > 1.0:
                            has_ov = True
                            break
                    if has_ov:
                        break
                if has_ov:
                    g.components[0].flags |= 0x0400
                elif g.components[0].flags & 0x0400:
                    g.components[0].flags &= ~0x0400
    except ImportError:
        pass

    tt.save(str(ttf_path))
    tt.close()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            postprocess(p)
            print(f"Post-processed {p} (meta + GDEF + exact overlaps)")
