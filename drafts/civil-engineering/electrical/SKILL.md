---
name: electrical
description: Draft electrical service loads, feeders and emergency power handoffs for permit coordination.
---

# Electrical Permit Draft

**DRAFT, opt-in only.** Confirm the project brief, locality, verified inputs and requested deliverables. Confirm governing requirements from authoritative current sources before applying them.

## Workflow

Inventory connected loads, voltages, phases and duty cycles. Document demand factors, power factor, ampacity, voltage drop, protection coordination, grounding and emergency source assumptions. Separate normal and life-safety loads. Cross-check panel schedules and load diversity; do not energize or authorize installation.

## Handoff

Emit only the owned electrical slice of mepf_loads.v1.json, with equipment loads, penetrations and takeoff IDs. Verify PEC editions, RA 7920 scope, utility and applicable fire requirements with the responsible Professional Electrical Engineer.

## BIM Coordination Handoff

Publish SI physical conduit, cable tray, riser and equipment centerlines/envelopes in companion BIM coordination geometry keyed to the verified load handoff and shared plan revision. Include beam-soffit hanger and saddle-clamp offsets, panel working/access clearance, power-to-communications and other discipline separation, and slab/wall sleeve IDs linked to `penetrations[].id`. Send measurable clearances to `bim` for clash and positive-clearance audits; PEE review and structural penetration approval remain mandatory.

Keep `mepf_loads.v1.json` schema-valid; geometry and clearance evidence are separate, not extra schema fields. Unverified dimensions, separation or pending/rejected sleeves remain incomplete; do not route through them.

Keep revision and source evidence with every handoff. Missing or conflicting evidence stays incomplete. Draft assistance only, not PRC-signed, sealed, certified or approved; obtain review by the responsible licensed professionals and authority before submission or construction.
