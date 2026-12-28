# Names and Splitting

Paths, file names, parts and supporting files are in [SPEC-STANDARD.md](SPEC-STANDARD.md#path--filename-must).
`tools/spec.py new` builds the path and refuses a wrong name. This file helps with what a script
cannot decide: where to split, and what to do when two names are too close.

## Splitting a spec or a plan

Split when a file would cross the size limit of its type ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)).
Split on a boundary, never to reach a line count: before you choose where to cut, open the list of
boundary kinds in [SPEC-SCOPE.md](SPEC-SCOPE.md#size-guidelines).

```
docs/features/payment/design/payment-design-authorization.md
docs/features/payment/impl-plan/payment-impl-plan-01-schema.md
```

- A part of a `prd`, `design`, `test-plan` or `how-to` is named by a noun, the area it covers. A number would
  say nothing about the content, and a new part in the middle would renumber the others.
- A part of an `impl-plan` or a `decision-history` has a number with a zero in front and a phase or period name,
  because these are ordered (ARD-G).
- The entry file stays. It holds the L1 content that counts for all parts and links to each part; it is never an
  empty shell (ARD-BQ).

## Name collisions

What counts as a clash is in [SPEC-STANDARD.md](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must).
`spec.py new` refuses such a name, except for abbreviations (`auth`, `authentication`), which you look for yourself.
Decide by what the names mean, not by picking a winner; the user chooses.

- **The same area:** merge into one feature, then split its `design` by aspect.
- **Different areas with names that are easy to confuse:** rename both, so that each is clear on its own. A bare
  `auth` becomes `payment-auth` and `user-auth`.
- **Two files of one feature:** give the parts more exact nouns. When that is not possible, the name of the feature is
  too general: propose a more specific one, and rename only after the human has confirmed it.

A rename is a decision. Record it in the `decision-history` of each feature it touches, never do it silently, and
update every link to the old name.
