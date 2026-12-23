"""Post-process gftools-builder TTF outputs to preserve meta table & composite overlap flags."""

from __future__ import annotations

import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable


def postprocess(ttf_path: Path) -> None:
    tt = TTFont(str(ttf_path))

    # Preserve OpenType meta ScriptLangTags (dlng/slng)
    meta_tbl = newTable("meta")
    meta_tbl.data = {"dlng": "Knda, Latn", "slng": "Knda, Latn"}
    tt["meta"] = meta_tbl

    # Set OVERLAP_COMPOUND (0x0400) on composite glyphs with overlapping component bounds
    if "glyf" in tt:
        glyf = tt["glyf"]
        for gname in tt.getGlyphOrder():
            g = glyf[gname]
            if not g.isComposite() or len(g.components) < 2:
                continue
            boxes = []
            for comp in g.components:
                cg = glyf[comp.glyphName]
                if not hasattr(cg, "xMin"):
                    cg.recalcBounds(glyf)
                if not hasattr(cg, "xMin"):
                    continue
                x0, y0, x1, y1 = cg.xMin, cg.yMin, cg.xMax, cg.yMax
                tx, ty = getattr(comp, "x", 0), getattr(comp, "y", 0)
                boxes.append((x0 + tx, y0 + ty, x1 + tx, y1 + ty))
            has_ov = any(
                boxes[i][0] < boxes[j][2] and boxes[i][2] > boxes[j][0]
                and boxes[i][1] < boxes[j][3] and boxes[i][3] > boxes[j][1]
                for i in range(len(boxes)) for j in range(i + 1, len(boxes))
            )
            if has_ov and not (g.components[0].flags & 0x0400):
                g.components[0].flags |= 0x0400

    tt.save(str(ttf_path))
    tt.close()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            postprocess(p)
            print(f"Post-processed {p} (meta + OVERLAP_COMPOUND)")
