---
name: mechanical
description: Draft HVAC, ventilation and fire-pump loads for permit coordination.
---

# Mechanical Permit Draft

**DRAFT, opt-in only.** Confirm the project brief, locality, verified inputs and requested deliverables. Confirm governing requirements from authoritative current sources before applying them.

## Workflow

Establish occupancy and operating schedules; calculate separate design cases for ventilation and cooling, and reconcile shaft routes, equipment access and support loads. For scoped fire protection, compare verified water supply and demand, identify pump duties and hand off emergency power. Do not infer compliance from equipment selection alone.

## Handoff

Emit only the owned mechanical slice of mepf_loads.v1.json and interfaces. Confirm mechanical-code, fire-code and referenced NFPA or ASHRAE editions with the responsible Professional Mechanical Engineer and reviewing authority.

## BIM Coordination Handoff

Publish SI physical duct, insulated pipe, riser and equipment centerlines/envelopes in the companion BIM coordination geometry, keyed to the verified load handoff and shared plan revision. Include beam-soffit hanger and saddle-clamp offsets, equipment service access, duct/pipe separation and approved slab/wall sleeve IDs linked to `penetrations[].id`. Send measurable clearances to `bim` for clash and positive-clearance audits; never treat a visual pass as PME review or structural penetration approval.

Keep `mepf_loads.v1.json` schema-valid; geometry and clearance evidence are separate, not extra schema fields. Unverified dimensions, separation or pending/rejected sleeves remain incomplete; do not route through them.

Keep revision and source evidence with every handoff. Missing or conflicting evidence stays incomplete. Draft assistance only, not PRC-signed, sealed, certified or approved; obtain review by the responsible licensed professionals and authority before submission or construction.
