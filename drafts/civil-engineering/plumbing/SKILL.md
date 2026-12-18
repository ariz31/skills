---
name: plumbing
description: Draft plumbing fixture-unit, drainage, water supply and storm handoffs for permit coordination.
---

# Plumbing Permit Draft

**DRAFT, opt-in only.** Confirm the project brief, locality, verified inputs and requested deliverables. Confirm governing requirements from authoritative current sources before applying them.

## Workflow

Inventory fixtures and establish utility/sewer conditions. Separate supply WSFU from sanitary DFU and rainfall-driven storm flows. Check pipe slope, vent routing, water pressure, backflow, septic and cistern requirements where applicable; reconcile openings, invert elevations and cleanout access.

## Handoff

Emit only the owned plumbing slice of mepf_loads.v1.json, keyed penetrations and quantities. Verify the applicable plumbing code, PD 856 and RA 9275 with the responsible Registered Master Plumber or Sanitary Engineer as applicable.

## BIM Coordination Handoff

Publish SI physical water, sanitary, vent and storm pipe centerlines/envelopes in companion BIM coordination geometry keyed to the verified load handoff and shared plan revision. Include invert/slope, insulation, beam-soffit hanger and saddle-clamp offsets, cleanout access, inter-discipline separation and slab/wall sleeve IDs linked to `penetrations[].id`. Send measurable clearances to `bim` for clash and positive-clearance audits; RMP/SE review and structural penetration approval remain mandatory.

Keep `mepf_loads.v1.json` schema-valid; geometry and clearance evidence are separate, not extra schema fields. Unverified dimensions, separation or pending/rejected sleeves remain incomplete; do not route through them.

Keep revision and source evidence with every handoff. Missing or conflicting evidence stays incomplete. Draft assistance only, not PRC-signed, sealed, certified or approved; obtain review by the responsible licensed professionals and authority before submission or construction.
