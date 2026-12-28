# Paths, Names, and Splitting

## The path

```
docs/features/<feature>/<type>/<feature>-<type>.md
```

One file per type per feature by default. All six types may be split into parts;
when a type has parts, the entry file `<feature>-<type>.md` must exist and link to
each part (ARD-BQ, document-standard DSGN-B).

- `<feature>` is kebab-case, lowercase, no spaces or special characters
- The filename repeats the feature and the type, so a file is identifiable
  outside its directory
- What counts as a supporting file: see
  [SPEC-STANDARD.md](SPEC-STANDARD.md#path--filename-must) (document-standard DSGN-B).
- A feature has one `decision-history` entry file. It may split into parts and
  is exempt from the size cap: it is append-only history, never trimmed

## Splitting a spec or a plan

Split when one file would cross its type's DSGN-B hard cap ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)). Split on a boundary, never to
reach a line count: before you choose where to cut, open the list of boundary kinds in
[SPEC-SCOPE.md](SPEC-SCOPE.md#size-guidelines).

```
docs/features/payment/design/payment-design-authorization.md
docs/features/payment/design/payment-design-settlement.md
docs/features/payment/impl-plan/payment-impl-plan-01-schema.md
docs/features/payment/impl-plan/payment-impl-plan-02-api.md
```

- A `prd`, `design` (spec), `test-plan` or `how-to` part takes a bounded-context noun. Never a number: a number says
  nothing about the contents, and inserting a part forces a renumber across the
  set. A spec is cut by bounded context, so a noun carries the meaning
- An `impl-plan` or `decision-history` part takes a zero-padded sequence plus a
  phase or period name. Both are ordered, so the number carries meaning there (ARD-G)
- When a type has parts, the entry file `<feature>-<type>.md` must exist (ARD-BQ).
  It holds the global L1 constraints and links to each part; never an empty shell

## Name collisions

Check a new feature or file name against what already exists, every time a
document is placed — in Organize before creating, and in Lint across the tree.
Any one of these is a collision:

| Signal | Example |
|---|---|
| Identical after normalization | `Payment` vs `payment` |
| One name's tokens are a subset of the other's | `auth` within `auth-service` |
| Singular, plural, or a common abbreviation of the same word | `doc`/`docs`, `auth`/`authentication` |
| Edit distance at most 2 on the hyphenated name | `payment-api` vs `payments-api` |

Resolve by intent, not by picking a winner:

- **Same bounded context** — merge into one feature folder, then split its `design`
  by aspect
- **Different contexts, confusable names** — rename both so each is
  distinguishable (a bare `auth` becomes `payment-auth` and `user-auth`), and
  record the rename in the affected feature's `decision-history`
- **A file collision inside one feature** — make the aspect names distinct; if
  they cannot be, the feature name is too generic: propose a more specific one, wait for the human to
  confirm it, then rename and record it as above

A rename is a decision. Log it rather than performing it silently, because every
inbound link and every reader's memory of the old name has to be updated.
