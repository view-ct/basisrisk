// run: node --test src/bench/bench.test.ts  (checks this copy against results/web_bench_cases.json, written by code/web_bench_cases.py from the Python command)
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import * as game from './game.ts'
import {besideAnswer, command, firstCaution, isTemplate, nextLines, headline, lossToCorrect, isYieldHeader, labelled, ranked, readLevels, signal, preset, spread, triesAfter, URGENT, table, template, verdict, versionOf, DAILY, HEADS, MONTHLY, type Data} from './page.ts'
import {compare, second, secondChance, type Compared} from './drift.ts'
import {known, readIndex, readLoss, readYields, type Series} from './read.ts'
import {afterTries, cautions, chance, chanceOfTries, exact, fixedPayment, type Chance} from './score.ts'
import {sentences, tell, text} from './text.ts'
import {en, Refused, say} from './words.ts'
import {count, story, text as told} from '../field/story.ts'
const {cases, files} = JSON.parse(readFileSync(new URL('../../../results/web_bench_cases.json', import.meta.url), 'utf8'))
const bytes = (t: string) => new TextEncoder().encode(t), attempt = <T>(f: () => T): T | string => { try { return f() } catch (e) { if (e instanceof Refused) return e.message; throw e } }
const near = (a: number | null, b: number | null, what: string) => a === null || b === null ? assert.equal(a, b, what) : assert.ok(Math.abs(a - b) <= 1e-9, `${what}: ${a} here, ${b} in Python`)
const each = (a: number[], b: number[], what: string) => { assert.equal(a.length, b.length, what); a.forEach((v, i) => near(v, b[i], `${what} ${i}`)) }
const judge = (c: any) => { const y = c.loss.startsWith('year,yield') ? readYields(bytes(c.loss), 'l.csv') : null; return exact(readIndex(bytes(c.index), 'i.csv'), y ? y.loss : readLoss(bytes(c.loss), 'l.csv'), c.bad, c.own, y) }
const scored = cases.filter((c: any) => !c.error && !c.crash), SEEDS = 20

test('there are enough cases, and each has a result or a sentence', () => { assert.ok(scored.length >= 40, `${scored.length}`); assert.ok(files.length >= 100, `${files.length}`); assert.deepEqual(cases.filter((c: any) => c.crash).map((c: any) => c.name), []) })
test('every caution and note occurs in at least one case', () => {
  const lines: string[] = scored.flatMap((c: any) => c.said.flat()), sentences = Object.entries(en), from = sentences.findIndex(([id]) => id === 'notJudged'); assert.ok(from > 0)
  for (const [id, words] of sentences.slice(from)) { const like = new RegExp(`^${words.split(/(\{\w+\})/).map(w => ['{top}', '{own}'].includes(w) ? '(about \\d+%|less than 1%)' : w.startsWith('{') ? '\\S+' : w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('')}$`); assert.ok(lines.some(l => like.test(l)), id) }
})
for (const c of cases.filter((c: any) => c.error || c.crash)) test(`refused: ${c.name}`, () => assert.equal(attempt(() => judge(c)), c.error ?? say({id: 'tooLarge', values: {}})))
test('files: the same are accepted, with the same values, and the same refused, with the same sentence', () => {
  const plain = (s: Series | string) => typeof s === 'string' ? s : [...s].map(([y, v]) => [y, Number.isNaN(v) ? null : v + 0]), wanted = (w: any) => typeof w === 'string' ? w : w.map(([y, v]: any) => [y, v === null ? null : v + 0])
  for (const f of files) { const b = 'text' in f ? bytes(f.text) : Buffer.from(f.base64, 'base64'); for (const [read, w] of [[readIndex, f.as_index], [readLoss, f.as_loss]] as const) assert.deepEqual(plain(attempt(() => read(b, 'file.csv'))), wanted(w), JSON.stringify(f.text ?? f.base64).slice(0, 200)) }
})

// Random parts. Python was run with 20 seeds, so it shows how much a figure moves by chance alone. One run here must lie within 5 standard deviations of
// Python's mean, and the mean of 20 runs here within 5 standard errors: a copy that is off by a little fails the second even if it passes the first.
const figures = [['low', 'low'], ['high', 'high'], ['randomMean', 'random_mean'], ['random95', 'random_95'], ['randomP', 'random_p']] as const
const mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length, variance = (v: number[]) => { const m = mean(v); return v.reduce((a, b) => a + (b - m) ** 2, 0) / (v.length - 1) }
let outside = 0, compared = 0
for (const c of scored) test(c.name, () => {
  const e = judge(c)
  assert.deepEqual(e.years, c.years); each(e.pay, c.payments, 'payment'); each(e.ceiling, c.ceiling, 'ceiling'); assert.deepEqual(e.years.filter((_, i) => e.worst[i]), c.worst)
  near(e.rib, c.rib, 'score'); near(e.perfect, c.perfect, 'score of the loss itself'); near(e.premium, c.premium, 'premium'); near(e.chanceHits, c.chance_hits, 'hits by chance'); near(e.moneyOutside, c.money_outside, 'money outside')
  assert.deepEqual([e.paid, e.hits, e.worstCount], [c.paid, c.hits, c.worst.length]); assert.deepEqual([e.noIndex, e.noLoss].map(y => y.join(', ') || 'none'), c.dropped)
  if (c.levels) { const [a, b] = [0, 1].map(k => e.levels.map(l => l[k])); each([Math.min(...a), Math.max(...a), Math.min(...b), Math.max(...b)], c.levels.slice(0, 4), 'payment levels'); assert.equal(e.equalLevels, c.levels[4]) } else assert.deepEqual([e.levels[0], c.levels], [c.own, null])
  const runs: Chance[] = Array.from({length: SEEDS}, (_, k) => chance(e, c.tries, k + 1)); assert.deepEqual(chance(e, c.tries), runs[0], 'the same seed gives the same figures')
  const said = runs.map(r => { const s = cautions(e, r, c.tries, c.country); return [...s.cautions, ...s.real, ...s.notes].map(x => say(x)) })
  for (const s of said) assert.ok(c.said.some((w: string[]) => JSON.stringify(w) === JSON.stringify(s)), `cautions here:\n${s.join('\n')}\nin Python:\n${c.said.map((w: string[]) => w.join('\n')).join('\n--\n')}`)
  for (const [here, there] of figures) {
    const p: (number | null)[] = c.random[there], j = runs.map(r => r[here])
    // Near the limit of 1% that cannot be scored, chance decides whether there is a figure at all, in Python too. Then it must be missing about as often here (within 3 standard errors), and where it exists it is compared like the others
    const [np, nj] = [p, j].map(v => v.filter(x => x === null).length), share = (np + nj) / (p.length + SEEDS), words = `${here}: not worked out in ${np} of ${p.length} Python runs and ${nj} of ${SEEDS} here`
    if (np === 0 || np === p.length) assert.equal(nj / SEEDS, np / p.length, words); else assert.ok(Math.abs(np / p.length - nj / SEEDS) <= 3 * Math.sqrt(share * (1 - share) * (1 / p.length + 1 / SEEDS)), words)
    if (np === p.length) continue
    const P = p.filter(v => v !== null), J = j.filter(v => v !== null), sd = Math.sqrt(variance(P)), gap = Math.abs(J[0] - mean(P)), gaps = Math.abs(mean(J) - mean(P)), error = Math.sqrt(variance(P) / P.length + variance(J) / J.length)
    assert.ok(gap <= 5 * sd + 1e-9, `${here}: ${J[0]} here, Python ${mean(P)} with standard deviation ${sd}`); assert.ok(gaps <= 5 * error + 1e-9, `${here}: mean ${mean(J)} here, ${mean(P)} in Python, standard error ${error}`)
    compared++; if (J[0] < Math.min(...P) - 1e-9 || J[0] > Math.max(...P) + 1e-9) outside++
  }
})
test('one run here falls outside the range of 20 Python runs about as often as a 21st Python run would (2 in 21)', t => { t.diagnostic(`${outside} of ${compared} figures outside`); assert.ok(outside / compared < .2, `${outside} of ${compared}`) })

const page: Data = JSON.parse(readFileSync(new URL('../../../results/web_bench_page.json', import.meta.url), 'utf8'))
test('page: files to fill in are read as they are, and known again unchanged', () => {
  for (const k of ['rain', 'heat', 'green', 'river', 'other', 'loss'] as const) {
    const t = template(page, k), v = k === 'loss' ? readLoss(bytes(t), 'f') : readIndex(bytes(t), 'f')
    assert.ok(t.startsWith('\ufeffyear,') && t.endsWith('\r\n')); assert.deepEqual([...v.keys()], Array.from({length: 30}, (_, i) => 1995 + i)); assert.deepEqual([...v.values()], page.templates[k])
    assert.ok(isTemplate(page, v, k === 'loss')); v.set(2000, 1); assert.ok(!isTemplate(page, v, k === 'loss'))
  }
})
test('page: the verdict is never stronger than the cautions', () => {
  for (const c of scored) { const e = judge(c), s = cautions(e, chance(e, c.tries > 1 ? 1 : c.tries), c.tries, c.country).cautions, ids = s.map(x => x.id), v = verdict(s)
    if (v === 'better') assert.ok(!ids.some(i => ['notBetter', 'worse', 'likeRandom', 'likeRandomTries', 'trend', 'noRandom'].includes(i)), c.name)
    if (ids.includes('likeYields')) assert.equal(v, 'yields'); else if (ids.includes('worse')) assert.equal(v, 'worse'); assert.equal(v === 'yields', ids.includes('likeYields')); assert.ok(v !== 'trend' || ids.includes('trend')) }
  for (const l of ['en', 'th'] as const) assert.ok(!/really good|ดีจริง/.test(Object.values(text[l].verdict).join()))
})
test('page: both languages have the same texts, and the same figures in each sentence of the command', () => {
  const shape = (o: any): any => typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, shape(v)])) : typeof o; assert.deepEqual(shape(text.th), shape(text.en))
  const names = (s: string) => [...new Set(s.match(/\{\w+\}/g))].sort()
  for (const [id, s] of Object.entries(en)) for (const l of ['en', 'th'] as const) { const here = sentences[l][id as keyof typeof en]; assert.deepEqual(names(here), names(s), `${l} ${id}`); assert.ok(l === 'en' || /[ก-๙]/.test(here)) }
  assert.equal(tell({id: 'shortRecord', values: {years: 12}}, 'en'), 'Only 12 years; with fewer than 30 the result is very uncertain.')
})
test('page: what the texts say about files and test cases is true', () => {
  assert.ok(scored.length > 50, 'the page says more than 50 test cases')
  const said = (f: () => unknown) => { try { f() } catch (e) { if (e instanceof Refused) return e.sentence.id } }
  const rows = (cell: string) => `year,value\n2001,${cell}\n`
  assert.equal(said(() => readIndex(bytes('Date,Rainfall (mm)\n01/07/2001,3\n'), 'f')), 'header'); assert.equal(said(() => readIndex(bytes(rows('1,234.5')), 'f')), 'columns'); assert.equal(said(() => readIndex(bytes('year;value\n2001;12,5\n'), 'f')), 'number')
  assert.equal(said(() => readIndex(bytes('year,value\n01/07/2001,3\n'), 'f')), 'badYear'); assert.equal(said(() => readIndex(new Uint8Array([80, 75, 3, 4, 0, 255]), 'f')), 'notText')
  for (const l of ['en', 'th'] as const) { for (const id of ['header', 'columns', 'number', 'badYear', 'notText'] as const) assert.ok(text[l].hint[id]); assert.ok(!/both floors|python/i.test(Object.values(sentences[l]).join()), 'words of the command line') }
})
test('field: the story shows the figures of the example, and each of the four outcomes', () => {
  const e = exact(readIndex(bytes(page.example.index), ''), readLoss(bytes(page.example.loss), ''), 'low'), s = story(page.example), n = (['right', 'wrong', 'missed', 'none'] as const).map(o => count(s, o))
  assert.deepEqual(s.map(y => [y.year, y.rain, y.loss, y.pay]), e.years.map((y, i) => [y, e.x[i], e.loss[i], e.pay[i]])); assert.ok(n.every(k => k > 0)); assert.deepEqual([n[0], n[0] + n[1], n[0] + n[2], n[0] + n[1] + n[2] + n[3]], [e.hits, e.paid, e.worstCount, e.years.length])
  for (const y of s) { const i = e.years.indexOf(y.year); assert.equal(y.outcome === 'right' || y.outcome === 'wrong', e.pay[i] > 0); assert.equal(y.outcome === 'right' || y.outcome === 'missed', e.worst[i]) }
  const total = s.reduce((a, y) => a + y.seconds, 0); assert.ok(total > 40 && total <= 65, `one minute, not ${total} seconds`); assert.deepEqual(Object.keys(told.th), Object.keys(told.en))
})
test('page: the command to copy is safe to paste, and the saved table holds every year', () => {
  const place = page.countries.find(p => p.region === 'Mato Grosso' && p.crop === 'rice')!
  assert.equal(command('my rain.csv', 'low', place, 3, page.files), 'python -m basisrisk test "my rain.csv" --bad low --loss countries/brazil/data/brazil_loss.csv --region "Mato Grosso" --crop rice --tries 3')
  for (const bad of ['$(x).csv', '`x`.csv', 'a"b.csv', '-x.csv', '%PATH%.csv', 'a\nb.csv']) assert.ok(command(bad, 'high', bad, 1, page.files).includes('test my_index.csv --bad high --loss my_loss.csv '), bad)
  const c = scored[0], lines = table(judge(c)).trim().split('\n'); assert.equal(lines[0], 'year,index,loss_percent,payment_percent,worst'); assert.equal(lines.length, c.years.length + 1); assert.deepEqual([preset.rain, preset.heat, preset.green, preset.river, preset.other], ['low', 'high', 'low', '', ''])
})

// The page as a visitor first sees it, drawn without a browser: buttons, links' addresses, closed answers and the labels of the chart are left out, then the words are counted (web/PLAN.md, T2e)
const {createServer} = await import('vite'), {createElement} = await import('react'), {renderToStaticMarkup} = await import('react-dom/server'), {fileURLToPath} = await import('node:url')
const at = (p: string) => fileURLToPath(new URL(p, import.meta.url)), server = await createServer({configFile: false, logLevel: 'error', root: at('../..'), resolve: {alias: {'@': at('..')}}, server: {middlewareMode: true, ws: false, watch: null}, optimizeDeps: {noDiscovery: true}, appType: 'custom'})
const {Home} = await server.ssrLoadModule('/src/bench/Home.tsx'), {Example} = await server.ssrLoadModule('/src/bench/Example.tsx'), {Cautions, First, Result, Twice} = await server.ssrLoadModule('/src/bench/Result.tsx'); await server.close()
const seen = (html: string) => html.replace(/<figure[\s\S]*?<\/figure>/g, ' ').replace(/<button[\s\S]*?<\/button>/g, ' ').replace(/<details[\s\S]*?(<summary[\s\S]*?<\/summary>)[\s\S]*?<\/details>/g, '$1').replace(/<svg[\s\S]*?<\/svg>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&[#\w]+;/g, '').trim().split(/\s+/).filter(w => /[\p{L}\p{N}]/u.test(w))
const none = () => {}
const notices = [text.en.withExample, `${text.en.exampleIndex} ${text.en.fillLosses}`, `${text.en.fillIndex} ${text.en.exampleLoss}`, `${text.en.fillIndex} ${text.en.fillLosses}`, ...Object.values(text.en.lacks).map(l => `${text.en.exampleIndex} ${l}`), text.en.raised(12), `${text.en.exampleIndex} ${text.en.raised(12)}`, `${text.en.withExample} ${text.en.raised(12)}`, `${text.en.yields.about} ${text.en.raised(12)}`, `${text.en.exampleIndex} ${text.en.yields.about}`]
/** With the notice on a region whose record tests little, after the versions were counted up. */
const longest = [...notices, ...Object.values(text.en.lacks).map(l => `${l} ${text.en.raised(12)}`)]
test('page: at most 60 words on opening, 60 on the example and 90 in the first layer of a result, whatever the case', () => {
  for (const [part, least] of [[createElement(Home, {t: text.en}), 20], [createElement(Example, {t: text.en}), 20]] as const) { const w = seen(renderToStaticMarkup(part)); assert.ok(w.length >= least && w.length <= 60, `${w.length}: ${w.join(' ')}`) }
  let most = 0
  for (const c of scored) { const e = judge(c), said = cautions(e, chance(e, 1), c.tries, c.country); for (const about of notices) { const w = seen(renderToStaticMarkup(createElement(First, {e, said, v: verdict(said.cautions), t: text.en, name: 'n', unit: '', about, waiting: '', onAll: none}))); most = Math.max(most, w.length); assert.ok(w.length > 15 && w.length <= 90, `${c.name}: ${w.length}: ${w.join(' ')}`) } }
  assert.ok(most > 40)
})
test('page: a caution that changes the meaning of an answer stands beside it, short, in both languages', () => {
  const only = ['worse', 'notBetter', 'likeRandom', 'likeRandomTries', 'aboveTrend', 'realPremium', 'realPremiumBoth']   // these say the same as the answer itself; the last two stand under the score
  for (const c of scored) { const e = judge(c), s = cautions(e, chance(e, 1), c.tries, c.country).cautions, first = firstCaution(s)
    for (const x of s) assert.ok(only.includes(x.id) || (URGENT as readonly string[]).includes(x.id), x.id)
    if (verdict(s) === 'better') assert.ok(first, c.name); if (s.some(x => x.id === 'likeYields')) assert.equal(first!.id, 'likeYields')
    if (first) for (const l of ['en', 'th'] as const) { const words = say(first, text[l].short as typeof en); assert.ok(renderToStaticMarkup(createElement(First, {e, said: {cautions: s, notes: []}, v: verdict(s), t: text[l], name: 'n', unit: '', about: '', waiting: '', onAll: none})).includes(words.replace(/&/g, '&amp;')), words); assert.ok(!/undefined|\{/.test(words) && words.length <= 110, words) } }
  for (const id of URGENT) for (const l of ['en', 'th'] as const) assert.ok(text[l].short[id], id)
})
test('page: no letters under 14 px', () => { for (const f of ['Bench', 'Home', 'Example', 'Guide', 'Result', 'charts', 'ui']) assert.ok(!/text-xs|text-\[(\d|1[0-3])(\.\d+)?px\]|size="xs"/.test(readFileSync(new URL(`./${f}.tsx`, import.meta.url), 'utf8')), f) })
test('page: the short form in which the build writes the data holds the same data', async () => {
  const {default: config} = await import('../../vite.bench.config.ts'), id = at('../../../results/web_bench_page.json'), short = (config as any).plugins[0].load(id).code
  const got = await import(`data:text/javascript,${encodeURIComponent(short)}`); assert.deepEqual(got.default, page); assert.deepEqual(got.example, page.example); assert.ok(short.length < JSON.stringify(page).length * .7)
})
test('page: a file of yields is told so, and never judged better or worse', () => {
  const refused = (f: () => unknown) => { try { f() } catch (e) { if (e instanceof Refused) return e.sentence } throw new Error('accepted') }, with_ = (h: string) => bytes(`${h}\n2001,3.1\n`)
  for (const h of ['year,yield', 'Year,Yield (t/ha)', 'year,yields', 'ปี,ผลผลิต']) for (const read of [readLoss, readIndex]) assert.ok(isYieldHeader(refused(() => read(with_(h), 'f'))), h)
  for (const h of ['year,amount', 'year,shield', 'date,rain']) assert.ok(!isYieldHeader(refused(() => readLoss(with_(h), 'f'))), h)
  for (const l of ['en', 'th'] as const) assert.ok(!/year,loss|header|หัวตาราง/.test(text[l].yieldTitle + text[l].yieldFile), 'no new header is advised')
  // The planner's case: whatever the score, losses that may be yields give no judgement
  const say_ = (id: string) => ({id, values: {}}) as Parameters<typeof verdict>[0][number]; for (const other of ['worse', 'above', 'aboveTrend', 'likeRandom']) assert.equal(verdict([say_('likeYields'), say_(other)]), 'yields')
})
test('page: one hit reads well, and labels of years do not meet where a year is missing', () => {
  assert.equal(text.en.hits(1, 7, '1.5', 9), 'It paid in 9 years, and 1 of the 7 worst years got a payment. Paying in random years would reach about 1.5.')
  assert.ok(!/\b1 (of them were|years)\b/.test(text.en.hits(1, 7, '1.5', 1)))
  assert.deepEqual([...labelled([1998, 1999, 2000, 2002, 2003, 2004], 2, 2)], [1998, 2000, 2004]); assert.deepEqual([...labelled([1998, 1999, 2000, 2001, 2002], 2, 2)], [1998, 2000, 2002])
})
test('page: the Thai texts speak of any crop, not of rice farmers', () => { const all = JSON.stringify(text.th, (_, v) => typeof v === 'function' ? v.toString() : v) + JSON.stringify(sentences.th); assert.ok(!/ชาวนา|นาข้าว|ไร่นา|ข้าว/.test(all)) })
test('page: the losses of Brazil that can test an index come first, worked out again from the source file', () => {
  const [head, ...rows] = readFileSync(new URL(`../../../${page.files.Brazil}`, import.meta.url), 'utf8').trim().split(/\r?\n/).map(l => l.split(',')), col = (n: string) => head.indexOf(n), series = new Map<string, {area: number[], bad: number}>()
  for (const r of rows) { assert.equal(r.length, head.length); if (r[col('loss_percent')] === '') continue; const k = `${r[col('region')]}, ${r[col('crop')]}`, s = series.get(k) ?? {area: [], bad: 0}; series.set(k, s); s.area.push(+r[col('planted')]); if (+r[col('loss_percent')] >= 10) s.bad++ }
  const median = (v: number[]) => { const s = [...v].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2 }, passes = (s: {area: number[], bad: number}) => s.area.length >= 35 && s.bad >= 5 && median(s.area) >= 50_000
  const {good, rest} = ranked(page.countries, 'Brazil'), name = (p: {region: string, crop: string}) => `${p.region}, ${p.crop}`, here = page.countries.filter(p => p.country === 'Brazil').map(name)
  assert.equal(good.length, 10); assert.deepEqual(good.map(name).sort(), here.filter(k => passes(series.get(k)!)).sort()); assert.equal(good.length + rest.length, here.length)
  for (const p of [...good, ...rest]) { const s = signal(p), f = series.get(name(p))!; assert.deepEqual([s.n, s.bad], [f.area.length, f.bad]); assert.ok(Math.abs(s.area - median(f.area)) <= .5); for (const l of ['en', 'th'] as const) assert.ok(text[l].figures(s).includes(String(s.bad)) && (!s.lacks || text[l].lacks[s.lacks])) }
  const sudan = ranked(page.countries, 'Sudan'); assert.equal(sudan.rest.length, 0); assert.equal(sudan.good.length, page.countries.filter(p => p.country === 'Sudan').length)
})
test('page: it says what the score 1 is, how much of the crop is covered, and how much the choice behind it matters', () => {
  // the two figures of the last layer: the typical move of a score in results/ceiling_choice.txt, risk aversion 2, when the contract scoring 1 starts at the worst 30% or 10%
  const rows = readFileSync(new URL('../../../results/ceiling_choice.txt', import.meta.url), 'utf8').split('\nB.')[0].split('\n').map(l => l.trim().split(/\s+/)).filter(r => /^\d\.\d$/.test(r[0]) && (r[1] === '70th' || r[1] === '90th') && r[2] === '2'), moved = rows.map(r => +r[5])
  assert.equal(rows.length, 8); const range = [Math.min(...moved), Math.max(...moved)].map(v => v.toFixed(2)); for (const l of ['en', 'th'] as const) assert.deepEqual(text[l].levels.match(/\d\.\d\d/g), range, l)
  for (const l of ['en', 'th'] as const) { assert.ok(/20%/.test(text[l].true1) && /20%/.test(text[l].scoreHelp), l); assert.ok(!/pays on the true loss|จ่ายตามความเสียหายจริง/.test(JSON.stringify(text[l]))) }
  let covers = 0
  for (const c of scored) { const e = judge(c), {notes} = cautions(e, chance(e, 1), c.tries, c.country), cover = notes.find(n => n.id === 'cover'); assert.ok(notes.some(n => n.id === 'risk')); assert.equal(!!cover, c.paid > 0, c.name)
    if (cover) { covers++; assert.ok(Math.abs(+cover.values.cover - 100 * mean(c.ceiling) / mean(c.payments)) <= .05 + 1e-9, c.name) } }
  assert.ok(covers > 40)
  assert.ok(/insurance pays enough/.test(sentences.en.cover))
})
test('page: own payment levels are read, checked and carried into the command', () => {
  assert.deepEqual(readLevels('100', ' 60.5 ', 'low'), {own: [100, 60.5]}); assert.deepEqual(readLevels('-2', '.5', 'high'), {own: [-2, .5]}); assert.deepEqual(readLevels('7', '7', 'low'), {own: [7, 7]})
  assert.deepEqual(readLevels('', '60', 'low'), {wrong: 'empty'}); for (const bad of ['12,5', '100 mm', '1e3x', 'Infinity', '1_0', '๑๒']) assert.deepEqual(readLevels(bad, '1', 'low'), {wrong: 'number'}, bad)
  assert.deepEqual([readLevels('60', '100', 'low'), readLevels('100', '60', 'high')], [{wrong: 'order'}, {wrong: 'order'}])
  assert.deepEqual([90, 100, 80, 60, 50].map(v => fixedPayment(v, 'low', [100, 60])), [.25, 0, .5, 1, 1]); assert.deepEqual([6, 7, 8].map(v => fixedPayment(v, 'high', [7, 7])), [0, 1, 1]); assert.deepEqual([6, 7, 8].map(v => fixedPayment(v, 'low', [7, 7])), [1, 1, 0])
  assert.ok(command('a.csv', 'low', 'b.csv', 2, page.files, [-1.5, -3]).endsWith('--tries 2 --start=-1.5 --full=-3')); assert.ok(!command('a.csv', 'low', 'b.csv', 2, page.files).includes('--start'))
})
test('page: levels changed after a result count as one more version, levels already seen do not', () => {
  const seen = new Set<string>(); assert.equal(triesAfter(1, [100, 60], seen), 1); seen.add(String(null)); assert.equal(triesAfter(1, null, seen), 1); assert.equal(triesAfter(1, [100, 60], seen), 2)
  seen.add(String([100, 60])); assert.equal(triesAfter(2, [100, 60], seen), 2); assert.equal(triesAfter(2, null, seen), 2); assert.equal(triesAfter(2, [100, 50], seen), 3); assert.equal(triesAfter(1e6, [1, 0], seen), 1e6)
  for (const l of ['en', 'th'] as const) assert.ok(text[l].raised(3).includes('3'))
})
test('page: with own levels it stands beside the score what the insurance really pays, in both languages', async () => {
  const own = scored.filter((c: any) => c.own); assert.ok(own.length >= 9)
  for (const c of scored) { const e = judge(c), {real, cautions: s} = cautions(e, chance(e, 1), c.tries, c.country); assert.equal(real.length, c.own ? 2 + c.worst.length : 0, c.name)
    for (const x of real) for (const l of ['en', 'th'] as const) assert.ok(!/\{|--|undefined/.test(tell(x, l)))
    if (c.own) assert.ok(!s.some(x => ['neverPays', 'above', 'aboveNotJudged'].includes(x.id))) }
  const source = readFileSync(new URL('./Result.tsx', import.meta.url), 'utf8'); assert.ok(source.indexOf('said.real[0]') < source.indexOf('id="layer3"'), 'in the second layer')
  const e = judge(scored[0]), [[a, b], [c, d]] = spread(e.levels); assert.ok(a <= b && c <= d && d <= b)
})
test('page: costs and profit are named wherever the score could be read as "worth buying", in both languages', () => {
  const draw = (c: any, l: 'en' | 'th') => { const e = judge(c), said = cautions(e, chance(e, 1), c.tries, c.country), v = verdict(said.cautions); return {e, said, v, html: renderToStaticMarkup(createElement(First, {e, said, v, t: text[l], name: 'n', unit: '', about: '', waiting: '', onAll: none}))} }
  let better = 0
  for (const c of scored) for (const l of ['en', 'th'] as const) {
    const {e, said, v, html} = draw(c, l); assert.equal(html.includes(text[l].costs), v === 'better', c.name); if (v === 'better') better++
    const line = said.cautions.filter(s => s.id.startsWith('realPremium')); assert.equal(line.length, 1); assert.equal(line[0].id === 'realPremiumBoth', e.room !== null); if (e.rib <= 0) assert.equal(e.room, null, c.name)
    const words = tell(line[0], l); assert.ok(!/[{]|undefined/.test(words)); if (l === 'th') assert.ok(!/about|less than/.test(words), words)
  }
  assert.ok(better > 4)
  for (const l of ['en', 'th'] as const) { assert.ok(/costs or profit|ค่าใช้จ่ายและกำไร/.test(text[l].scoreHelp.split('\n')[0])); assert.ok(!/with other years|ถ้าเป็นปีอื่น/.test(text[l].interval)); assert.ok(/by lot|จับสลาก/.test(text[l].interval)); assert.ok(/even a useful number|แม้แต่ตัวเลขที่มีประโยชน์/.test(text[l].nextText.luck)); assert.ok(/shows a range|แสดงช่วง/.test(text[l].commandHelp)) }
  const source = readFileSync(new URL('./Result.tsx', import.meta.url), 'utf8'); assert.ok(source.indexOf('tell(premium, lang)') > source.indexOf('id="layer2"') && source.indexOf('tell(premium, lang)') < source.indexOf('t.scoreHelp'), 'directly under the score')
})
test('example: the fields count as the test does, and no line gets every bad year right without paying in a good one', () => {
  const lines = Array.from({length: (game.MAX - game.MIN) / game.STEP + 1}, (_, i) => game.MIN + i * game.STEP); assert.ok(game.RAIN.length === 12 && game.BAD.length === 4 && lines.includes(game.START))
  const outcomes = lines.map(line => { const m = game.marks(line), n = game.RAIN.filter(mm => mm < line).length, count = (k: string) => m.filter(x => x === k).length, s = game.score(line)
    assert.equal(count('right') + count('wrong'), n); assert.equal(count('right') + count('missed'), 4); assert.equal(s.right, count('right')); assert.equal(s.right, game.BAD.filter(k => game.RAIN[k] < line).length); assert.ok(Math.abs(s.luck - n * 4 / 12) < 1e-12)
    assert.ok(s.right < 4 || count('wrong') > 0, `${line} gets all four right and pays in no good year`); return s })
  assert.deepEqual(outcomes[lines.indexOf(120)], {right: 2, bad: 4, luck: 1}); assert.ok(outcomes.some(s => s.right === 4) && outcomes.some(s => s.right === 0))
  // the same rule for luck as in the test itself: the figure beside every scored case is paid years x bad years / years
  for (const c of scored) { const e = judge(c); assert.ok(Math.abs(e.chanceHits - e.paid * e.worstCount / e.years.length) < 1e-12, c.name) }
})
test('example: each of the twelve fields has a text, the slider a name, and the picture asks for no other file', () => {
  for (const lang of ['en', 'th'] as const) { const t = text[lang], h = renderToStaticMarkup(createElement(Example, {t}))
    game.RAIN.forEach((mm, k) => assert.ok(h.includes(`aria-label="${t.game.field(k + 1, mm, mm < game.START, null)}"`), `${lang} ${k}`)); assert.ok(h.includes(t.game.line) && h.includes(t.game.task) && h.includes('role="status"')) 
    const said = t.game.result(2, 4, '1'); for (const n of ['2', '4', '1']) assert.ok(said.includes(n)); assert.ok(t.game.tried(3).includes('3')) }
  assert.match(text.en.game.task + text.en.game.after, /made-up[\s\S]*made up/); assert.ok(text.th.game.task.includes('สมมติ') && text.th.game.after.includes('สมมติ'))
})
test('page: where the method comes from is told with the figures of METHOD.md, and with its limits, in both languages', () => {
  const figures = (t: string) => t.match(/\d+(?:[.,]\d+)*/g) ?? [], found: string[][] = []
  for (const [lang, file, q, unchecked] of [['en', 'METHOD.md', 'Where does the method come from?', 'No independent expert has checked the method.'], ['th', 'METHOD_TH.md', 'วิธีคำนวณนี้มาจากไหน', 'ยังไม่มีผู้เชี่ยวชาญอิสระตรวจ']] as const) {
    const answer = text[lang].questions.find(([x]) => x === q)![1], source = readFileSync(new URL(`../../../${file}`, import.meta.url), 'utf8'), known = new Set(figures(source))
    for (const n of figures(answer)) assert.ok(known.has(n), `${lang}: ${n} is not in ${file}`)
    for (const w of ['Kenduiywo', '2021', '23', '25', '0.08', '0.22', '0.03', '0.25', '1,000', file, unchecked]) assert.ok(answer.includes(w), `${lang}: ${w}`); assert.ok(source.includes(unchecked)); found.push(figures(answer).sort())
  }
  assert.deepEqual(found[0], found[1])
})
test('example: how often luck does as well is counted exactly, and no line is hard for luck to match', () => {
  const lines = Array.from({length: (game.MAX - game.MIN) / game.STEP + 1}, (_, i) => game.MIN + i * game.STEP)
  // the planner's figures (web/PLAN.md, T7b): line, paid, right, percent
  for (const [line, n, right, percent] of [[80, 0, 0, 100], [100, 2, 1, 58], [120, 3, 2, 24], [135, 4, 2, 41], [155, 6, 2, 73], [185, 7, 3, 42], [215, 9, 3, 76], [225, 10, 4, 42], [270, 12, 4, 100]]) {
    assert.equal(game.paid(line).filter(Boolean).length, n); assert.equal(game.score(line).right, right); assert.equal(game.byLuck(line).percent, percent, `${line}`); assert.equal(game.byLuck(line).tells, n > 0 && n < 12) }
  // the same again by going through every way to choose the paid years
  for (const line of lines) { const n = game.paid(line).filter(Boolean).length, h = game.score(line).right; let all = 0, asGood = 0
    for (let m = 0; m < 4096; m++) { const on = (k: number) => m >> k & 1; if (game.RAIN.reduce((a, _, k) => a + on(k), 0) !== n) continue; all++; if (game.BAD.filter(on).length >= h) asGood++ }
    assert.equal(game.byLuck(line).percent, Math.round(100 * asGood / all)); assert.ok(100 * asGood / all >= 20, `${line}`) }
  for (const l of ['en', 'th'] as const) assert.ok(text[l].game.byLuck(24).includes('24'))
})
test('start page: one window with the question and the two ways on, and nothing on the page speaks of a game', () => {
  for (const l of ['en', 'th'] as const) { const t = text[l], h = renderToStaticMarkup(createElement(Home, {t})); assert.ok(h.includes('href="#/test"') && h.includes('href="#/example"') && h.includes(t.testMine) && h.includes(t.see) && !h.includes('data-slot="card"'))
    const all = JSON.stringify(t, (_, v) => typeof v === 'function' ? v.toString() : v); assert.ok(!/\b(play(?! the film)|beat luck|win|game|you were right)\b|เกม|ลองเล่น|ชนะ|กว่าโชคไหม|คุณจ่ายถูก \$/i.test(all.replace(/"game":/g, '')), l) }
  const source = readFileSync(new URL('./Bench.tsx', import.meta.url), 'utf8'), pages = [...source.match(/const PAGES = \{(.*?)\}/)![1].matchAll(/(\w+): '/g)].map(m => m[1])
  for (const l of ['en', 'th'] as const) assert.deepEqual(Object.keys(text[l].nav).filter(k => k !== 'menu'), pages, 'no word in the menu without a page')
})
test('page: better than random years but uncertain has a headline of its own, and nothing the command praises loses its headline', () => {
  // The breaker's files total.csv and late_loss.csv (notes/breaker/2026-12-26_17.md, finding 1; made-up figures): score +0.76, chance 2.6% with 2 versions
  const from = (y0: number, v: number[]) => new Map(v.map((x, i) => [y0 + i, x])), total = [716.5,753.8,637.1,707.4,521.1,536.9,641.3,723.0,847.2,916.9,772.0,914.6,651.5,647.6,596.4,815.2,557.0,819.8,632.1,627.1,620.1,482.3,514.0,784.7,790.5,742.0,607.8,612.5,607.3,628.5,891.9], late = [4.9,5.1,8.5,16.3,21.6,9.5,6.4,6.4,8.0,12.3,17.4,7.7,3.4]
  const e = exact(from(1994, total), from(2012, late), 'low'), c = chance(e, 1), p = chanceOfTries(c.randomP!, 2); assert.equal(e.rib.toFixed(2), '0.76'); assert.ok(p > .015 && p < .04, `${p}`); assert.ok(c.low === null || c.low <= 0)
  assert.equal(verdict(cautions(e, c, 2, false).cautions), 'unsure'); assert.equal(verdict(cautions(e, c, 50, false).cautions), 'luck', 'many versions: luck again')
  const noise = exact(from(1994, total.map((_, i) => (i * 37) % 31)), from(2012, late), 'low'); assert.equal(verdict(cautions(noise, chance(noise, 1), 1, false).cautions), 'luck')
  let praised = 0, unsure = 0
  for (const c of scored) { const e = judge(c), r = chance(e, 1), said = cautions(e, r, c.tries, c.country).cautions, v = verdict(said), q = r.randomP === null ? 1 : chanceOfTries(r.randomP, c.tries)
    if (said.some(x => /^above/.test(x.id)) && !said.some(x => x.id === 'likeYields' || x.id === 'aboveTrend')) { praised++; assert.equal(v, 'better', c.name) }
    if (v === 'unsure') { unsure++; assert.ok(q <= .05 && (r.low === null || r.low <= 0) && !said.some(x => x.id === 'trend'), c.name) } else if (v === 'luck') assert.ok(q > .05, `${c.name}: luck, but the chance figure is ${q}`) }
  assert.ok(praised > 0 && unsure > 0, `${praised} praised, ${unsure} unsure`)
  for (const l of ['en', 'th'] as const) assert.notEqual(text[l].nextText.unsure, text[l].nextText.luck)
})
test('page: files with the headers as pictured are read without an error, and both ways for a daily table are given', async () => {
  const file = (h: readonly string[]) => bytes(`${h.join()}\n2001,12\n2002,3.5\n`); assert.equal(readIndex(file(HEADS.index), 'f').size, 2); assert.equal(readLoss(file(HEADS.loss), 'f').size, 2)
  const server = await createServer({configFile: false, logLevel: 'error', root: at('../..'), resolve: {alias: {'@': at('..')}}, server: {middlewareMode: true, ws: false, watch: null}, optimizeDeps: {noDiscovery: true}, appType: 'custom'}), {Pictured, Daily} = await server.ssrLoadModule('/src/bench/Guide.tsx'); await server.close()
  for (const k of ['index', 'loss'] as const) assert.ok(renderToStaticMarkup(createElement(Pictured, {heads: HEADS[k], rows: [[2001, 12]]})).includes(HEADS[k].map(h => `<th>${h}</th>`).join('')))
  // Days with a value are counted before anything is added up, and the season stands in three places: the count, the length of the season, the sum
  assert.ok(DAILY.sheet.startsWith('=IF(COUNTIFS(') && DAILY.sheet.includes('B:B,">=0",B:B,"<900")<>') && DAILY.sheet.includes('+1,"",SUMIFS('))
  assert.ok(MONTHLY.startsWith('=IF(COUNTIFS(') && MONTHLY.includes('B:B,">=0")<>4,"",SUMIFS(')); for (const d of ['DATE(D2,7,1)', 'DATE(D2,10,31)']) assert.equal(MONTHLY.split(d).length - 1, 2, d)
  for (const d of ['DATE(D2,7,1)', 'DATE(D2,10,31)']) assert.equal(DAILY.sheet.split(d).length - 1, 3, d)
  for (const l of ['en', 'th'] as const) { const h = renderToStaticMarkup(createElement(Daily, {t: text[l]})).replace(/&quot;/g, '"').replace(/&gt;/g, '>').replace(/&lt;/g, '<').replace(/&amp;/g, '&'); assert.ok(h.includes(DAILY.command) && h.includes(DAILY.sheet) && h.includes(MONTHLY)); assert.equal(h.split('999.9').length - 1, 2); for (const w of l === 'en' ? ['Rain must be in mm. A day with 900 or more is not counted as rain', 'The 4 is the number of months'] : ['วันที่มีค่าตั้งแต่ 900 ขึ้นไปจะไม่นับเป็นฝน', 'เลข 4 คือจำนวนเดือน']) assert.ok(h.includes(w), w); assert.match(text[l].hint.header!, l === 'en' ? /per day or per month/ : /วันละหนึ่งแถวหรือเดือนละหนึ่งแถว/); assert.ok(text[l].dailyWays[0].includes(text[l].nav.docs)); assert.ok(h.includes(l === 'en' ? 'because a missing day is not a dry day. Days without rain must stand in your file as 0.' : 'วันที่ไม่มีข้อมูลไม่ได้แปลว่าฝนไม่ตก วันที่ฝนไม่ตกต้องใส่เป็น 0 ในไฟล์')); assert.match(text[l].none, l === 'en' ? /CHIRPS comes as maps, not as a table/ : /CHIRPS มาเป็นแผนที่ ไม่ใช่ตาราง/); assert.match(text[l].hint.fewYears!, /10[\s\S]*30/) }
})
test('page: a version is what the files hold, the direction, the losses and the levels, not the name of a file', () => {
  const a = new Map([[2001, 5], [2002, 6]]), b = new Map([[2001, 5], [2002, 7]]), first = versionOf(a, 'low', b, null), seen = new Set([first]); assert.equal(versionOf(new Map(a), 'low', new Map(b), null), first)
  for (const other of [versionOf(b, 'low', b, null), versionOf(a, 'high', b, null), versionOf(a, 'low', a, null), versionOf(a, 'low', b, [5, 4])]) { assert.equal(triesAfter(3, other, seen), 4); assert.equal(triesAfter(3, first, seen), 3) }
})

// The second result, without the drift (basisrisk/drift.py).
test('drift: there are enough cases with a second result, of every kind', () => {
  const d = scored.map((c: any) => c.drift).filter(Boolean); assert.ok(d.length >= 15, `${d.length}`); for (const w of ['index', 'loss', 'both']) assert.ok(d.some((x: any) => x.who === w), w)
  for (const l of [null, 'nothing', 'ownLevels']) assert.ok(d.some((x: any) => x.left === l), `${l}`); for (const s of ['neither', 'onlyDrift', 'same', 'lower', 'better']) assert.ok(d.some((x: any) => x.says?.includes(s)), s)
})
for (const c of scored) test(`drift: ${c.name}`, () => {
  const e = judge(c), here = second(e, c.bad), there = c.drift; if (!there) return assert.equal(here, null)
  assert.ok(here); assert.equal(here.left, there.left); if (there.left === 'ownLevels') return   // the command does not say there what follows the years
  assert.equal(here.who, there.who); if (here.left !== null) return
  // The level is a fit, so the index is compared relative to its size; payments and score as closely as in the first result
  const size = Math.max(...e.x.map(Math.abs)); here.x.forEach((v, i) => assert.ok(Math.abs(v - there.x[i]) <= 1e-9 * Math.max(1e-3, size), `index ${i}`))
  each(here.loss, there.loss, 'loss'); each(here.pay, there.payments, 'payment'); near(here.rib, there.rib, 'score'); near(here.chanceHits, there.chance_hits, 'hits by chance')
  assert.deepEqual([here.paid, here.hits, e.years.filter((_, i) => here.worst[i])], [there.paid, there.hits, there.worst])
  const runs = Array.from({length: SEEDS}, (_, k) => secondChance(here, c.tries, k + 1)), first = chance(e, c.tries), before = first.randomP === null ? null : chanceOfTries(first.randomP, c.tries)
  assert.ok(there.says.includes(compare(e.rib, before, here.rib, runs[0].afterTries)), `${compare(e.rib, before, here.rib, runs[0].afterTries)} here, ${there.says} in Python`)
  for (const [k, w] of figures) { const P: (number | null)[] = there.random[w], J = runs.map(r => r[k]); if (P.some(v => v === null) || J.some(v => v === null)) { assert.ok(P.some(v => v === null) && J.some(v => v === null), `${k}: missing on one side only`); continue }
    const p = P as number[], j = J as number[], sd = Math.sqrt(variance(p)), error = Math.sqrt((variance(p) + variance(j)) / SEEDS); assert.ok(Math.abs(j[0] - mean(p)) <= 5 * sd + 1e-9, `${k}: ${j[0]} here, ${mean(p)} in Python`); assert.ok(Math.abs(mean(j) - mean(p)) <= 5 * error + 1e-9, `${k}: mean ${mean(j)} here, ${mean(p)} in Python`) }
})
/** What the page works out for a result, as Bench.tsx does it. */
const whole = (e: ReturnType<typeof exact>, bad: 'low' | 'high', tries: number, country = false) => {
  const c = chance(e, tries), said = cautions(e, c, tries, country), twice = second(e, bad), rest = twice && twice.left === null ? twice : null, c2 = rest && chance(rest, tries), how = rest && c2 && compare(e.rib, afterTries(c, tries), rest.rib, afterTries(c2, tries)), base = verdict(said.cautions)
  return {e, c, said, twice, c2, how, base, v: headline(base, c.low, how, afterTries(c, tries))}
}
test('drift: the headline in each of its four ways, and only where the first result was put down to the drift', () => {
  const said = (v: 'trend', low: number | null, how: Compared | null, first: number | null = .01) => headline(v, low, how, first)
  for (const how of ['same', 'lower'] as const) { assert.equal(said('trend', .2, how), 'beyondDrift'); assert.equal(said('trend', -.2, how), 'unsure'); assert.equal(said('trend', 0, how), 'unsure'); assert.equal(said('trend', null, how), 'unsure') }
  assert.equal(said('trend', .2, 'onlyDrift'), 'onlyDrift'); for (const how of ['neither', null] as const) assert.equal(said('trend', .2, how), 'trend')
  // The second result is higher by more than 0.25: with both clear it is judged like the others, with the first one not clear the drift may be all there is
  assert.equal(said('trend', .2, 'better'), 'beyondDrift'); assert.equal(said('trend', .2, 'better', .05), 'beyondDrift')
  for (const low of [-.2, 0, null]) assert.equal(said('trend', low, 'better'), 'unsure', `${low}`)
  for (const first of [.051, .5, null]) for (const low of [.2, -.2, null]) assert.equal(said('trend', low, 'better', first), 'trend', `${first} ${low}`)
  for (const v of ['yields', 'worse', 'better', 'unsure', 'luck'] as const) for (const how of ['neither', 'onlyDrift', 'better', 'same', 'lower', null] as const) for (const first of [.01, .5, null]) assert.equal(headline(v, .2, how, first), v)
  for (const l of ['en', 'th'] as const) { assert.match(text[l].verdict.beyondDrift, /drift|แนวโน้ม/); assert.match(text[l].nextText.beyondDrift, /main one|ผลหลัก/) }
})
test('drift: the breaker\'s files with a shared drift are not called luck (notes/breaker/2026-12-26_21.md, finding 1)', () => {
  // made-up figures, as its script writes them
  const index = [716.5,741.8,613.1,671.4,473.1,476.9,569.3,639.0,751.2,808.9,652.0,782.6,507.5,491.6,428.4,635.2,365.0,615.8,416.1,399.1,380.1,230.3,250.0,508.7,502.5,442.0,295.8,288.5,271.3,280.5,531.9], loss = [10.2,2.1,3.8,11.1,10.8,12.0,10.6,6.1,12.0,7.1,9.3,10.1,9.4,11.7,16.6,12.2,18.8,14.4,13.2,14.0,16.2,20.8,24.0,18.5,17.6,18.2,19.6,22.4,25.5,21.2,19.7], from = (v: number[]) => new Map(v.map((x, i) => [1994 + i, x]))
  const r = whole(exact(from(index), from(loss), 'low'), 'low', 2); assert.equal(r.e.rib.toFixed(3), '0.925'); assert.ok(r.twice && r.twice.left === null); assert.equal(r.twice.rib.toFixed(3), '0.758'); assert.equal(r.how, 'same'); assert.equal(r.base, 'trend'); assert.equal(r.v, 'beyondDrift')
})
test('drift: both results clear and the second much higher is not called luck', () => {
  // made-up records of 40 years, the number and the loss drifting together
  const from = (v: number[]) => new Map(v.map((x, i) => [1985 + i, x])), run = (index: number[], loss: number[]) => whole(exact(from(index), from(loss), 'low'), 'low', 1)
  const clearBoth = run([420.4,518.9,362.7,436.9,577.3,456.8,424.8,455.5,369.6,425.4,479.1,547.7,426,364.4,454.5,320.4,304.9,485.9,379.2,489.3,401.3,467.4,343.8,421.3,417.4,250.3,401.6,374.6,365.2,270.2,354.3,391.4,278.9,366.3,360.5,377.7,353.4,143.2,274.7,219.5], [27.8,7.6,34.5,13.6,9.3,10.8,16.6,11.7,30.1,16.3,8,12.2,16.2,28.1,9.9,40.7,39.7,10.7,24.3,13.5,15.5,14.9,22.7,13.1,15.1,38.6,15.3,16.8,26.7,27.1,14.4,16.4,29.8,17.3,16.1,18.1,18,53.4,16.9,30.1])
  const wide = run([386.1,475.1,401,486.5,391.4,464,403.1,406,389.2,427.4,380.1,343.2,456,319.6,352.8,265.1,402.7,390.3,343.9,270,227.9,377.2,218.1,331,201.3,265.7,160.5,197.6,81.6,248.5,292,195.1,159.8,177.3,158,89.8,77.6,146.8,95.6,97], [38.7,12.1,20.8,8.3,22.7,8.6,14.4,16.4,16.8,12.3,12.6,15.3,13.1,21.7,22.2,32,11.7,14.1,14.2,15.8,29.4,14.7,24.8,17,21.9,16.3,34.1,24,34.7,19.5,18.6,19.5,26,19,18.6,23,31.4,22.3,21.2,21])
  for (const [r, v] of [[clearBoth, 'beyondDrift'], [wide, 'unsure']] as const) { assert.equal(r.base, 'trend'); assert.equal(r.how, 'better'); assert.ok(afterTries(r.c, 1)! <= .05 && afterTries(r.c2!, 1)! <= .05); assert.equal(r.c.low! > 0, v === 'beyondDrift'); assert.equal(r.v, v) }
})
test('page: the way back to the loss file stands where that file can put a refusal right', () => {
  const of = (n: number, gap = 0) => new Map(Array.from({length: n}, (_, i) => [2000 + i, i < gap ? NaN : i] as [number, number]))
  for (const id of ['zeroYield', 'zeroYields', 'noScore', 'noScoreYields', 'noGain', 'fullLoss', 'fullLosses', 'noLoss'] as const) assert.ok(lossToCorrect(id, of(20), of(30)), id)
  for (const id of ['constant', 'tooLarge', 'levelsLow', 'levelsHigh'] as const) assert.ok(!lossToCorrect(id, of(30), of(20)), id)
  assert.ok(lossToCorrect('fewYears', of(30), of(8))); assert.ok(lossToCorrect('fewYears', of(30), of(35, 30)), 'empty cells are no years'); assert.ok(!lossToCorrect('fewYears', of(8), of(30)), 'the number is the shorter file')
})
test('drift: each case shows its second result in both languages, or none where the command has none', () => {
  const ways = new Set<string>(), words = (s: string) => s.replace(/&/g, '&amp;')
  for (const c of scored.filter((c: any) => c.drift)) { const r = whole(judge(c), c.bad, c.tries, c.country), twice = r.twice!; ways.add(r.v)
    for (const l of ['en', 'th'] as const) { const d = text[l].drift, html = renderToStaticMarkup(createElement(Twice, {e: r.e, c: r.c, twice, c2: r.c2, how: r.how, tries: c.tries, waiting: 'WAIT', t: text[l], name: 'n'})), has = (s: string) => assert.ok(html.includes(words(s)), `${c.name} ${l}: ${s}`)
      assert.ok(!/undefined|NaN|\{|WAIT/.test(html), c.name); has(d.title); has(d.who[twice.who]); if (twice.left !== null) { has(d.left[twice.left]); continue }
      has(d.says[r.how!]); has(d.asIs); has(d.without); const at = [d.says[r.how!], d.asIs, d.without].map(x => html.indexOf(`>${words(x)}<`)); assert.ok(at[0] > 0 && at[0] < at[1] && at[1] < at[2], 'the comparison first, then the main result'); has(d.last.split('\n')[0]) } }
  assert.ok(ways.has('onlyDrift') && ways.has('trend'), [...ways].join())
  for (const l of ['en', 'th'] as const) assert.ok(/0\.3/.test(text[l].drift.last) && /0\.25/.test(text[l].drift.last))
})
test('page: costs are named beside the headline that praises without the drift, and it keeps within 90 words', () => {
  const c = scored.find((c: any) => c.name === 'trend in both'), r = whole(judge(c), c.bad, c.tries)
  for (const v of ['beyondDrift', 'onlyDrift'] as const) for (const l of ['en', 'th'] as const) { const html = renderToStaticMarkup(createElement(First, {...r, v, t: text[l], name: 'n', unit: '', about: `${text.en.exampleIndex} ${text.en.raised(12)}`, waiting: '', onAll: none})); assert.equal(html.includes(text[l].costs), v === 'beyondDrift'); assert.ok(html.includes(text[l].verdict[v])); if (l === 'en') assert.ok(seen(html).length <= 90, `${seen(html).length}`) }
  let two = 0
  for (const k of scored.filter((k: any) => k.drift)) { const q = whole(judge(k), k.bad, k.tries, k.country); if (besideAnswer(q.said.cautions, 'beyondDrift').length > 1) two++; const w = seen(renderToStaticMarkup(createElement(First, {...q, v: 'beyondDrift', t: text.en, name: 'n', unit: '', about: text.en.raised(12), waiting: '', onAll: none}))).length; assert.ok(w <= 90, `${k.name}: ${w}`) }
  assert.ok(two > 0)
})

test('drift: the praise without the drift always carries the condition on fitting, and every other headline keeps its caution', () => {
  const of = (...ids: string[]) => ids.map(id => ({id: id as keyof typeof en, values: {years: 12, unjudged: 1, bad: 5}})), ids = (c: ReturnType<typeof of>, v: Parameters<typeof besideAnswer>[1]) => besideAnswer(c, v).map(s => s.id)
  assert.deepEqual(ids(of('aboveTrend', 'trend'), 'beyondDrift'), ['above'])
  assert.deepEqual(ids(of('shortRecord', 'aboveTrend', 'trend'), 'beyondDrift'), ['shortRecord', 'above']); assert.deepEqual(ids(of('trend', 'fewLosses', 'shortRecord'), 'beyondDrift'), ['fewLosses', 'above'])
  for (const c of [of('trend'), of('shortRecord', 'trend')]) { for (const v of ['trend', 'onlyDrift'] as const) assert.deepEqual(ids(c, v), ['trend'], v); assert.deepEqual(ids(c, 'unsure'), ['trend', 'above']) }
  for (const v of ['luck', 'worse', 'yields', null] as const) for (const c of [of('above'), of('aboveOwn', 'shortRecord'), of('trend', 'farValue'), []]) assert.deepEqual(besideAnswer(c, v), [firstCaution(c)].filter(Boolean), `${v}`)
})
test('page: "better" always carries the condition on fitting, after any more urgent caution and never twice', () => {
  const values = {years: 12, year: 2001, unjudged: 1, bad: 5}, praise = ['above', 'aboveNotJudged', 'aboveOwn', 'aboveOwnNotJudged'] as const, urgent = URGENT.filter(id => !['likeYields', 'trend', ...praise].includes(id))   // the first two never stand under this headline
  assert.ok(urgent.length >= 10)
  for (const p of praise) for (const u of [null, ...urgent]) { const own = p.startsWith('aboveOwn'), condition = own ? 'aboveOwn' : 'above', c = [...u ? [{id: u, values}] : [], {id: p, values}], first = firstCaution(c)!
    assert.equal(verdict(c), 'better'); assert.deepEqual(besideAnswer(c, 'better').map(s => s.id), first.id === condition ? [condition] : [first.id, condition], `${p} ${u}`)
    const e = judge(scored[0]); for (const l of ['en', 'th'] as const) { const html = renderToStaticMarkup(createElement(First, {e, said: {cautions: c, real: [], notes: []}, v: 'better', t: text[l], name: 'n', unit: '', about: '', waiting: '', onAll: none})); assert.equal(html.split(text[l].short[condition]!).length, 2, `${p} ${u} ${l}`); assert.ok(html.includes(say(first, text[l].short as typeof en))) }
    for (const about of longest) { const w = seen(renderToStaticMarkup(createElement(First, {e, said: {cautions: c, real: [], notes: []}, v: 'better', t: text.en, name: 'n', unit: '', about, waiting: '', onAll: none}))); assert.ok(w.length <= 90, `${p} ${u}: ${w.length}: ${w.join(' ')}`) } }
})
test('page: a number fitted to the losses, with a bad year left empty, is praised only with the condition (notes/breaker/2026-12-27_03.md, finding 1)', () => {
  const file = (head: string, y0: number, v: string) => bytes(`year,${head}\n${v.split(' ').map((x, i) => `${y0 + i},${x === '-' ? '' : x}`).join('\n')}\n`)
  const x = file('value', 1995, '8.0 7.7 10.3 4.3 4.4 8.5 8.2 16.5 7.9 9.4 9.5 5.7 9.8 - 8.0 7.6 6.4 9.4 6.3 10.8 9.2 8.1 6.6 0.8 6.2 7.4 9.5 10.5 6.4 6.5'), y = file('loss', 1995, '3.5 0.9 21.9 12.6 5.7 0.3 8.1 17.3 4.2 5.0 5.6 7.8 17.1 16.6 13.9 0.6 1.3 8.7 9.3 8.8 7.1 2.8 3.7 2.0 6.2 6.5 3.5 19.4 7.8 11.5')
  const r = whole(exact(readIndex(x, 'fg_x.csv'), readLoss(y, 'fg_l.csv'), 'high'), 'high', 1); assert.equal(r.e.rib.toFixed(3), '0.667'); assert.equal(r.v, 'better')
  for (const l of ['en', 'th'] as const) { const t = text[l], html = renderToStaticMarkup(createElement(First, {...r, t, name: 'n', unit: '', about: '', waiting: '', onAll: none}))
    for (const w of [t.verdict.better, t.short.above!, say({id: 'aboveNotJudged', values: {unjudged: 1, bad: 6}}, t.short as typeof en)]) assert.ok(html.includes(w), w); if (l === 'en') assert.ok(seen(html).length <= 90) }
})
test('page: "too uncertain" always carries the condition on fitting, once, after any more urgent caution, and the list holds it too', () => {
  const values = {years: 12, year: 2001, unjudged: 1, bad: 5}, urgent = URGENT.filter(id => !['likeYields', 'noRandom', 'above', 'aboveNotJudged', 'aboveOwn', 'aboveOwnNotJudged'].includes(id))   // those never stand under this headline: another one goes before it
  const plain = judge(scored[0]); assert.ok(urgent.length >= 10 && !plain.own)
  for (const own of [false, true]) for (const u of [null, ...urgent]) { if (own && u === 'trend') continue   // own levels leave out the second result, so the headline stays `trend`
    const condition = own ? 'aboveOwn' : 'above', c = [...u ? [{id: u, values}] : [], {id: 'notBetter' as const, values}], e = {...plain, own: own ? [1, 2] as [number, number] : null}, said = {cautions: c, real: [], notes: []}
    assert.equal(headline(verdict(c), -.1, 'same', .01), 'unsure', `${u}`); assert.deepEqual(besideAnswer(c, 'unsure', own).map(s => s.id), [...u ? [u] : [], condition], `${u} ${own}`)
    for (const l of ['en', 'th'] as const) { const t = text[l], short = t.short as typeof en, once = (html: string, id: 'above' | 'aboveOwn', n: number) => assert.equal(html.split(short[id]).length - 1, n, `${u} ${own} ${l} ${id}`)
      const html = renderToStaticMarkup(createElement(First, {e, said, v: 'unsure', t, name: 'n', unit: '', about: '', waiting: '', onAll: none})), list = renderToStaticMarkup(createElement(Cautions, {e, said, v: 'unsure', t, lang: l}))
      for (const h of [html, list]) { once(h, condition, 1); once(h, own ? 'above' : 'aboveOwn', 0) }
      assert.ok(html.includes(t.all)); if (u) assert.ok(html.indexOf(say({id: u, values}, short)) > 0 && html.indexOf(say({id: u, values}, short)) < html.indexOf(short[condition])) }
    for (const about of longest) { const w = seen(renderToStaticMarkup(createElement(First, {e, said, v: 'unsure', t: text.en, name: 'n', unit: '', about, waiting: '', onAll: none}))); assert.ok(w.length <= 90, `${u} ${own}: ${w.length}: ${w.join(' ')}`) } }
})
test('page: the list of cautions holds the condition once under the praise without the drift too, and adds nothing under the other headlines', () => {
  const e = judge(scored[0]), said = {cautions: [{id: 'trend' as const, values: {}}, {id: 'notBetter' as const, values: {}}], real: [], notes: []}
  for (const l of ['en', 'th'] as const) for (const v of ['beyondDrift', 'trend', 'onlyDrift', 'luck', 'worse', 'better', null] as const) { const list = renderToStaticMarkup(createElement(Cautions, {e, said, v, t: text[l], lang: l})); assert.equal(list.split('<li>').length - 1, v === 'beyondDrift' ? 3 : 2, `${v}`); assert.equal(list.includes(text[l].short.above!), v === 'beyondDrift') }
})
test('page: the best of eight columns of noise gets "too uncertain" only with the condition (notes/breaker/2026-12-27_05.md, finding 1)', () => {
  const x = [4.2,-2.2,1.8,3.0,1.2,1.0,4.4,2.6,5.2,4.3,1.6,2.1,1.3,3.3,1.0,1.5,6.0,4.9,3.0,0.2,3.9,4.9,0.2,2.0,4.1,3.0,3.5,3.7,1.3,5.3,2.4,5.1,0.6,4.5,0.8,3.5,3.9,1.4], page: Data = JSON.parse(readFileSync(new URL('../../../results/web_bench_page.json', import.meta.url), 'utf8'))
  const p = page.countries.find(c => c.country === 'Brazil' && c.region === 'Rio Grande do Sul' && c.crop === 'maize')!, loss = new Map(p.years.flatMap((y, i) => p.loss[i] === null ? [] : [[y, p.loss[i]!] as [number, number]])), r = whole(exact(readIndex(bytes('year,value\n' + x.map((v, i) => `${1988 + i},${v}\n`).join('')), 'mid08_x.csv'), loss, 'high'), 'high', 1, true)
  assert.equal(r.e.rib.toFixed(3), '0.301'); assert.equal(r.e.hits, 4); assert.equal(r.e.worstCount, 8); assert.equal(r.v, 'unsure')
  for (const l of ['en', 'th'] as const) { const t = text[l], html = renderToStaticMarkup(createElement(First, {...r, t, name: 'n', unit: '', about: '', waiting: '', onAll: none})); for (const w of [t.verdict.unsure, t.short.above!, t.all]) assert.ok(html.includes(w), w); if (l === 'en') assert.ok(seen(html).length <= 90) }
})
test('drift: a number fitted to the losses is praised only with the condition beside it (notes/breaker/2026-12-26_23.md, finding 1)', () => {
  const x = [27.0,12.4,30.6,34.0,31.0,29.9,18.6,32.1,16.0,9.5,17.2,25.4,20.6,16.0,25.1,25.7,2.3,8.6,8.1,1.2,9.5,-6.6,34.4,15.4,19.0,8.6,18.5,17.4,32.2,7.6,44.3,16.7,16.0,3.4,-4.5,8.2,-10.3,17.0], page: Data = JSON.parse(readFileSync(new URL('../../../results/web_bench_page.json', import.meta.url), 'utf8'))
  const p = page.countries.find(c => c.country === 'Brazil' && c.region === 'Sergipe' && c.crop === 'maize')!, loss = new Map(p.years.flatMap((y, i) => p.loss[i] === null ? [] : [[y, p.loss[i]!] as [number, number]])), r = whole(exact(new Map(x.map((v, i) => [1988 + i, v])), loss, 'high'), 'high', 1, true)
  assert.equal(r.e.years.length, 38); assert.equal(r.e.rib.toFixed(3), '0.567'); assert.equal(r.base, 'trend'); assert.equal(r.v, 'beyondDrift')
  for (const l of ['en', 'th'] as const) { const t = text[l], html = renderToStaticMarkup(createElement(Result, {...r, waiting2: '', tries: 1, t, lang: l, name: 'n', unit: '', low: false, about: '', waiting: '', line: '', onSave: none})); assert.ok(html.includes(t.verdict.beyondDrift) && html.includes(t.short.above!)); assert.ok(!html.includes(t.short.trend!)); if (l === 'en') assert.ok(seen(renderToStaticMarkup(createElement(First, {...r, t, name: 'n', unit: '', about: '', waiting: '', onAll: none}))).length <= 90) }
})
test('page: with own levels and a drift the visitor is told how to get the second result, and only then', () => {
  for (const l of ['en', 'th'] as const) { const t = text[l]; assert.ok(t.nextOwnLevels.includes(t.auto) && t.nextOwnLevels.includes('4'))
    assert.ok(nextLines(t, 'trend', [1, 2]).endsWith(`\n${t.nextOwnLevels}`)); assert.equal(nextLines(t, 'trend', null), t.nextText.trend); for (const v of ['better', 'unsure', 'luck', 'worse', 'yields', 'beyondDrift', 'onlyDrift'] as const) assert.equal(nextLines(t, v, [1, 2]), t.nextText[v], v) }
})
test('page: payment is full at the level too, and the start page says for whom it is', () => {
  assert.equal(text.en.autoText(true, 'about 9', 'about 5'), 'Payment starts below about 9 and is full at about 5 or below.'); assert.equal(text.en.autoText(false, 'about 5', 'about 9'), 'Payment starts above about 5 and is full at about 9 or above.')
  for (const l of ['en', 'th'] as const) { assert.ok(renderToStaticMarkup(createElement(Home, {t: text[l]})).includes(text[l].who)); assert.match(text[l].commandHelp, /even the answer can differ|แม้แต่คำตอบก็อาจต่างกัน/) }
})

// Yields instead of the percentage lost (basisrisk/userdata.py, read_yields; basisrisk/trend.py)
test('yields: a file gives the same loss for each year as the command, or the same sentence', () => {
  const own = files.filter((f: any) => 'as_yields' in f); let read = 0; assert.ok(own.length >= 20, `${own.length}`)
  for (const f of own) { const r = attempt(() => readYields(bytes(f.text), 'file.csv')), w = f.as_yields; if (typeof w === 'string') { assert.equal(typeof r === 'string' ? r : 'read', w); continue }
    assert.ok(typeof r === 'object', `${r}`); read++; assert.deepEqual([...r.loss.keys()], w.map((x: number[]) => x[0])); [...r.loss.values()].forEach((v, i) => assert.ok(Math.abs(v - w[i][1]) <= 1e-7, `${v} here, ${w[i][1]} in Python`)) }
  assert.ok(read >= 5); for (const id of ['negativeYield', 'fewYields', 'zeroLevel'] as const) assert.ok(own.some((f: any) => typeof f.as_yields === 'string' && f.as_yields.includes(en[id].split('}').pop()!)), id)
})
for (const c of scored.filter((c: any) => c.yields)) test(`yields: ${c.name}`, () => {
  const {yields: y} = judge(c); assert.ok(y); assert.deepEqual([...y.yields.keys()], c.yields.map((r: number[]) => r[0]))
  ;[y.yields, y.usual, y.loss].forEach((s, k) => [...s.values()].forEach((v, i) => assert.ok(Math.abs(v - c.yields[i][k + 1]) <= 1e-9 * Math.max(1, Math.abs(c.yields[i][k + 1])), `${['yield', 'expected', 'loss'][k]} ${i}`)))
  const [head, ...lines] = table(judge(c)).trim().split('\n'); assert.equal(head, 'year,index,loss_percent,payment_percent,worst,yield,expected_yield'); assert.ok(lines.every(l => l.split(',').length === 7 && !/undefined|NaN/.test(l)))
})
test('yields: there are cases for one zero, two zeros and a zero without an index value, a far yield and a drifting index', () => {
  const c = (n: string) => cases.find((c: any) => c.name === n); assert.match(c('yields, one of zero').error, /^the yield of \d{4} is 0/); assert.match(c('yields, two of zero').error, /^the yields of \d{4}, \d{4} are 0/); assert.match(c('yields that never fall short').error, /worked out from your yields/)
  assert.ok(!c('yields, one of zero without an index').error); assert.ok(c('yields, one far off').said[0].some((l: string) => /^Warning: the yield of \d{4} is 60/.test(l))); assert.equal(c('yields, the index drifts').drift.who, 'index')
})
test('yields: how the loss was worked out stands before the result, with what can mislead always in sight, in both languages', async () => {
  const server = await createServer({configFile: false, logLevel: 'error', root: at('../..'), resolve: {alias: {'@': at('..')}}, server: {middlewareMode: true, ws: false, watch: null}, optimizeDeps: {noDiscovery: true}, appType: 'custom'}), {Worked} = await server.ssrLoadModule('/src/bench/Guide.tsx'); await server.close()
  const source = readFileSync(new URL('../../../basisrisk/bench.py', import.meta.url), 'utf8'), y = readYields(bytes(template(page, 'yield')), 'f'); assert.equal(y.yields.size, 30); assert.ok(isTemplate(page, y.yields, true)); assert.ok(!isTemplate(page, y.yields, false))
  assert.ok(source.includes('about a third of the worst years found were the wrong ones, against about one in ten')); for (const l of ['en', 'th'] as const) { const t = text[l], h = renderToStaticMarkup(createElement(Worked, {y, t})).replace(/&#x27;/g, "'"), notes = h.replace(/<details[\s\S]*?<\/details>/g, '')
    for (const s of [t.yields.estimate, t.yields.jump, t.yields.chart]) assert.ok(notes.includes(s), s); assert.match(t.yields.jump, /40%/); assert.equal((h.match(/<tr>/g) ?? []).length, 31) }
})
test('step 2 and 3: a row without a number is not counted as a year that was read, for the number, a loss and a yield', async () => {
  const server = await createServer({configFile: false, logLevel: 'error', root: at('../..'), resolve: {alias: {'@': at('..')}}, server: {middlewareMode: true, ws: false, watch: null}, optimizeDeps: {noDiscovery: true}, appType: 'custom'}), {span} = await server.ssrLoadModule('/src/bench/Guide.tsx'); await server.close()
  const wanted: Record<number, {en: string, th: string}> = {
    0: {en: '30 years read, 1990 to 2019', th: 'อ่านได้ 30 ปี ตั้งแต่ 1990 ถึง 2019'},
    1: {en: '30 rows read, 1990 to 2019. 29 have a number, 1 is empty and is left out.', th: 'อ่านได้ 30 แถว ตั้งแต่ 1990 ถึง 2019 มีตัวเลข 29 ปี อีก 1 ปีว่างอยู่และจะไม่ถูกนำมาใช้'},
    3: {en: '30 rows read, 1990 to 2019. 27 have a number, 3 are empty and are left out.', th: 'อ่านได้ 30 แถว ตั้งแต่ 1990 ถึง 2019 มีตัวเลข 27 ปี อีก 3 ปีว่างอยู่และจะไม่ถูกนำมาใช้'}}
  // The first and the last row are among the empty ones, so that the span of years is seen to come from the rows
  for (const [n, says] of Object.entries(wanted)) for (const head of ['value', 'loss', 'yield']) { const gone = [1990, 2019, 2004].slice(0, Number(n))
    const f = bytes(`year,${head}\n${Array.from({length: 30}, (_, i) => `${1990 + i},${gone.includes(1990 + i) ? '' : 20 + i * 7 % 11}`).join('\n')}\n`), y = head === 'yield' ? readYields(f, 'f') : null, values = y ? y.loss : head === 'loss' ? readLoss(f, 'f') : readIndex(f, 'f')
    assert.equal(known(values).size, 30 - gone.length); for (const l of ['en', 'th'] as const) assert.equal(span({name: 'f', values, yields: y, from: 'file'}, text[l]), says[l], `${head} ${n} ${l}`) }
})
