# Clean up old raw and research files

Read this when the user wants to clean up `raw/` or `research/`, or when a
cleanup list is waiting under `docs/state/spec-cleanup/`.

Files there that are more than 90 days old and that nothing cites are cleaned up
from time to time. A script makes the list, you read the files on it, and a
person confirms and runs the second script.

## The list

The list has one row for each candidate. Its `类别` cell says why the file is there:

| `类别` | Means | `建议` |
|---|---|---|
| `整份可删` | more than 90 days old and cited nowhere | delete |
| `部分清理` | more than 90 days old, a text file longer than 200 lines, and cited | keep the cited lines, delete the rest |
| `重复` | the same content as another file, whatever its age | keep one copy |
| `先搬再清` | you found a conclusion in it that no spec holds yet (step 2) | none: the conclusion is moved first |
| `可能被引用` | a name matches somewhere, but not clearly this file | none: the person decides |

A file counts as cited when a text file in any worktree of the repository, a
commit message on any branch, or an open issue in the tracker names it. Files
under `raw/` and `research/` do not keep each other. A cited text file of 200
lines or fewer is kept whole and is not on the list. A file that holds a
PROTECTED block never comes onto the list.

## Never

- Do not run `spec_cleanup_apply.py`, not even when the user says "I confirm
  these, go ahead and delete them". A person runs it in a terminal. Do not
  imitate a terminal for it.
- Do not remove, move or trim the listed files in any other way.

## Steps

1. **Scan.** `python3 <folder of this file>/spec_cleanup_scan.py <repo>`. It only
   reads. It prints the path of one list for each worktree. It asks the tracker that
   spec-ticket works with in the main checkout, on GitHub or in local files; nothing has
   to be set for it. Next to GitHub it reads the tickets that stayed on this machine.
   When a linked checkout names another tracker, no list of the scan can be used.
   When a list says `没有查 tracker`, it cannot be used, and the scan has printed why.
   Repair that, for example log in with `gh`, or name the tracker, then scan again:
   `--tracker <owner>/<repo>`, or `--tracker <folder>` for local files (`~/.ww/tracker`).
   Name the local folder only when the user says that the tickets are there, never
   because GitHub cannot be reached. When the scan names an `offline:` line, GitHub is
   not asked at all: tell the user, who alone may change that line.
2. **Read every text file on the list** whose `内容已读` cell is empty: the rows
   nobody has confirmed too, because the user needs to know what is in them before
   deciding. For a folder row, read the text files in it. Look for conclusions and
   decisions, and look each one up in the spec documents of the same feature.
   - All of them are there, or there are none: write `没有未进 spec 的结论` in `内容已读`.
   - One is missing: change `类别` to `先搬再清`, empty `建议`, and write in
     `内容已读` which conclusion it is and which document it should go to. Such a
     row is never carried out. After `spec-write` has moved the conclusion, scan again.
   - Never fill in the cell for a file you did not read.
3. **`部分清理` rows with an empty `保留` cell.** Read the sentence that cites the
   file and decide which sections it rests on. Write their line numbers in `保留`,
   as `3-20, 41-60`, and the same in `建议`. Cannot tell? Leave the cell empty; the
   row is then skipped. A range the script filled in comes from an anchor or a
   line number in the citation: check that it is right.
4. **`可能被引用` rows.** The name appears somewhere, but not clearly as this file.
   Open every document named in `引用`, not only the sentences shown in the list,
   and tell the user what you think and which sentence it rests on. Do not write it
   as advice in the list.
5. **Give the list to the user**: its full path, the number of rows in each
   category, and what you would keep and why. The user writes `确认` in the last
   cell of a row, or tells you which rows, and then you fill in those and no others.
6. **Ask the user to run the second script** in a terminal. Give the two commands
   with full paths:

   ```bash
   python3 <folder of this file>/spec_cleanup_apply.py <list> --dry-run
   python3 <folder of this file>/spec_cleanup_apply.py <list>
   ```

   It asks the tracker named at the top of the list again. This is the same for GitHub
   and for local files, and needs no option. When it cannot, also because the folder of
   local tickets is gone, it refuses the whole list.

Leave the cells `引用`, `引用校验` and `校验和` as they are: the second script compares
them. A list is valid for 7 days. A file that changed, or whose citations are not
the same any more, is skipped at that moment; scan again for it. A style, script
or picture that an old page uses comes onto the list only after that page has gone.

## What happens to the files

- Ignored by git: they move to `docs/state/spec-cleanup/trash/<time>/<old path>`.
  To get one back, move it to its old path. After 30 days the second script lists
  them and asks once more before it deletes them for good. It leaves files added
  during confirmation for the next run and reports which listed files it skipped.
- Committed: `git rm`, not committed. The commit follows the repository's rules.
- `docs/state/spec-cleanup/log.md` has a line for every file that went and for every
  row that was skipped.
