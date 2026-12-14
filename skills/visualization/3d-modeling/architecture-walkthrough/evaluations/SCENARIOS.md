# Architecture walkthrough evaluation scenarios

Specifications, not executed results.

| Input or defect | Expected behavior |
|---|---|
| Explicit @architecture-walkthrough courtyard | Select skill and required 3d; CAD absent |
| House walkthrough with requested DXF | Compose cad, preserve shared nominal model |
| Static house render | No walkthrough activation |
| W down and repeat on orbit | Enter once, no displacement until keyup and new down |
| Joystick release/cancel/lost capture | Zero axes and velocity immediately |
| Concurrent look and joystick | Independent pointer IDs; release one preserves other |
| Window blur or hidden page | All movement/capture cleared |
| Pegman over roof or basin | No valid landing unless explicitly walkable and level-valid |
| Pegman released outside canvas | No stale teleport |
| Orbit handoff after yaw/pitch | Quaternion-preserving Euler conversion and damping cleanup |
| Missing controller or browser | Fail missing behavior evidence; disclose visual/runtime limitations |
| Coplanar wall/pilaster | Canonical 3d gate vetoes delivery until resolved |
| CDN failure | Visible error; no false offline claim |
