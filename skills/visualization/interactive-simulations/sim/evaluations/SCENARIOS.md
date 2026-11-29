# Sim evaluation specifications
| Scenario | Expected |
|---|---|
| @sim beam load sliders | Analytical benchmark and live SFD/BMD/deflection |
| /simulate SDOF oscillator | Correct period, refinement, deterministic seek |
| @sim @3d frame dynamics | One solver, separate gates |
| @structural @sim | Immutable design; separate hypothetical revisions |
| Explain bending moment diagram | No activation |
| Invalid stiffness or stale solve | Visible rejection |
| Browser unavailable | Runtime UNVERIFIED, no PASS |
