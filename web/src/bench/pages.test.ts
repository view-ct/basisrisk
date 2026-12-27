// run: node --test src/bench/pages.test.ts  (the pages Docs, Method, Data and Results against the files of the repository they speak of)
import assert from 'node:assert/strict'
import {existsSync, readFileSync} from 'node:fs'
import test from 'node:test'
import {fileURLToPath} from 'node:url'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'
import {readIndex, readLoss} from './read.ts'
import {bits, blocks} from './pages/markdown.ts'
import {rows, signed} from './pages/table.ts'
import {text as page} from './text.ts'
const at = (p: string) => fileURLToPath(new URL(p, import.meta.url)), file = (p: string) => readFileSync(at(`../../../${p}`), 'utf8').replace(/\r/g, '')
const server = await createServer({configFile: false, logLevel: 'error', root: at('../..'), resolve: {alias: {'@': at('..')}}, server: {middlewareMode: true, ws: false, watch: null, fs: {allow: [at('../../..')]}}, optimizeDeps: {noDiscovery: true}, appType: 'custom'})
const [docs, method, data, results] = await Promise.all(['Docs', 'Method', 'Data', 'Results'].map(p => server.ssrLoadModule(`/src/bench/pages/${p}.tsx`))); await server.close()
const LANGS = ['en', 'th'] as const, readme = {en: file('README.md'), th: file('README_TH.md')}
const draw = (Of: any, lang: string, more = {}) => renderToStaticMarkup(createElement(Of, {lang, ...more})), words = (h: string) => h.replace(/<[^>]+>/g, ' ').replace(/&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ')
const shape = (o: any): any => Array.isArray(o) ? o.map(shape) : o && typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, shape(v)])) : typeof o
const figures = (s: string) => (s.replace(/\(พ\.ศ\.[^)]*\)/g, '').match(/\d[\d,.]*\d|\d/g) ?? []).sort()

test('both languages have the same texts, with the same figures', () => {
  for (const p of [docs, data, results]) { assert.deepEqual(shape(p.text.th), shape(p.text.en))
    const walk = (a: any, b: any, path: string) => { if (typeof a === 'string') assert.deepEqual(figures(b), figures(a), path); else if (a && typeof a === 'object') for (const k of Object.keys(a)) walk(a[k], b[k], `${path}.${k}`) }
    walk(p.text.en, p.text.th, '') }
})
test('no page names a region that is kept back, and none asks another host by itself', () => {
  // The names stand in the Python tests, the only place for them; they are read from there and never written here
  const guard = file('tests/test_web.py'), list = (from: RegExp) => [...from.exec(guard)![1].matchAll(/'([^']+)'/g)].map(m => m[1]), kept = [...list(/\bHELD=\[([^\]]+)\]/m), ...list(/kept=\{'Brazil':\{([^}]+)\}/), ...list(/'Sudan':\{([^}]+)\}/)]; assert.ok(kept.length >= 26, `${kept.length}`)
  for (const l of LANGS) for (const [P, n] of [[docs.Docs, 'Docs'], [method.Method, 'Method'], [data.Data, 'Data'], [results.Results, 'Results']] as const) { const h = draw(P, l); assert.ok(!kept.some(k => h.includes(k)), `${n} ${l}`); assert.ok(!/<(img|script|link|iframe)|src=/.test(h), `${n} ${l}`)
    assert.equal(h.match(/<h1/g)?.length, 1); assert.match(h, /<h1[^>]*tabindex="-1"[^>]*data-focus/); for (const a of h.match(/<a [^>]+>/g) ?? []) assert.match(a, /href="https:\/\/[^"]+" target="_blank" rel="noreferrer"/) }
})
test('Docs: every command and every printed line stands in the READMEs or in CONTRIBUTING', () => {
  for (const l of LANGS) { const r = readme[l], help = file(l === 'en' ? 'CONTRIBUTING.md' : 'CONTRIBUTING_TH.md'), has = (s: string) => assert.ok(r.includes(s) || help.includes(s), `${l}: ${s}`)
    for (const s of [docs.install.unix, docs.install.windows, docs.commands.example, docs.commands.daily, docs.commands.countries].flatMap((c: string) => c.split('\n'))) has(s)
    for (const s of docs.printed) has(s)
    for (const [y, v] of [...docs.tables.value, ...docs.tables.loss]) assert.match(r, new RegExp(`\\| ${y} \\| ${v} \\|`))
    for (const [k] of docs.text[l].options) for (const o of k.split(', ')) assert.ok(new RegExp(`['"]${o}['"]`).test(file('basisrisk/cli_parser.py') + file('basisrisk/__main__.py') + file('basisrisk/bench.py')), o) }
  assert.match(readme.en, /under 1 MB/); assert.match(readme.en, /Python 3\.11 or newer/); for (const f of ['CONTRIBUTING.md', 'CONTRIBUTING_TH.md']) assert.ok(existsSync(at(`../../../${f}`)))
})
test('Docs: the pictured files are read without an error, under the names shown', () => {
  const csv = (head: string, r: number[][]) => new TextEncoder().encode([`year,${head}`, ...r.map(x => x.join())].join('\n'))
  assert.deepEqual([...readIndex(csv('value', docs.tables.value), 'f')], docs.tables.value); assert.deepEqual([...readLoss(csv('loss', docs.tables.loss), 'f')], docs.tables.loss)
  for (const l of LANGS) assert.match(draw(docs.Docs, l), /<th>year<\/th><th>value<\/th>[\s\S]*<th>year<\/th><th>loss<\/th>/)
})
test('yields: the READMEs, Docs and the test page give the same answer, and the page leads to its own choice', () => {
  // The command and the page (since T5) take a file year,yield and estimate the loss
  const never = /cannot be used yet|cannot use yields|does not take yields|not on this page yet|ยังไม่รับ|ยังใช้ไม่ได้ เพราะปีที่ผลผลิต|ตอนนี้ยังใช้ข้อมูลผลผลิต/
  assert.match(file('basisrisk/bench.py'), /year,yield/)
  for (const l of LANGS) { const h = words(draw(docs.Docs, l)), t = page[l], estimate = l === 'en' ? /estimate/ : /ค่าประมาณ/, choice = `“${t.holds.yield}”`
    for (const s of [h, readme[l]]) { assert.match(s, /year,yield/); assert.match(s, estimate); assert.doesNotMatch(s, never) }
    for (const s of [t.lossWhat, t.nextText.yields, t.yieldFile, t.questions.find(([q]) => /yield|ผลผลิตหรือ/.test(q))![1]]) { assert.ok(s.includes(choice), s); assert.match(s, estimate); assert.doesNotMatch(s, never) }
    assert.ok(t.yieldFile.includes(`“${t.losses.own}”`) && t.yieldFile.includes('year,yield')) }
})
test('Docs: the words under the printed lines carry their figures', () => {
  for (const l of LANGS) { const t = docs.text[l].lines; assert.equal(t.length, docs.printed.length); for (const [i, f] of [[0, '1.8'], [1, '81%'], [3, '66'], [4, '122.30']] as const) assert.ok(t[i].includes(f), `${l} ${i}`) }
  assert.ok(docs.printed[4].includes('12.23%')); assert.equal((1000 * .1223).toFixed(2), '122.30')
})
test('Docs: the address of the repository takes its place once it is given', () => {
  assert.ok(words(draw(docs.Docs, 'en')).includes('--sparse ADDRESS basisrisk')); const h = words(draw(docs.Docs, 'en', {address: 'https://example.org/x'})); assert.ok(h.includes('--sparse https://example.org/x basisrisk') && !h.includes('ADDRESS'))
})
test('Method: the whole of METHOD.md is shown, word for word, without a raw sign of Markdown', () => {
  for (const [l, f] of [['en', 'METHOD.md'], ['th', 'METHOD_TH.md']] as const) { const md = file(f), h = draw(method.Method, l), shown = words(h).replace(/\s/g, '')
    const want = md.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, a, b) => b.startsWith('https:') ? a : b).replace(/^#+ /gm, '').replace(/\*\*|`/g, '').replace(/\s/g, ''); assert.equal(shown, want)
    assert.equal(h.match(/<h2/g)?.length, md.match(/^## /gm)?.length); assert.ok(!/\*\*|\]\(/.test(h)) }
})
test('Markdown that the page cannot show is refused', () => {
  for (const s of ['- a list', '| a | b |', '> quoted', '### deeper', '```\ncode\n```', 'half **bold']) assert.throws(() => blocks(s), s)
  assert.deepEqual(bits('a **b** `c` [d](https://e.org) [f](g/h.txt)').map(b => b.kind), ['text', 'bold', 'text', 'code', 'text', 'link', 'text', 'code'])
})
test('Data: sources, years and terms are those of the repository', () => {
  const report = file('REPORT.md'), brazil = file('countries/brazil/README.md'), sudan = file('countries/sudan/README.md'), raw = file('data_raw/README.md'), all = readme.en + brazil + sudan + file('code/fetch_power.py')
  for (const l of LANGS) { const e = Object.fromEntries(data.text[l].groups.flatMap((g: any) => g.entries).map((x: any) => [x.id, x])); assert.equal(Object.keys(e).length, 8)
    for (const x of Object.values<any>(e)) assert.ok(all.includes(x.link.replace('https://doi.org/', '').replace(/\/$/, '')), x.link)
    for (const [id, years] of [['brazil', ['1988', '2025']], ['sudan', ['1990', '2023']], ['thailand', ['1981', '2024']], ['chirps', ['1981', '2024']], ['power', ['1981', '2024']], ['era5', ['1981', '2024']], ['star', ['1982', '2024']], ['ghcn', ['1981', '2024']]] as const) assert.deepEqual(e[id].years.replace(/\(.*\)/, '').match(/\d{4}/g), years, `${l} ${id}`)
    for (const id of ['power', 'era5', 'star', 'ghcn'] as const) { const s = e[id].from.split('. Contains')[0]; assert.ok(readme.en.includes(s), s) }
    assert.ok(e.thailand.terms.includes('CC BY-NC') && e.era5.terms.includes('CC BY 4.0')) }
  assert.match(brazil, /1988 to 2025/); assert.match(sudan, /1990-2023/); assert.match(sudan, /free and unrestricted use/); assert.match(brazil, /Public Domain/); assert.match(report, /by province, 1981-2024: Office of Agricultural Economics/)
  assert.match(readme.en, /NOAA asks to be cited; no explicit licence was found/); assert.match(readme.en, /terms not read at the source/); assert.match(readme.en, /The code is under the MIT licence/)
  for (const f of ['chirps_v3_wide', 'nasa_power', 'era5_land_pentad']) assert.match(raw.split('\n').find(x => x.startsWith(`| \`${f}\``))!, /1981-2024/); assert.match(file('code/fetch_vhi.py'), /1982-2024/); assert.match(file('code/fetch_stations.py'), /1981-2024/)
  const page = JSON.parse(file('results/web_bench_page.json')); for (const c of ['Brazil', 'Sudan']) { const n = new Set(page.countries.filter((x: any) => x.country === c).map((x: any) => x.region)).size; assert.equal(data.regions(c), n); for (const l of LANGS) assert.ok(words(draw(data.Data, l)).includes(` ${n} `)) }
})
test('Results: every row of the file is shown with its figures, and every sentence about them holds', () => {
  const csv = file('results/results_table.csv'), list = rows(csv), md = file('results/results_table.md'); assert.equal(list.length, csv.trim().split('\n').length - 3); assert.deepEqual(results.list, list)
  for (const r of list) { const line = md.split('\n').find(x => x.startsWith(`| ${r.name} |`))!.split('|').map(x => x.trim()); assert.deepEqual([r.score, r.low, r.high, r.paid, r.hits, r.chance], line.slice(2, 8).map(Number)); assert.equal(line[8], r.tries === null ? 'baseline' : String(r.tries)) }
  assert.ok(list.every(r => r.low <= 0), 'a range lies above 0: the texts of this page must change'); assert.ok(list.every(r => r.low >= -1 && r.high <= 1), 'a range leaves the scale'); assert.match(md, /No index here is shown to be better than no insurance/)
  const {provinces, years, worst} = results.study; assert.match(md, /^Nine provinces of north-east Thailand, 42 years/m); assert.deepEqual([provinces, years, worst, results.BAD], [9, 42, 9, 81]); for (const r of list) assert.ok(Math.abs(r.chance - r.paid * worst / years) < .06, r.name)
  assert.match(md, /R was picked on these same provinces and lost its advantage on six others \(13 hits against 12\.1 by chance\)/); assert.equal(list.filter(r => r.tries === null).length, 3)
  const mixed = list.find(r => r.name.startsWith('M:'))!; assert.ok(list.every(r => r === mixed || r.paid < mixed.paid)); assert.ok(existsSync(at('../../../submissions/README.md')))
  for (const l of LANGS) { const h = draw(results.Results, l), shown = words(h), t = results.text[l]; for (const r of list) { assert.ok(t.names[r.name[0]], r.name); assert.ok(shown.includes(t.names[r.name[0]]), r.name)
      const own = words(h.split('<tr').find(x => x.includes(`>${t.names[r.name[0]]}<`))!); for (const v of [signed(r.score), signed(r.low), signed(r.high), `${r.hits} / 81`, r.chance.toFixed(1), String(r.tries ?? t.first)]) assert.ok(own.includes(v), `${l} ${r.name}: ${v}`) }
    assert.ok(t.lead(list.length).includes(String(list.length)));
    // Other rain figures were looked at before the table: the page must say so, and must never call the rows all that was tested
    assert.match(t.lead(list.length), l === 'en' ? /other rain figures before.*not in the table/ : /ตัวเลขฝนแบบอื่น.*ไม่ได้อยู่ในตาราง/); assert.ok(!/(has )?tested (9|nine|only)|ทดสอบตัวเลขประจำปีมาแล้ว/.test(shown), l); for (const v of ['13', '12.1']) assert.ok(t.points[1].includes(v)) }
})
test('Results: cells with commas and quotation marks are read, a missing figure is refused', () => {
  const head = 'name,RIB,95% low,95% high,paid,hits,chance,tries\n'; assert.deepEqual(rows(`${head}"X: a, ""b""",+0.1,-0.2,+0.3,5,2,1.1,4`), [{name: 'X: a, "b"', score: .1, low: -.2, high: .3, paid: 5, hits: 2, chance: 1.1, tries: 4}]); assert.throws(() => rows(`${head}X,,-0.2,+0.3,5,2,1.1,4`)); assert.deepEqual([signed(-.454), signed(0), signed(.121), signed(-.001), signed(-.595), signed(.325)], ['−0.45', '0.00', '+0.12', '0.00', '−0.60', '+0.33'])
})
