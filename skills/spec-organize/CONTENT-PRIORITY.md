# Content Priority

A spec is trimmed from the bottom up. Every piece of content has one of four levels, and the level decides what
happens when the document has to shrink. The rule, with the full list of what is L1, is in
[SPEC-STANDARD.md](SPEC-STANDARD.md#levels-of-content-must-ard-h). This file explains it for a review; where the two
differ, that file is right.

## The four levels

| Level | Holds | Test | On trim |
|---|---|---|---|
| **L1 Decisive** | What the system must do and must not do | Remove it and a reader implements something different | **Never deleted** |
| **L2 Rationale** | Why this design: reasons, the measurement or incident behind a rule, the link to the discussion | Remove it and the rule still holds, but nobody knows why | Moved out or compressed |
| **L3 Alternatives** | Rejected options and why; comparisons between them | Remove it and the rule still holds, but the road not taken is lost | Deleted after L4 |
| **L4 Support** | Raw research, mockups, sample data, long logs, meeting notes, a copy of a glossary, background teaching | Remove it and nothing about the behavior is lost | Deleted first |

Four kinds of L1 are easy to take for L2: what is **out of scope**, an **assumption**, a **compatibility or migration
constraint**, and an **open question**. An implementation built on a dropped assumption, or one that breaks a dropped
constraint, is as wrong as one that ignores a stated requirement.

## A duplicated fact is L4

A fact has one home. A second copy of it is a defect, because it is a second place to update and a second place to
be wrong. Replace the copy with a link to the document that owns the fact; that link is L4, and it stays as long as
something depends on it.

One case is not a duplicate: a rule that a spec and a skill both need ([SPEC-STANDARD.md](SPEC-STANDARD.md#citing-instead-of-repeating-must)).

## What belongs at no level

Code detail deeper than a design holds — the "Out" list in [SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it) — is not L4.
It belongs in the code and not in the spec.

## Trimming procedure

1. Clean up what is more than 90 days old and cited nowhere under the feature's
   `raw/` and `research/`: follow [CLEANUP.md](CLEANUP.md).
2. Replace every repeated fact with a link to the document that owns it.
3. Delete the remaining L4 content. Move research and long logs to the feature's
   gitignored scratch instead of deleting them, and keep a link if the
   spec cites them. What you move there falls under the 90 days of step 1.
4. Delete L3 content, unless a rejected alternative is the only thing that keeps
   the decision from being argued again, or is recorded nowhere else.
5. Compress L2: keep the reason, drop the story around it.
6. Never delete L1, nor a finished item and its mark ([SPEC-STANDARD.md](SPEC-STANDARD.md#finished-items-stay-must-ard-eh)).
7. If the document is still over the size limit of its type ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)), split it on a boundary:
   [NAMING.md](NAMING.md#splitting-a-spec-or-a-plan).

Deleting L1 to fit a size limit is a defect, not an improvement.
