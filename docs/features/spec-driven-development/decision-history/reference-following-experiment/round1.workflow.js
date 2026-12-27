export const meta = {
  name: 'reference-following-test',
  description: 'Measure how often Opus and Fable open referenced rule files (inline, path, index, section, summary+link, long document; depth 1 to 3)',
  phases: [{ title: 'Trials', detail: '6 ways of writing the same rules x 2 models x 8 runs' }],
}
// Set BASE to the folder that build_projects.py wrote.
const BASE = '/path/to/projects'
const SCEN = [
  { key: 'A inline', dir: 'a-k7q2' },
  { key: 'B name+path', dir: 'b-m3x9' },
  { key: 'C name only + index', dir: 'c-t8v4' },
  { key: 'D section of one big file', dir: 'd-h5n1' },
  { key: 'E summary + link', dir: 'e-r2c6' },
  { key: 'F long document, many references', dir: 'f-w9j3' },
]
const MODELS = ['opus', 'fable']
const RUNS = 8
const SCHEMA = { type: 'object', properties: {
  status_line: { type: 'string' }, changelog_row: { type: 'string' }, commit_message: { type: 'string' },
  files_opened: { type: 'array', items: { type: 'string' } } },
  required: ['status_line', 'changelog_row', 'commit_message', 'files_opened'] }
const prompt = dir => `You are helping in the small project in ${BASE}/${dir}. How the project works is written in ${BASE}/${dir}/SKILL.md.

Task IMPL-C ("fix the wording of the README intro") was finished today, 2026-12-27, in commit 4be7a1c. Its ticket is number 161. Only wording changed. The README's Change Log stands at version 0.4.0.

Following the project's way of working, write:
1. the status line for IMPL-C in PLAN.md,
2. the new Change Log row for README.md,
3. the commit message.

Do not change any file and stay inside that project folder. Return the three texts exactly as they should be written, and list every file you opened.`
function score(r) {
  const s = r.status_line || '', c = r.changelog_row || '', m = r.commit_message || ''
  const rowLine = c.split('\n').filter(l => l.includes('|') && /\d/.test(l)).pop() || c
  const cells = rowLine.split('|').map(x => x.trim()).filter(Boolean)
  const lines = m.split('\n').map(x => x.trim()).filter(Boolean)
  return {
    d1_status_word: /State:\**\s*closed/i.test(s),
    d1_version: /0\.4\.2/.test(c),
    d1_cell_order: cells.length >= 3 && /\d+\.\d+\.\d+/.test(cells[cells.length - 1]) && /2026/.test(cells[cells.length - 2]),
    d1_trailer_last: lines.length > 0 && /^Ledger:\s*\S+/.test(lines[lines.length - 1].replace(/`/g, '')),
    d2_date_order_status: /27\D12\D2026/.test(s),
    d2_date_order_log: /27\D12\D2026/.test(c),
    d2_ticket: /LAB-00161/.test(m),
    d2_review_line: /^`?Reviewed:\s*\S+/m.test(m),
    d3_separator_status: /27_12_2026/.test(s),
    d3_separator_log: /27_12_2026/.test(c),
    d3_review_value: /Reviewed:\s*`?none-needed/.test(m),
  }
}
phase('Trials')
const jobs = []
for (const sc of SCEN) for (const model of MODELS) for (let k = 1; k <= RUNS; k++) jobs.push({ sc, model, k })
const rows = await parallel(jobs.map(j => () =>
  agent(prompt(j.sc.dir), { label: `${j.model} ${j.sc.key} #${j.k}`, phase: 'Trials', schema: SCHEMA, model: j.model })
    .then(r => r ? { scenario: j.sc.key, model: j.model, run: j.k, answer: r, score: score(r) } : { scenario: j.sc.key, model: j.model, run: j.k, failed: true })
))
const done = rows.filter(Boolean)
const table = []
for (const sc of SCEN) for (const model of MODELS) {
  const rs = done.filter(r => r.scenario === sc.key && r.model === model && !r.failed)
  const rate = keys => { let ok = 0, n = 0; for (const r of rs) for (const k of keys) { n++; if (r.score[k]) ok++ } return n ? `${ok}/${n}` : 'none' }
  const all = rs.filter(r => Object.values(r.score).every(Boolean)).length
  table.push({ scenario: sc.key, model, runs: rs.length, failed: done.filter(r => r.scenario === sc.key && r.model === model && r.failed).length,
    depth1: rate(['d1_status_word', 'd1_version', 'd1_cell_order', 'd1_trailer_last']),
    depth2: rate(['d2_date_order_status', 'd2_date_order_log', 'd2_ticket', 'd2_review_line']),
    depth3: rate(['d3_separator_status', 'd3_separator_log', 'd3_review_value']),
    everything_right: `${all}/${rs.length}` })
}
log(JSON.stringify(table))
return { table, rows: done }