# Render acceptance

Score each shot: geometry and anchors (40), viewpoint/crop/horizon (20), material fidelity (15), coherent light/physical plausibility (15), image cleanliness (10). Require **95/100** and no veto. Compare side-by-side or overlay projected silhouette, level lines, opening corners, roof/ground contacts and key contents. Record actual evidence, score per criterion, and residual uncertainty. No self-awarded score for skipped inspections.

Veto on material geometric drift, camera drift, blank/invalid PNG, recorded console or loading errors, WebGL loss, HUD leakage, geometry-obscuring additions, unapproved changes, or missing comparison evidence. Correct capture before synthesis; regenerate only failed views. When native synthesis is unavailable, label outputs as viewport captures and prompt pack, not rendered images. Record SHA-256 and shot identification for source and final files.
