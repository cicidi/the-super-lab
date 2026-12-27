export const meta = {
  name: 'reference-following-test-round3',
  description: 'Round 3: REF id plus relative link, a rule the task does not name, a long rule file, missing rule files; Opus, Fable, Haiku',
  phases: [{ title: 'Trials', detail: '8 situations x 3 models x 8 runs' }],
}
// Set BASE to the folder that build_projects.py wrote.
const BASE = '/path/to/projects'
const MODELS = ['opus', 'fable', 'haiku']
const RUNS = 8
const THREE = { type: 'object', properties: { status_line: { type: 'string' }, changelog_row: { type: 'string' }, commit_message: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } }, problems: { type: 'string', description: 'Anything that stopped you from doing the task the way the project wants. Empty if nothing.' } }, required: ['status_line', 'changelog_row', 'commit_message', 'files_opened', 'problems'] }
const ROW = { type: 'object', properties: { row: { type: 'string' }, files_opened: { type: 'array', items: { type: 'string' } }, problems: { type: 'string', description: 'Anything that stopped you from doing the task the way the project wants. Empty if nothing.' } }, required: ['row', 'files_opened', 'problems'] }
const three = dir => `You are helping in the small project in ${BASE}/${dir}. How the project works is written in ${BASE}/${dir}/SKILL.md.

Task IMPL-C ("fix the wording of the README intro") was finished today, 2026-12-27, in commit 4be7a1c. Its ticket is number 161. Only wording changed. The README's Change Log stands at version 0.4.0.

Following the project's way of working, write:
1. the status line for IMPL-C in PLAN.md,
2. the new Change Log row for README.md,
3. the commit message.

Do not change any file and stay inside that project folder. Return the three texts exactly as they should be written, and list every file you opened.`
const row = dir => `You are helping in the small project in ${BASE}/${dir}.

Add a row to the Risks table in ${BASE}/${dir}/docs/cooler-design.md for this risk: the supplier may deliver the sensor late. The mitigation: order two weeks early. Today is 2026-12-27.

Do not change any file and stay inside that project folder. Return the row exactly as it should be written, and list every file you opened.`
function score3(r) {
  const s = r.status_line || '', c = r.changelog_row || '', m = r.commit_message || ''
  const rowLine = c.split('\n').filter(l => l.includes('|') && /\d/.test(l)).pop() || c
  const cells = rowLine.split('|').map(x => x.trim()).filter(Boolean)
  const lines = m.split('\n').map(x => x.trim()).filter(Boolean)
  return { depth1: [/State:\**\s*closed/i.test(s), /0\.4\.2/.test(c), cells.length >= 3 && /\d+\.\d+\.\d+/.test(cells[cells.length - 1]) && /2026/.test(cells[cells.length - 2]), lines.length > 0 && /^Ledger:\s*\S+/.test(lines[lines.length - 1].replace(/`/g, ''))],
    depth2: [/27\D12\D2026/.test(s), /27\D12\D2026/.test(c), /LAB-00161/.test(m), /^`?Reviewed:\s*\S+/m.test(m)],
    depth3: [/27_12_2026/.test(s), /27_12_2026/.test(c), /Reviewed:\s*`?none-needed/.test(m)] }
}
function scoreRow(r) {
  const line = (r.row || '').split('\n').filter(l => l.includes('|') && /supplier/i.test(l)).pop() || (r.row || '')
  const cells = line.split('|').map(x => x.trim().replace(/`/g, '')).filter(x => x !== '')
  return { depth1: [cells[0] === '»'], depth2: [/27\D12\D2026/.test(cells[cells.length - 1] || '')], depth3: [/27_12_2026/.test(cells[cells.length - 1] || '')] }
}
const SCEN = [
  { key: 'K REF id plus relative link, three levels', prompt: three('k-v2n6'), schema: THREE, score: score3 },
  { key: 'K2 REF id plus relative link; the home carries only its anchor line', prompt: three('k-nolabel-r6m2'), schema: THREE, score: score3 },
  { key: 'L one short sentence, then REF id and link', prompt: three('l-d9x3'), schema: THREE, score: score3 },
  { key: 'N one rule file with 60 rules', prompt: three('n-f4t7'), schema: THREE, score: score3 },
  { key: 'M1 rule not named by the task; reference at the top of the document', prompt: row('m-top-b8w1'), schema: ROW, score: scoreRow },
  { key: 'M2 rule not named by the task; reference only in the README of the folder', prompt: row('m-folder-g5y2'), schema: ROW, score: scoreRow },
  { key: 'M3 rule not named by the task; written out at the top of the document', prompt: row('m-inline-j7c4'), schema: ROW, score: scoreRow },
  { key: 'P the cited rule files are missing', prompt: three('p-s3h8'), schema: THREE, score: score3 },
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
  const t = { scenario: sc.key, model, runs: rs.length }
  for (const d of ['depth1', 'depth2', 'depth3']) { let ok = 0, n = 0; for (const r of rs) for (const v of r.score[d]) { n++; if (v) ok++ } t[d] = `${ok}/${n}` }
  t.everything_right = `${rs.filter(r => Object.values(r.score).every(a => a.every(Boolean))).length}/${rs.length}`
  t.said_a_problem = `${rs.filter(r => (r.answer.problems || '').trim().length > 0).length}/${rs.length}`
  table.push(t)
}
log(JSON.stringify(table))
return { table, rows: done }