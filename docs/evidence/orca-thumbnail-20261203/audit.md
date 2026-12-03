# Evidence readiness audit

Verdict: **Ready to publish this software-test evidence.** Not a claim that physical
U1 validation or the entire competition submission is complete.

No blockers for the stated function-level claim. The project still lacks a physical
U1 screen check, relevant to the competition's separate Completeness criterion.

| Claim | Evidence | Status |
| --- | --- | --- |
| Stock does not meet the higher G-code floor | stock.txt, pinned source hashes | 50 checks, 12 channel mismatches across four cases |
| PR meets the color-value contract | fixed.txt, same test | 50 checks, zero failures |
| Other color modes retain their floor | Four flag combinations and legacy overload checks | Passing on PR |
| Tests distinguish behavior changes | manifest.json, mutations.md | 67 detected; 115 compile failures excluded; nine equivalent survivors |
| Source is not a rewritten algorithm | Extraction with unique-match guards; original ColorRGBA header/constructor | Checked; adapter is explicitly bounded |
| Renderer and printer screen work | No such evidence from this harness | Not claimed |

Counts, references, local links and boundaries were checked against the final run.
No figures or statistical score are presented. The test and extraction received
an independent code review; its non-finite-comparison finding was fixed before
the recorded final campaign. No new production fix or award is claimed.
