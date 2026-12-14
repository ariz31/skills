# Evaluation scenarios

- @minimalist-ui, /minimalist-ui, $minimalist-ui explicitly enable overlay; "make it minimal" does not. No global changes to animate, sim or 3d.
- Calculator/viewer: full-bleed stage, movable collapsible sidebar, dblclick reset and keyboard equivalent, live 0.85/1/1.25 scale, no pills, removable legend aria-pressed and progressive disclosure.
- Verify 375x812, 768x1024, 1280x720, 1440x900 in light/dark and expanded/collapsed/moved states; zero chrome overlap, overflow or clipped labels. Inject 105x44 overlap: hard veto even with high score.
- Cold offline load, no external CDN, contrast AA, reduced motion, mobile drawer safe area, S/L/T/? shortcuts without text-field or domain conflicts. Missing control or browser evidence blocks PASS.
- @minimalist-ui @improve or @persist: Stage 1 checks run before any auditor; injected CDN/overlap/type-scale error stops dispatch. Exact candidate must achieve >=95/100 and zero vetoes.
- Read-only target: report findings without changes; preserve source logic, domain gates and scope.
