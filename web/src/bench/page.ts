// What the test page decides without drawing anything, so that bench.test.ts can check it
import {clear, type Compared} from './drift.ts'
import {known, type Series} from './read.ts'
import type {Exact, Levels} from './score.ts'
import type {Text} from './text.ts'
import type {Sentence} from './words.ts'
export type Kind = 'rain' | 'heat' | 'green' | 'river' | 'other'
/** The language: the one a link from the other page names, or the browser's. */
export const startLang = (): 'en' | 'th' => /^#(en|th)$/.test(location.hash) ? location.hash.slice(1) as 'en' | 'th' : navigator.language.toLowerCase().startsWith('th') ? 'th' : 'en'
export type Bad = 'low' | 'high'
export type Place = {country: 'Brazil' | 'Sudan', region: string, crop: string, area: number, years: number[], loss: (number | null)[]}
export type Data = {example: {index: string, loss: string}, years: [number, number], templates: Record<Kind | 'loss' | 'yield', number[]>, files: Record<Place['country'], string>, countries: Place[]}
/** How much a loss series can tell an index apart: years, bad years, planted area. The limits are those of countries/brazil/README.md, set there for the Brazilian file. */
export function signal({country, years, loss, area}: Place) {
  const n = years.filter((_, i) => loss[i] !== null).length, bad = loss.filter(v => v !== null && v >= 10).length
  return {n, bad, area, lacks: country !== 'Brazil' ? null : bad < 5 ? 'bad' as const : n < 35 ? 'years' as const : area < 50_000 ? 'area' as const : null}
}
/** The series of one country: those that can test an index first, with the most bad years on top. */
export const ranked = (places: Place[], country: Place['country']) => { const all = places.filter(p => p.country === country).map(p => ({p, s: signal(p)})), by = country === 'Brazil' ? [...all].sort((a, b) => b.s.bad - a.s.bad) : all; return {good: by.filter(x => !x.s.lacks).map(x => x.p), rest: all.filter(x => x.s.lacks).map(x => x.p)} }
export const placeId = (p: Place) => `${p.region}, ${p.crop}`
/** Which side is bad. A river can harm from both sides, so there the visitor chooses. */
export const preset: Record<Kind, Bad | ''> = {rain: 'low', heat: 'high', green: 'low', river: '', other: ''}

/** A file to fill in. The mark at the start tells Excel that it is UTF-8. */
export const template = (d: Data, what: Kind | 'loss' | 'yield') => `\ufeffyear,${what === 'loss' || what === 'yield' ? what : 'value'}\r\n${d.templates[what].map((v, i) => `${d.years[0] + i},${v}\r\n`).join('')}`
/** An unchanged file to fill in, also after Excel has saved it: the same figures in the same order. */
export function isTemplate(d: Data, values: Map<number, number>, loss: boolean) {
  const v = [...values.values()], first = values.keys().next().value
  return (loss ? ['loss', 'yield'] as const : ['rain', 'heat', 'green', 'river', 'other'] as const).some(k => first === d.years[0] && v.length === d.templates[k].length && v.every((x, i) => x === d.templates[k][i]))
}
/** A table of yields, by its header, where the page did not expect one or the header has another form than year,yield. */
export const isYieldHeader = (s: Sentence) => /(^|,)(yields?\b|ผลผลิต)/.test(String(s.values.got ?? ''))
/** The strongest sentence the cautions allow, and never more than that. A file that may hold yields is not judged at all. */
export type Verdict = 'yields' | 'worse' | 'better' | 'trend' | 'unsure' | 'luck' | 'beyondDrift' | 'onlyDrift'
export function verdict(cautions: Sentence[]): Verdict {
  const has = (id: string) => cautions.some(c => c.id === id)
  return has('likeYields') ? 'yields' : has('worse') ? 'worse' : has('aboveTrend') ? 'trend' : ['above', 'aboveNotJudged', 'aboveOwn', 'aboveOwnNotJudged'].some(has) ? 'better'
    // Clearly better than random years, but the range of the score is missing or reaches 0. Where index and loss drift together, even that may come from the drift
    : has('notBetter') && !has('likeRandom') && !has('likeRandomTries') ? has('trend') ? 'trend' : 'unsure' : 'luck'
}
/** The answer once the second result, without the drift, is known. It changes only what verdict() puts down to the drift. `low`: lower end of the range of the first result; `first`: its chance figure after all versions, because `better` alone does not say whether the first result was clear too. */
export const headline = (v: Verdict, low: number | null, how: Compared | null, first: number | null): Verdict => v !== 'trend' ? v : how === 'onlyDrift' ? 'onlyDrift' : how === 'same' || how === 'lower' || how === 'better' && clear(first) ? low !== null && low > 0 ? 'beyondDrift' : 'unsure' : v
/** Whether two files that cannot be scored together are put right in the loss file: the sentence names a year or the losses in it, or it is the shorter of the two. */
export const lossToCorrect = (id: Sentence['id'], index: Series, loss: Series) => ['zeroYield', 'zeroYields', 'noScore', 'noScoreYields', 'noGain', 'fullLoss', 'fullLosses', 'noLoss'].includes(id) || id === 'fewYears' && known(loss).size <= known(index).size
/** The caution that stands beside the answer in a short form: first what can turn the answer round, then what weakens it. The others are one tap away. */
export const URGENT = ['likeYields', 'mostlyShares', 'farLoss', 'farYield', 'farValue', 'neverPays', 'ownNever', 'ownAlways', 'noRandom', 'notJudged', 'aboveNotJudged', 'aboveOwnNotJudged', 'trend', 'fewLosses', 'shortRecord', 'above', 'aboveOwn'] as const
export const firstCaution = (cautions: Sentence[]) => URGENT.map(id => cautions.find(c => c.id === id)).find(c => c) ?? null
/** All that stands beside the answer. `better` and `beyondDrift` are praise, and `unsure` is what most numbers fitted on noise get, so there the condition on fitting always stands, once, after any more urgent caution; with own levels (`own`, because under `unsure` no caution tells) it is the one that names them. `beyondDrift` has already answered the caution on the drift. */
export const besideAnswer = (cautions: Sentence[], v: Verdict | null, own = false): Sentence[] => {
  const first = firstCaution(v === 'beyondDrift' ? cautions.filter(c => c.id !== 'trend') : cautions), condition = v === 'unsure' && own || cautions.some(c => c.id === 'aboveOwn' || c.id === 'aboveOwnNotJudged') ? 'aboveOwn' : 'above'
  return [...first ? [first] : [], ...(v === 'better' || v === 'beyondDrift' || v === 'unsure') && first?.id !== condition ? [{id: condition, values: {}} as Sentence] : []]
}
/** Own levels leave out the second result, so under `trend` the visitor is told how to get it. */
export const nextLines = (t: Text, v: Verdict, own: Levels | null) => t.nextText[v] + (v === 'trend' && own ? `\n${t.nextOwnLevels}` : '')
/** The yearly table, with the same columns as --out of the command. */
export const table = (e: Exact) => `year,index,loss_percent,payment_percent,worst${e.yields ? ',yield,expected_yield' : ''}\n${e.years.map((y, i) => `${y},${e.x[i]},${100 * e.loss[i]},${100 * e.pay[i]},${e.worst[i] ? 1 : 0}${e.yields ? `,${e.yields.yields.get(y)},${e.yields.usual.get(y)}` : ''}\n`).join('')}`
// A name goes into a line that people paste into a terminal: a name with a character that means something there is replaced
const quoted = (name: string, instead: string) => /["$`\\!%\r\n]|^-/.test(name) ? instead : /^[\w./-]+$/.test(name) ? name : `"${name}"`
export const command = (index: string, bad: Bad, loss: string | Place, tries: number, files: Data['files'], own: Levels | null = null) =>
  `python -m basisrisk test ${quoted(index, 'my_index.csv')} --bad ${bad} --loss ${typeof loss === 'string' ? quoted(loss, 'my_loss.csv') : `${files[loss.country]} --region ${quoted(loss.region, '')} --crop ${quoted(loss.crop, '')}`} --tries ${tries}${own ? ` --start=${own[0]} --full=${own[1]}` : ''}`
/** The years that get a label: every so many years, with at least `room` places between two of them. */
export function labelled(years: number[], every: number, room: number) {
  let last = -Infinity; return new Set(years.filter((y, i) => y % every === 0 && i - last >= room && (last = i, true)))
}
/** The two fields for the visitor's own payment levels: the levels, or what is wrong with them. */
export function readLevels(start: string, full: string, bad: Bad | ''): {own: Levels} | {wrong: 'empty' | 'number' | 'order'} {
  const parts = [start, full].map(s => s.trim()); if (parts.some(s => !s)) return {wrong: 'empty'}
  if (parts.some(s => !/^[+-]?(\d+(\.\d*)?|\.\d+)$/.test(s) || !Number.isFinite(Number(s)))) return {wrong: 'number'}
  const own: Levels = [Number(parts[0]), Number(parts[1])]; return (bad === 'low' ? own[1] > own[0] : own[1] < own[0]) ? {wrong: 'order'} : {own}
}
/** The lowest and highest of the levels that differ from year to year. */
export const spread = (levels: Levels[]) => [0, 1].map(k => { const v = levels.map(l => l[k]); return [Math.min(...v), Math.max(...v)] as const })
/** How many versions count after something was changed: the levels, or all that makes a version (see versionOf). A new one, chosen after a result was seen, is one more; one already seen is not. */
export const triesAfter = (tries: number, now: Levels | string | null, seen: ReadonlySet<string>) => seen.size && !seen.has(String(now)) ? Math.min(1e6, tries + 1) : tries
/** What makes one version: the values of the index, its bad side, the losses and the levels. The name of a file does not count, only what it holds. */
export const versionOf = (index: Map<number, number>, bad: Bad | '', loss: Map<number, number>, levels: Levels | null) => [[...index].join(), bad, [...loss].join(), String(levels)].join('|')
/** The first rows of the two files as the page pictures them: these names in the first row, or the file is refused. */
export const HEADS = {index: ['year', 'value'], loss: ['year', 'loss'], yield: ['year', 'yield']} as const
/** Two ways from a daily table to one number per year, July to October. The command is that of the page How to use; the formula stands beside a year in D2, with the dates in column A and the rain in column B. It counts the days with a value first: a missing day is not a dry day, so both ways leave such a year empty. A day of 900 mm or more is taken for a code and not counted, and a day given twice makes the count too high; both leave the year empty too. */
export const DAILY = {command: 'python -m basisrisk RAIN.csv --yearly my_index.csv --season 7-10 --index total', sheet: '=IF(COUNTIFS(A:A,">="&DATE(D2,7,1),A:A,"<="&DATE(D2,10,31),B:B,">=0",B:B,"<900")<>DATE(D2,10,31)-DATE(D2,7,1)+1,"",SUMIFS(B:B,A:A,">="&DATE(D2,7,1),A:A,"<="&DATE(D2,10,31)))'} as const
/** The same for monthly totals, one row per month: four months, each with a value. There is no upper limit here, because 900 mm in a month can be real. */
export const MONTHLY = '=IF(COUNTIFS(A:A,">="&DATE(D2,7,1),A:A,"<="&DATE(D2,10,31),B:B,">=0")<>4,"",SUMIFS(B:B,A:A,">="&DATE(D2,7,1),A:A,"<="&DATE(D2,10,31)))'
