// The score of basisrisk/score.py and the cautions of basisrisk/bench.py. The Python package is the reference: change it first, then this copy.
// x is high = bad. Loss is a share from 0 to 1. Nothing here touches the page, so it also runs in a worker.
import {payout} from '../contract.ts'
import {farLosses, general, known, likeYields, mostlyShares, type Series, type Yields} from './read.ts'
import {Refused, type Id, type Sentence, type Values} from './words.ts'

const DRAWS = 10000, FURTHER = 500000
export const mean = (v: ArrayLike<number>) => { let s = 0; for (let i = 0; i < v.length; i++) s += v[i]; return s / v.length }
/** The sum in numpy's order: eight running sums, long lists in halves. The last bit decides how a figure such as 8.05 is rounded in a sentence. */
function sum(v: number[]): number {
  if (v.length < 8) return v.reduce((a, b) => a + b, 0)
  if (v.length > 128) { const h = Math.floor(v.length / 2), cut = h - h % 8; return sum(v.slice(0, cut)) + sum(v.slice(cut)) }
  const r = v.slice(0, 8), whole = v.length - v.length % 8; for (let i = 8; i < whole; i++) r[i % 8] += v[i]
  return v.slice(whole).reduce((a, b) => a + b, r[0] + r[1] + (r[2] + r[3]) + (r[4] + r[5] + (r[6] + r[7])))
}
const without = (v: number[], i: number) => v.filter((_, k) => k !== i)

/** numpy's quantile, step by step: from the middle on it counts back from the upper value. A payment starts above this value, so the last digit matters. */
export function quantileSorted(s: ArrayLike<number>, q: number) {
  const p = (s.length - 1) * q, i = Math.floor(p), t = p - i, a = s[i], b = s[Math.min(i + 1, s.length - 1)]
  return t >= .5 ? b - (b - a) * (1 - t) : a + (b - a) * t
}
const quantile = (v: ArrayLike<number>, q: number) => quantileSorted(Float64Array.from(v).sort(), q)
/** Where payment starts and where it is full, in the unit of the index. */
export type Levels = [start: number, full: number]
/** Trigger and exit of each year, from the other years. */
const judgedTerms = (x: number[]) => x.map((_, i): Levels => {
  const o = without(x, i), trigger = quantile(o, .8), q = quantile(o, .95), exit = q > trigger ? q : trigger + 1e-9
  if (!(exit > trigger)) throw new Refused('tooLarge')   // above about 10 million the tiny step is lost in rounding
  return [trigger, exit]
})
export const judgedPayments = (x: number[], terms = judgedTerms(x)) => x.map((v, i) => payout([v], ...terms[i])[0])
/** Payment at the levels of a contract, the same in every year. Two equal levels mean all or nothing, and a value exactly at the level pays. */
export const fixedPayment = (v: number, bad: 'low' | 'high', [start, full]: Levels) => { const s = bad === 'high' ? 1 : -1; return start === full ? Number(s * v >= s * full) : payout([s * v], s * start, s * full)[0] }
/** Loss above the 80th percentile of the other years' loss. */
export const ceilingPayments = (loss: number[]) => loss.map((v, i) => Math.max(0, v - quantile(without(loss, i), .8)))

/** What a year with this wealth is worth to someone who fears losses (CRRA with rho 2). NaN when a year leaves nothing. */
function certain(n: number, wealth: (i: number) => number) { let s = 0; for (let i = 0; i < n; i++) { const w = wealth(i); if (!(w > 0)) return NaN; s += 1 / w } return n / s }
/** Gain of the index and of the ceiling over no insurance, at the same premium, over the years in `at`. */
export function gains(pay: ArrayLike<number>, loss: ArrayLike<number>, ceiling: ArrayLike<number>, at: ArrayLike<number>): [number, number] {
  const n = at.length; let mp = 0, prem = 0
  for (let i = 0; i < n; i++) { mp += pay[at[i]]; prem += ceiling[at[i]] }
  mp /= n; prem /= n
  const s = mp > 0 ? prem / mp : 0, cost = mp > 0 ? prem : 0, none = certain(n, i => 1 - loss[at[i]])
  return [certain(n, i => 1 - loss[at[i]] + s * pay[at[i]] - cost) - none, certain(n, i => 1 - loss[at[i]] + ceiling[at[i]] - prem) - none]
}
const everyYear = (n: number) => Array.from({length: n}, (_, i) => i)

/** The score of the loss itself, used as the index. null if it cannot be worked out. */
export function perfectScore(loss: number[]) {
  const pay = judgedPayments(loss); if (!pay.some(v => v > 0)) return null
  const [a, b] = gains(pay, loss, ceilingPayments(loss), everyYear(loss.length)); return Number.isNaN(a) || !(b > 1e-12) ? null : a / b
}
/** How far the premium can rise above the average payment (0.25 = 25%) before the contract is no better than no insurance. null if there is no gain even without an addition. */
export function largestAddition(pay: number[], loss: number[], ceiling: number[]) {
  const n = loss.length, prem = sum(ceiling) / n, mp = sum(pay) / n; if (!(mp > 0)) return null
  const none = certain(n, i => 1 - loss[i]), better = (add: number) => certain(n, i => 1 - loss[i] + pay[i] * prem / mp - prem * (1 + add)) - none > 1e-12   // a year that leaves nothing gives NaN: not better
  if (!better(0)) return null
  let low = 0, high = 1; while (better(high)) { low = high; high *= 2 }
  for (let k = 0; k < 60; k++) { const mid = (low + high) / 2; if (better(mid)) low = mid; else high = mid }
  return low
}
/** The k years with the largest loss, 20% of the years. Ties go to the earlier year. */
export function worstYears(loss: number[]) {
  const k = Math.floor(.2 * loss.length + .5), first = everyYear(loss.length).sort((i, j) => loss[j] - loss[i] || i - j).slice(0, k), out = loss.map(() => false)
  for (const i of first) out[i] = true
  return out
}

/** Random whole numbers with a fixed start (sfc32), the same in every browser. */
function random(seed: number) {
  let a = 0x9e3779b9, b = 0x243f6a88, c = seed | 0, d = 1
  const next = () => { const t = (a + b | 0) + d | 0; d = d + 1 | 0; a = b ^ b >>> 9; b = c + (c << 3) | 0; c = (c << 21 | c >>> 11) + t | 0; return t >>> 0 }
  for (let i = 0; i < 20; i++) next()
  return (below: number) => Math.floor(next() / 4294967296 * below)
}

export type Exact = ReturnType<typeof exact>
/** What the random part needs of a result. */
export type Scored = Pick<Exact, 'pay' | 'loss' | 'ceiling' | 'rib'>
export type Chance = {low: number | null, high: number | null, randomMean: number | null, random95: number | null, randomP: number | null}

/** The part that needs chance: resampled years for the interval, the same payments in random years for the comparison. About as long as everything else on the page together, so it runs in a worker (worker.ts). */
export function chance({pay, loss, ceiling, rib}: Scored, tries: number, seed = 1): Chance {
  const n = pay.length, few = .01 * DRAWS, scores = new Float64Array(DRAWS); let use = 0, at = new Int32Array(n), below = random(2 * seed)
  for (let k = 0; k < DRAWS; k++) { for (let i = 0; i < n; i++) at[i] = below(n); const [a, b] = gains(pay, loss, ceiling, at); if (b > 1e-12 && !Number.isNaN(a)) scores[use++] = a / b }
  let low = null, high = null
  if (DRAWS - use <= few) { const s = scores.slice(0, use).sort(); low = quantileSorted(s, .025); high = quantileSorted(s, .975) }
  // moving the payments changes neither their mean nor the ceiling, so only one sum is left for each order
  const all = everyYear(n), prem = mean(ceiling), mp = mean(pay), s = mp > 0 ? prem / mp : 0, cost = mp > 0 ? prem : 0, best = gains(pay, loss, ceiling, all)[1], none = certain(n, i => 1 - loss[i])
  const left = Float64Array.from(loss, v => 1 - v), moved = Float64Array.from(pay, v => s * v - cost); below = random(2 * seed + 1)
  const order = () => { for (let i = n - 1; i > 0; i--) { const j = below(i + 1), v = moved[i]; moved[i] = moved[j]; moved[j] = v } let sum = 0; for (let i = 0; i < n; i++) { const w = left[i] + moved[i]; if (!(w > 0)) return NaN; sum += 1 / w } return (n / sum - none) / best }
  let counted = 0, reached = 0
  for (let k = 0; k < DRAWS; k++) { const r = order(); if (Number.isNaN(r)) continue; scores[counted++] = r; if (r >= rib - 1e-12) reached++ }
  if (DRAWS - counted > few) return {low, high, randomMean: null, random95: null, randomP: null}
  const kept = scores.slice(0, counted).sort(), randomMean = mean(kept), random95 = quantileSorted(kept, .95)
  if (tries > 1) for (let k = 0; k < FURTHER; k++) { const r = order(); if (Number.isNaN(r)) continue; counted++; if (r >= rib - 1e-12) reached++ }
  return {low, high, randomMean, random95, randomP: (1 + reached) / (counted + 1)}
}
/** Chance that the best of `tries` useless indices scores this high. */
export const chanceOfTries = (p: number, tries: number) => 1 - (1 - p) ** tries
/** The chance figure after all versions tried, null where there is none. */
export const afterTries = (c: Chance, tries: number) => c.randomP === null ? null : chanceOfTries(c.randomP, tries)

export function ranks(v: number[]) { const s = [...v].sort((a, b) => a - b); return v.map(x => (s.indexOf(x) + s.lastIndexOf(x)) / 2) }
export function correlation(a: number[], b: number[]) { const p = mean(a), q = mean(b); let ab = 0, aa = 0, bb = 0; a.forEach((v, i) => { ab += (v - p) * (b[i] - q); aa += (v - p) ** 2; bb += (b[i] - q) ** 2 }); return ab / Math.sqrt(aa * bb) }
/** Index and loss both rise or both fall with the calendar year. */
export function bothFollowYears(x: number[], loss: number[], years: number[]) {
  const same = (v: number[]) => v.every(w => w === v[0]); if (same(x) || same(loss)) return false
  const [a, b] = [x, loss].map(v => correlation(ranks(v), ranks(years))); return Math.min(Math.abs(a), Math.abs(b)) > .3 && a * b > 0
}
/** Values more than ten interquartile ranges from the median. */
function farValues(years: number[], v: number[]) {
  const [low, mid, high] = [.25, .5, .75].map(q => quantile(v, q)); return high > low ? years.map((y, i) => [y, v[i]]).filter(([, x]) => Math.abs(x - mid) > 10 * (high - low)) : []
}

/** Everything that needs no chance. Refuses what the command refuses. index = value by year, loss = percent by year; `yields` where the loss was worked out from them. */
export function exact(index: Series, lossPercent: Series, bad: 'low' | 'high', own: Levels | null = null, yields: Yields | null = null) {
  if (own && (bad === 'low' ? own[1] > own[0] : own[1] < own[0])) throw new Refused(bad === 'low' ? 'levelsLow' : 'levelsHigh', {start: general(own[0]), full: general(own[1])})
  const every = [...new Set([...index.keys(), ...lossPercent.keys()])].sort((a, b) => a - b), values = known(index), record = known(lossPercent), years = [...values.keys()].filter(y => record.has(y)), T = years.length
  if (T < 10) throw new Refused('fewYears', {years: T})
  const x = years.map(y => values.get(y)!), percent = years.map(y => record.get(y)!), loss = percent.map(v => v / 100)
  const zero = yields ? years.filter(y => yields.yields.get(y) === 0) : []; if (zero.length) throw new Refused(zero.length === 1 ? 'zeroYield' : 'zeroYields', {years: zero.join(', ')})
  const whole = yields ? [] : years.filter(y => record.get(y) === 100); if (whole.length) throw new Refused(whole.length === 1 ? 'fullLoss' : 'fullLosses', {years: whole.join(', ')})
  if (x.every(v => v === x[0])) throw new Refused('constant')
  const high = bad === 'high' ? x : x.map(v => -v), terms = own ? null : judgedTerms(high), pay = own ? x.map(v => fixedPayment(v, bad, own)) : judgedPayments(high, terms!), ceiling = ceilingPayments(loss), worst = worstYears(loss), [a, b] = gains(pay, loss, ceiling, everyYear(T))
  if (!(b > 1e-12)) throw new Refused(yields ? 'noScoreYields' : loss.every(v => v === 0) ? 'noLoss' : 'noScore')
  if (Number.isNaN(a)) { const i = loss.indexOf(Math.max(...loss)); throw new Refused('noGain', {loss: general(percent[i]), year: years[i]}) }
  const all = [...record.keys()], worstOfAll = worstYears([...record.values()]), badYears = all.filter((_, i) => worstOfAll[i])
  const paid = pay.filter(v => v > 0).length, k = worst.filter(Boolean).length, hits = pay.filter((v, i) => v > 0 && worst[i]).length, total = pay.reduce((p, q) => p + q, 0)
  const levels = terms ? terms.map(([a, b]): Levels => bad === 'high' ? [a, b] : [-a, -b]) : years.map(() => own!)
  return {years, x, loss, pay, own, yields, levels, equalLevels: terms ? terms.filter(([a, b]) => Math.abs(b - a) <= 1e-8).length : 0, ceiling, worst, rib: a / b, room: largestAddition(pay, loss, ceiling), roomTop: largestAddition(ceiling, loss, ceiling), premium: mean(pay), paid, hits, worstCount: k, chanceHits: paid * k / T, moneyOutside: total > 0 ? pay.filter((_, i) => !worst[i]).reduce((p, q) => p + q, 0) / total : null,
    perfect: perfectScore(loss), noIndex: every.filter(y => !values.has(y)), noLoss: [...values.keys()].filter(y => !record.has(y)), badOfRecord: badYears.length, unjudged: badYears.filter(y => !values.has(y)).length,
    trend: bothFollowYears(high, loss, years), far: farValues(years, x), used: new Map(years.map((y, i) => [y, percent[i]])) as Series}
}

/** Python's {x:.1f} for x from 0 on. It rounds an exact half such as 67.25 to the even digit, toFixed rounds it up. */
const one = (v: number) => (v * 4) % 4 === 1 ? (v - .05).toFixed(1) : v.toFixed(1)
/** Python's {x:+.3f} */
const signed = (v: number) => { const s = v.toFixed(3); return s.startsWith('-') ? s : `+${s}` }
/** Every caution and note of the command for this result, in its order. country = one of the country files that come with the project. */
export function cautions(e: Exact, c: Chance, tries: number, country: boolean): {cautions: Sentence[], real: Sentence[], notes: Sentence[]} {
  const out: Sentence[] = [], notes: Sentence[] = [], T = e.years.length, {unjudged, badOfRecord: bad} = e
  const add = (id: Id, values: Values = {}) => { out.push({id, values}) }, note = (id: Id, values: Values = {}) => { notes.push({id, values}) }
  if (unjudged) add('notJudged', {unjudged, bad})
  if (T < 30) add('shortRecord', {years: T})
  if (e.loss.some((v, i) => e.worst[i] && v === 0)) add('fewLosses', {years: e.loss.filter(v => v > 0).length})
  for (const [year, value] of e.far) add('farValue', {year, value: general(value)})
  if (e.yields) for (const [year, value] of farValues([...e.yields.yields.keys()], [...e.yields.yields.values()])) add('farYield', {year, value: general(value)})
  else {
    out.push(...farLosses(e.used))
    if (!country && mostlyShares(e.used)) add('mostlyShares')
    if (!country && likeYields(e.used)) add('likeYields')
  }
  if (e.own && !e.paid) add('ownNever')
  else if (e.own && e.paid === T) add('ownAlways')
  else if (!e.paid) add('neverPays')
  const p = c.randomP === null ? null : chanceOfTries(c.randomP, tries)
  if (p === null) add('noRandom')
  const percent = (v: number) => v < .01 ? 'less than 1%' : `about ${(100 * v).toFixed(0)}%`, top = percent(e.roomTop!)   // there is a gain, or exact() had refused
  if (e.room === null) add('realPremium', {top}); else add('realPremiumBoth', {top, own: percent(e.room)})
  if (c.high !== null && c.high < 0) add('worse')
  else if (c.low === null || c.low <= 0) add('notBetter')
  if (p === null || p > .05) tries === 1 ? add('likeRandom') : add('likeRandomTries', {tries})
  if (e.trend) add('trend')
  if (c.low !== null && c.low > 0 && p !== null && p <= .05) e.trend ? add('aboveTrend') : unjudged ? add(e.own ? 'aboveOwnNotJudged' : 'aboveNotJudged', {unjudged, bad}) : add(e.own ? 'aboveOwn' : 'above')
  const real: Sentence[] = []
  if (e.own) {
    const at = everyYear(T).filter(i => e.worst[i]), pc = (v: number) => one(100 * v)
    real.push({id: 'notEnough', values: {}}, {id: 'reallyPays', values: {average: pc(sum(e.pay) / T), worst: at.length, paid: pc(sum(at.map(i => e.pay[i])) / at.length), lost: pc(sum(at.map(i => e.loss[i])) / at.length)}},
      ...at.sort((i, j) => e.loss[j] - e.loss[i]).map(i => ({id: 'worstYear' as const, values: {year: e.years[i], lost: pc(e.loss[i]), paid: pc(e.pay[i])}})))
  }
  tries === 1 ? note('oneTry') : note('tries', {tries})
  note('alsoVersions'); note('fitted'); note('independentTries'); note('independentYears'); note('tuned')
  if (e.own) { note('levelsChosen'); note('ownLevels') } else note('otherYears')
  if (e.perfect !== null) note(e.own ? 'lossItselfOwn' : 'lossItself', {score: signed(e.perfect)})
  if (e.paid) note('cover', {cover: one(100 * (sum(e.ceiling) / T) / (sum(e.pay) / T))})
  if (c.low !== null) note('interval')
  if (p === null || p > .05 || c.low === null || c.low <= 0) note('fewBad')
  note('risk')
  if (country) { note('region'); note('readSource') }
  return {cautions: out, real, notes}
}
