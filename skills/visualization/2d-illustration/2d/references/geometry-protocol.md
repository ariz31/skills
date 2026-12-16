# Geometry protocol

Canonical SI coordinates use x right and y up. Map screen x = ox + s*x, screen y = oy - s*y with finite positive scale s; invert exactly. Keep geometry and dimensions in world coordinates, text in screen space. Preserve stable IDs and provenance. Label non-scale diagrams.

Layer order: bg-grid, primary-fills, primary-strokes, secondary-detail, dynamic-overlays, dimensions, annotations, interactive-hud. Apply the same order in SVG, Canvas and export. Render dimensions from canonical endpoints. Scale bar pixels / world length must agree with s within 2%. Reserve safe margins and use measured text boxes; relocate labels or use leader lines rather than cover geometry. Never silently hide required dimensions.
