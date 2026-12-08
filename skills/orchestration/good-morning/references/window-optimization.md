# Window optimization

Collect authorized conversation starts, deduplicated by stable ID; exclude automated schedule pings, subagent/system messages and duplicates. Do not retrieve unrelated message bodies. Convert aware timestamps to the selected IANA timezone before extracting hour. Flag invalid or timezone-unknown timestamps; never silently assign UTC. Let H[0..23] count qualifying starts by local clock hour, with N = sum(H). Normalize all candidate calculations over the same history. Use local wall-clock recurrence and report DST limitations.

The source alignment plan supplies weights and component names but not their complete definitions. The following explicit portable operational definitions are provisional pending comparison with the native Gemini original:
- W(a) = {(a+i) mod 24 : i=0..4}; FreshPeak(a) = 5H[a] + 4H[(a+1) mod 24] + 3H[(a+2) mod 24] + 2H[(a+3) mod 24] + H[(a+4) mod 24].
- Cov(a) = sum(H[h] for h in W(a))/N, or zero if N=0.
- Balance(a) = 1 - sum(abs(H[h]/window_total - 0.2) for h in W(a))/1.6 if window_total>0, otherwise 0; clamp to [0,1].
- Score(a) = 0.50*(FreshPeak(a)/max_FreshPeak) + 0.30*Cov(a) + 0.20*Balance(a). Zero denominators contribute zero. Compare unrounded values. Rank by descending Score, descending Cov, then smallest circular distance to current anchor (if known), then earliest local hour.
- Fewer than 15 qualifying records: provisional 07:00 local, no automatic schedule mutation. Recalibrate only when circular distance >= 1 hour AND score gain >= 0.03. Report both scores.

Schedule proposal: anchor at HH:00 local daily, optional user-approved recalibration recurrence; timezone and current schedule identifiers required. One-line zero-tool ping: "Good morning." No claim that a ping resets quotas. Existing Good Morning Anchor and Good Morning Recalibration schedules are preserved during sync. A requested runtime change needs an exact diff, authorization and confirmed tool result.
