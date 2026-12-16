# Audit protocol

Score geometry/source fidelity 35, scale/dimensions 20, spatial layout 20, interactions/export 15, accessibility/code 10. Require >=95/100 with no veto. Wrong geometry/units/scale, overlapping required labels, clipping, inverted layers, broken interaction/export, missing runtime evidence and fabricated measurements block certification.

Emit JSON viewport {width,height}, world_to_screen_scale (positive pixels/unit), scale_bar {world_length,pixel_length}, layers (ordered names), labels [{id,x,y,width,height}], dimensions [{id,canonical,rendered}]. All numeric values finite, screen boxes in CSS pixels. Run auditor on desktop/mobile snapshots including resize and changed parameters. Compare actual rendered dimension text and geometry. A static manifest pass does not establish browser behavior.
