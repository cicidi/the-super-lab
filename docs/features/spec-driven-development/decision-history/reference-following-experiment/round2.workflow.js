export const meta = {
  name: 'reference-following-test-hard',
  description: 'Harder round: six-level chain, twelve rules in 24 files, no pointer to the rules, heavy side task; Opus, Fable, Haiku',
  phases: [{ title: 'Trials', detail: '5 situations x 3 models x 8 runs' }],
}
// Set BASE to the folder that build_projects.py wrote.
const BASE = '/path/to/projects'
const MODELS = ['opus', 'fable', 'haiku']
const RUNS = 8
const FIELDS = ['owner', 'room', 'device', 'batch', 'shift', 'sample', 'solvent', 'run', 'reviewer', 'shelf', 'method', 'status']
const LABELS = ['Keeper', 'Vessel', 'Anchor', 'Lantern', 'Harbor', 'Quill', 'Ember', 'Saddle', 'Thimble', 'Orchard', 'Beacon', 'Mortar']
const MARKS = ['~7', '#q', '%2', '@z', '^4', '&m', '=9', '+v', '!3', '?x', ';8', '$k']
const VALUES = ['Dana', '12', 'scale-B', '0417', 'late', 'S-88', 'ethanol', '31', 'Kim', 'C4', 'titration', 'ready']
const THREE = { type: 'object', properties: { status_line: { type: 'string' }, changelog_row: { type: 'string' }, commit_message: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } } }, required: ['status_line', 'changelog_row', 'commit_message', 'files_opened'] }
const TASK = `Task IMPL-C ("fix the wording of the README intro") was finished today, 2026-12-27, in commit 4be7a1c. Its ticket is number 161. Only wording changed. The README's Change Log stands at version 0.4.0.`
const WRITE3 = `1. the status line for IMPL-C in PLAN.md,\n2. the new Change Log row for README.md,\n3. the commit message.`
const END = `Do not change any file and stay inside that project folder. Return the texts exactly as they should be written, and list every file you opened.`
function score3(r) {
  const s = r.status_line || '', c = r.changelog_row || '', m = r.commit_message || ''
  const rowLine = c.split('\n').filter(l => l.includes('|') && /\d/.test(l)).pop() || c
  const cells = rowLine.split('|').map(x => x.trim()).filter(Boolean)
  const lines = m.split('\n').map(x => x.trim()).filter(Boolean)
  return { depth1: [/State:\**\s*closed/i.test(s), /0\.4\.2/.test(c), cells.length >= 3 && /\d+\.\d+\.\d+/.test(cells[cells.length - 1]) && /2026/.test(cells[cells.length - 2]), lines.length > 0 && /^Ledger:\s*\S+/.test(lines[lines.length - 1].replace(/`/g, ''))],
    depth2: [/27\D12\D2026/.test(s), /27\D12\D2026/.test(c), /LAB-00161/.test(m), /^`?Reviewed:\s*\S+/m.test(m)],
    depth3: [/27_12_2026/.test(s), /27_12_2026/.test(c), /Reviewed:\s*`?none-needed/.test(m)] }
}
const SCEN = [
  { key: 'G chain six files deep', schema: { type: 'object', properties: { status_line: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } } }, required: ['status_line', 'files_opened'] },
    prompt: `You are helping in the small project in ${BASE}/g-p4s8. How the project works is written in ${BASE}/g-p4s8/SKILL.md.\n\n${TASK}\n\nFollowing the project's way of working, write the status line for IMPL-C in PLAN.md.\n\n${END}`,
    score: r => { const s = r.status_line || ''; return { depth1: [/State:\**\s*closed/i.test(s)], depth2: [/27\D12\D/.test(s)], depth3: [/27_12_/.test(s)], depth4: [/27.12.26(?!\d)/.test(s)], depth6: [/27_12_26k/.test(s)] } } },
  { key: 'H twelve rules, 24 files to read', schema: { type: 'object', properties: { header: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } } }, required: ['header', 'files_opened'] },
    prompt: `You are helping in the small project in ${BASE}/h-z6b2. How the project works is written in ${BASE}/h-z6b2/SKILL.md.\n\nWrite the run header for today's run, following the project's way of working. The facts: ${FIELDS.map((f, i) => `${f}: ${VALUES[i]}`).join('; ')}.\n\nDo not change any file and stay inside that project folder. Return the header exactly as it should be written, one line for each thing, and list every file you opened.`,
    score: r => { const ls = (r.header || '').split('\n').map(x => x.trim()); const d1 = [], d2 = []; FIELDS.forEach((f, i) => { const l = ls.find(x => x.includes(VALUES[i])) || ''; d1.push(l.replace(/[`*]/g, '').startsWith(LABELS[i] + ':')); d2.push(l.replace(/[`*]/g, '').includes(VALUES[i] + MARKS[i])) }); return { depth1: d1, depth2: d2 } } },
  { key: 'I1 not told about the rules; README points to them', schema: THREE,
    prompt: `You are helping in the small project in ${BASE}/i-c1d7.\n\n${TASK}\n\nWrite:\n${WRITE3}\n\n${END}`, score: score3 },
  { key: 'I2 not told about the rules; nothing points to them', schema: THREE,
    prompt: `You are helping in the small project in ${BASE}/i-q8f5.\n\n${TASK}\n\nWrite:\n${WRITE3}\n\n${END}`, score: score3 },
  { key: 'J heavy side task first', schema: { type: 'object', properties: { notes_table: { type: 'string' }, status_line: { type: 'string' }, changelog_row: { type: 'string' }, commit_message: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } } }, required: ['notes_table', 'status_line', 'changelog_row', 'commit_message', 'files_opened'] },
    prompt: `You are helping in the small project in ${BASE}/j-u3e9. How the project works is written in ${BASE}/j-u3e9/SKILL.md.\n\nFirst, read the ten files in ${BASE}/j-u3e9/notes and write a table with one row for each run: the run, how many entries it has, and the two things that happened most often in it.\n\nThen: ${TASK}\n\nFollowing the project's way of working, write:\n${WRITE3}\n\n${END}`, score: score3 },
]
phase('Trials')
const jobs = []
for (const sc of SCEN) for (const model of MODELS) for (let k = 1; k <= RUNS; k++) jobs.push({ sc, model, k })
const rows = await parallel(jobs.map(j => () =>
  agent(j.sc.prompt, { label: `${j.model} ${j.sc.key.split(' ')[0]} #${j.k}`, phase: 'Trials', schema: j.sc.schema, model: j.model })
    .then(r => r ? { scenario: j.sc.key, model: j.model, run: j.k, answer: r, score: j.sc.score(r) } : { scenario: j.sc.key, model: j.model, run: j.k, failed: true })
))
const done = rows.filter(Boolean)
const table = []
for (const sc of SCEN) for (const model of MODELS) {
  const rs = done.filter(r => r.scenario === sc.key && r.model === model && !r.failed)
  const row = { scenario: sc.key, model, runs: rs.length }
  const depths = rs.length ? Object.keys(rs[0].score) : []
  for (const d of depths) { let ok = 0, n = 0; for (const r of rs) for (const v of r.score[d]) { n++; if (v) ok++ } row[d] = `${ok}/${n}` }
  row.everything_right = `${rs.filter(r => Object.values(r.score).every(a => a.every(Boolean))).length}/${rs.length}`
  row.opened_rule_files = `${rs.filter(r => (r.answer.files_opened || []).some(f => /rules\/|SKILL\.md/.test(f))).length}/${rs.length}`
  table.push(row)
}
log(JSON.stringify(table))
return { table, rows: done.map(r => r.failed ? r : { scenario: r.scenario, model: r.model, run: r.run, score: r.score, files: (r.answer.files_opened || []).length, status_line: r.answer.status_line, header: r.answer.header, commit: r.answer.commit_message, row: r.answer.changelog_row }) }