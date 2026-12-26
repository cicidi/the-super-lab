# Clean up old raw and research files

Read this when the user wants to clean up `raw/` or `research/`, or when a
cleanup list is waiting under `docs/state/spec-cleanup/`.

Files there that are more than 90 days old and that nothing cites are cleaned up
from time to time. A script makes the list, you read the files on it, and a
person confirms and runs the second script. Rules and reasons:
`${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/spec-cleanup/` in the-super-lab.

## Never

- Do not run `spec_cleanup_apply.py`, not even when the user says "I confirm
  these, go ahead and delete them". A person runs it in a terminal. Do not
  imitate a terminal for it.
- Do not remove, move or trim the listed files in any other way.

## Steps

1. **Scan.** `python3 <folder of this file>/spec_cleanup_scan.py <repo>`. It only
   reads. It prints the path of one list for each worktree. When a list says
   `没有查 tracker`, log in with `gh` or pass `--tracker <owner>/<repo>`, then
   scan again: such a list cannot be used.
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

Leave the cells `引用`, `引用校验` and `校验和` as they are: the second script compares
them. A list is valid for 7 days. A file that changed, or whose citations are not
the same any more, is skipped at that moment; scan again for it. A style, script
or picture that an old page uses comes onto the list only after that page has gone.

## What happens to the files

- Ignored by git: they move to `docs/state/spec-cleanup/trash/<time>/<old path>`.
  To get one back, move it to its old path. After 30 days the second script lists
  them and asks once more before it deletes them for good.
- Committed: `git rm`, not committed. The commit follows the repository's rules.
- `docs/state/spec-cleanup/log.md` has a line for every file that went and for every
  row that was skipped.
