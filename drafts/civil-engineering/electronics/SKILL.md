---
name: electronics
description: Draft fire-alarm and low-voltage electronics loads and interfaces for permit coordination.
---

# Electronics Permit Draft

**DRAFT, opt-in only.** Confirm the project brief, locality, verified inputs and requested deliverables. Confirm governing requirements from authoritative current sources before applying them.

## Workflow

Define FDAS coverage, zones, notification and alarm interfaces; document voltage drop and standby/alarm battery assumptions. Separate FDAS from CCTV, telecom, pathways and network power. Identify interface, labeling and penetration requirements without certifying commissioning.

## Handoff

Emit only the owned electronics slice of mepf_loads.v1.json and relevant interfaces. Verify RA 9292 scope, electronics code and applicable Fire Code/NFPA 72 editions with the responsible Professional Electronics Engineer.

## BIM Coordination Handoff

Publish SI physical FDAS, telecom, CCTV and low-voltage pathway centerlines/envelopes in companion BIM coordination geometry keyed to the verified load handoff and shared plan revision. Include beam-soffit hanger and saddle-clamp offsets, device/service access, power and other discipline separation, and slab/wall sleeve IDs linked to `penetrations[].id`. Send measurable clearances to `bim` for clash and positive-clearance audits; PECE review and structural penetration approval remain mandatory.

Keep `mepf_loads.v1.json` schema-valid; geometry and clearance evidence are separate, not extra schema fields. Unverified dimensions, separation or pending/rejected sleeves remain incomplete; do not route through them.

Keep revision and source evidence with every handoff. Missing or conflicting evidence stays incomplete. Draft assistance only, not PRC-signed, sealed, certified or approved; obtain review by the responsible licensed professionals and authority before submission or construction.
