# Interview round and handoff contract

## Input (UTF-8 JSON)
The stdlib renderer is the executable schema authority. Invoke it with a round JSON file and --output interview-round-N.html; absent --output, it writes beside the input. Invalid inputs exit nonzero without producing output. Supply an established, nonempty vision, not a placeholder. Use stable globally unique ASCII IDs (1–80 letters, digits, dots, underscores or hyphens; first character alphanumeric).

| Field | Type and constraints |
|---|---|
| project_title, vision_summary | Nonempty strings |
| round_number | Integer >= 1 |
| mode_default | refinement or acceptance (falls back to refinement while blocked) |
| locked_decisions | Array of {id, section, question, answer}, nonempty strings; empty on round 1 |
| contradictions_to_resolve | Array of {id, summary, option_a, option_b}, nonempty strings; choices differ |
| sections | Nonempty array of {id, title, description, questions}; questions nonempty |
| conflict_rules | Optional array of {when: [{q, value}, ...], message}; at least two distinct question IDs per rule |

Every question requires id, prompt, why_it_matters (nonempty strings), type, required (boolean). Types: single, multi, text, textarea, number, range, boolean. Single/multi require options (at least two unique nonempty strings), optional allow_other (default true). Any type may specify allow_delegate (default false). Number/range accept finite min, max and positive step; range requires min and max. Unknown fields, invalid types, duplicate IDs/JSON keys, dangling references and dependency cycles are rejected. Numbers must be finite and within JavaScript's safe integer magnitude; numeric predicates must be on the specified input step grid. Choice predicates cannot be blank.

Optional depends_on: {question_id, equals}; equals is a scalar of the target question type. Multi-select matches membership, not array equality. A hidden or delegated parent cannot activate a dependent question, even if its stale answer matches. Conflicts match only visible, answered, nondelegated questions, by the same equality rules. Contradictions require a separate explicit resolution (A, B, or custom text). IDs of old locked decisions must not be reused for new questions; reference them in contradiction summaries. Keep exact previously confirmed answers.

## Example
```json
{
  "project_title": "Offline teaching tool",
  "vision_summary": "Deliver a quiz that works offline on a classroom laptop.",
  "round_number": 1,
  "mode_default": "refinement",
  "locked_decisions": [],
  "contradictions_to_resolve": [],
  "sections": [
    {"id":"ux","title":"Interaction","description":"Choose display behavior.",
     "questions":[
       {"id":"mobile","prompt":"Support mobile?","why_it_matters":"Changes layout.","type":"boolean","required":true},
       {"id":"layout","prompt":"Mobile layout?","why_it_matters":"Controls navigation.","type":"single","required":true,"options":["Cards","List"],"allow_delegate":true,"depends_on":{"question_id":"mobile","equals":true}}
     ]}
  ],
  "conflict_rules":[]
}
```

## UI and state


## Copyable Markdown handoff

Use navigator.clipboard.writeText, then focus/select the visible readonly preview and attempt document.execCommand('copy'); report success only when confirmed. Manual selection and .md download remain available. Browser sandbox restrictions can prevent download or copy; disclose if unverified.

## Inline fallback without Python
Use the same single-file HTML structure: inline style, static header/nav/article/preview, application/json data script with every &, < and > escaped as Unicode sequences, and an inline script reading textContent and constructing nodes with createElement/textContent. Never interpolate user data as markup, attributes, executable JS or URLs. Preserve all controls, conditional/conflict behavior, mode gating and copy/download. If unable to implement/test the contract, provide a structured chat questionnaire and explicit gap report, not a claimed equivalent artifact.

For final acceptance, independently check scope, non-goals, assumptions, requirements, dependencies, constraints, failure behavior, testable acceptance criteria, authorization and material contradictions; deliver the specification and standalone execution prompt in chat or optional offline HTML. 

## Interview 1.1.0 interaction and handoff

Default to the minimalist one-card Quiz; List shows the same fields and preserves all answers. Use horizontal swipe, arrow keys outside inputs, or sticky Back/Next. Regular single and Yes/No choices advance after a brief pause. Done jumps to the brief. Skipped/cleared visible answers mean Let AI Decide (including fields marked required in legacy input); hidden fields are omitted. Only incomplete Other, unresolved contradictions, or active conflict rules block Final Acceptance review unless Early Override is requested, and override does not authorize action.

Draft short prompts (about 12 words), one-line context, and 1–5 word choice labels. Target 3–6 minutes with about 12–20 relevant questions where useful; do not pad. The portable Project Requirements Brief groups confirmed answers by section, lists AI-decides defaults and any locked decisions, contradictions or open issues, and ends with a chat-agnostic Next Step. Copy using Clipboard API or a mounted offscreen textarea; if both fail open and select the preview. Keep Markdown download and offline operation.
