// run: node --test src/contract.test.ts  (checks this copy against the Python results the page is built from, every province)
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {byChance, payout, premium, terms} from './contract.ts'
import {figures, fill, words} from './lesson-figures.ts'
import {lesson} from './lesson-text.ts'
import {socialTags} from './site.ts'
const read = (f: string) => JSON.parse(readFileSync(new URL(`../../results/${f}.json`, import.meta.url), 'utf8'))
for (const {slug} of read('web_provinces')) for (const [d, o] of Object.entries<any>(read(`web_data/${slug}`).datasets)) for (const [k, i] of Object.entries<any>(o.index)) test(`${slug} ${d} ${k}`, () => {
  const x = i.value.map((v: number) => k === 'run' ? v : -v), p = payout(x, ...terms(x))
  p.forEach((v, n) => assert.ok(Math.abs(v - i.payout[n]) < .002, `${n} ${v} ${i.payout[n]}`)); assert.ok(Math.abs(premium(p) - i.premium) < .002)
})
test('hits expected by chance', () => {
  assert.equal(byChance(5, 9, 44).toFixed(1), '1.0'); assert.equal(byChance(0, 9, 44), 0); assert.equal(byChance(44, 9, 44), 9)
  // the same by counting: average overlap of n paid years with the 9 worst over all 44 cyclic shifts, where every paid year meets every bad year once
  const {years, worst9} = read('web_data/nakhon-ratchasima'), Y = years.length
  for (const n of [5, 9, 22]) { let hits = 0; for (let s = 0; s < Y; s++) for (let k = 0; k < n; k++) hits += worst9[(k + s) % Y] ? 1 : 0; assert.ok(Math.abs(hits / Y - byChance(n, 9, Y)) < 1e-9) }
})
test('teaching mode: figures against the results and a second calculation', () => {
  const p = {...read('web_data/nakhon-ratchasima'), map: null}, f = figures(p), r = p.datasets.chirps.index.total, pay: number[] = r.payout, n = pay.length, near = (a: number, b: number, d: number) => assert.ok(Math.abs(a - b) < d, `${a} ${b}`)
  near(f.trigger, r.trigger, .06); near(f.exit, r.exit, .06); near(f.premium, r.premium, .002); f.pay.forEach((v, k) => near(v, pay[k], .002))
  const mean = pay.reduce((a, b) => a + b) / n, sd = Math.sqrt(pay.reduce((a, b) => a + b * b, 0) / n - mean ** 2); near(f.average, mean, .001); near(f.sd, sd, .001); near(f.average + .2 * sd, f.premium, .001)
  near(f.rain.reduce((a: number, b: number) => a + b, 0), f.mm[f.year], 1.3)   // the 24 bars are rounded to 0.1 mm
  assert.ok(f.order.every((k, i) => !i || f.mm[f.order[i - 1]] <= f.mm[k]) && f.order[0] === f.driest && new Set(f.order).size === n)
  const bad = pay.map((_, k) => k).filter(k => p.worst9[k]); assert.equal(f.paid, pay.filter(v => v > 0).length); assert.equal(f.hit, bad.filter(k => pay[k] > 0).length); near(f.chance, f.paid * 9 / n, 1e-9)
  // what the texts say about the years that were picked
  assert.ok(p.worst9[f.year] && pay[f.year] > 0 && pay[f.year] < 1); assert.ok(f.mm[f.miss] > f.trigger && p.loss[f.miss] === Math.max(...bad.filter(k => !pay[k]).map(k => p.loss[k]))); assert.equal(p.loss[f.worst], Math.max(...p.loss)); assert.notEqual(f.driest, f.worst)
  near(payout([-(f.trigger + f.exit) / 2], -f.trigger, -f.exit)[0], .5, 1e-9)
  const higher = -terms(f.mm.map((v: number) => -v), .7)[0]; assert.ok(higher > f.trigger && f.mm.filter((v: number) => v < higher).length > f.paid)   // a higher line pays more often
})
test('link preview: nothing without an address, full addresses with one', () => {
  assert.equal(socialTags(null), '')
  const t = socialTags({page: 'https://example.org/a/', code: 'https://example.org/code'}); assert.ok(t.includes('property="og:image" content="https://example.org/a/share.jpg"') && t.includes('property="og:url" content="https://example.org/a/"') && t.includes('ฝนนี้จ่ายไหม · Does this rain pay?'))
  assert.ok(!socialTags({page: 'https://example.org/"><script>/', code: ''}).includes('<script'))
})
test('teaching mode: texts', () => {
  const w = words(figures(read('web_data/nakhon-ratchasima')), 'X', String); assert.ok(Object.values(w).every(v => v && !/NaN|undefined/.test(v)))
  assert.equal(lesson.th.length, 8); assert.equal(lesson.en.length, 8)
  lesson.en.forEach((e, i) => { const t = lesson.th[i], names = (s: object) => [...new Set(JSON.stringify(s).match(/\{\w+\}/g))].sort(); assert.equal(e.right, t.right); assert.equal(e.options.length, t.options.length); assert.ok(e.right < e.options.length); assert.deepEqual(names(e), names(t))
    for (const s of [e, t]) for (const v of [s.title, s.text, s.picture, s.formula, s.ask, s.answer, ...s.options]) { assert.ok(!/\d/.test(v), v); assert.ok(!/[{}]|undefined/.test(fill(v, w)), v) } })
})
test('the notices beside the pages name every package inside them, with its licence', async () => {
  // The pages are built again in memory; THIRD_PARTY_NOTICES.txt must be what this build gives
  const {build} = await import('vite'), {collect, notices, packageOf} = await import('../notices.ts'), {pageData} = await import('../page-data.ts'), {fileURLToPath} = await import('node:url'), web = fileURLToPath(new URL('..', import.meta.url)), used = new Map<string, Set<string>>(), sources = new Set<string>()
  const maps = {name: 'maps', generateBundle(_: unknown, b: any) { for (const f of Object.values<any>(b)) for (const s of f.map?.sources ?? []) sources.add(s) }}
  for (const page of ['index.html', 'bench.html', 'field.html']) await build({configFile: `${web}vite.bench.config.ts`, logLevel: 'error', plugins: [collect(page, used), maps, ...(page === 'index.html' ? [pageData()] : [])], build: {write: false, sourcemap: 'hidden', rolldownOptions: {input: web + page}}})
  await build({configFile: `${web}vite.land.config.ts`, logLevel: 'error', plugins: [collect('land.js', used), maps], build: {write: false, sourcemap: 'hidden'}})
  const file = readFileSync(`${web}dist/THIRD_PARTY_NOTICES.txt`, 'utf8'); assert.equal(file, notices(used))
  // A second way: the packages named in the source maps
  const mapped = new Set([...sources].map(s => packageOf(`/web/${s.replace(/^(\.\.?\/)+/, '')}`)).filter(p => p)); assert.ok(mapped.size > 20, `${mapped.size}`); for (const p of mapped) assert.ok(used.has(p!), p)
  for (const p of ['react', 'react-dom', 'three', 'recharts', '@radix-ui/react-tabs', 'lucide-react', 'tailwindcss', '@fontsource-variable/anuphan']) assert.ok([...used.keys()].some(k => k === `node_modules/${p}`), p)
  for (const words of ['SIL OPEN FONT LICENSE', 'Copyright (c) 2023 shadcn', 'three.js authors', 'Meta Platforms']) assert.ok(file.includes(words), words)
})
