// Every figure of the teaching mode, worked out from one province's data with the functions of contract.ts. The contract is total rain of July-October from CHIRPS.
import type {Province} from 'virtual:provinces'
import {byChance, payout, premium, terms} from './contract.ts'

const START = .8, FULL = .95, LOADING = .2
export function figures(p: Province) {
  const {rain, index} = p.datasets.chirps, mm = index.total.value, n = mm.length, x = mm.map(v => -v), [t, e] = terms(x, START, FULL), pay = payout(x, t, e), trigger = -t, exit = -e
  const average = pay.reduce((a, b) => a + b, 0) / n, whole = premium(pay, LOADING), best = (of: number[], score: (k: number) => number) => of.reduce((a, b) => score(b) > score(a) ? b : a), all = pay.map((_, k) => k), bad = all.filter(k => p.worst9[k])
  // the example is the worst-loss year whose payment is nearest to half; the missed year is the largest loss without a payment
  const year = best(bad.filter(k => pay[k] > 0 && pay[k] < 1), k => -Math.abs(pay[k] - .5)), miss = best(bad.filter(k => !pay[k]), k => p.loss[k])
  return {rain: rain[year], mm, pay, loss: p.loss, years: p.years, order: [...all].sort((a, b) => mm[a] - mm[b]), trigger, exit, average, extra: whole - average, premium: whole, sd: (whole - average) / LOADING, year, miss, driest: best(all, k => -mm[k]), worst: best(all, k => p.loss[k]), paid: pay.filter(q => q > 0).length, hit: bad.filter(k => pay[k] > 0).length, bad: bad.length, chance: byChance(pay.filter(q => q > 0).length, bad.length, n), share: 100 * (1 - START), few: 100 * (1 - FULL), part: 100 * LOADING}
}
export type Figures = ReturnType<typeof figures>
// the words for {name} in lesson-text.ts
export function words(f: Figures, place: string, name: (year: number) => string): Record<string, string> {
  const one = (v: number) => v.toFixed(1), y = (k: number) => name(f.years[k]), pc = (v: number) => one(100 * v)
  return {place, n: `${f.years.length}`, year: y(f.year), rain: one(f.mm[f.year]), driest: y(f.driest), driestRain: one(f.mm[f.driest]), driestLoss: one(f.loss[f.driest]), worst: y(f.worst), worstLoss: one(f.loss[f.worst]), share: f.share.toFixed(0), few: f.few.toFixed(0), part: f.part.toFixed(0), trigger: one(f.trigger), exit: one(f.exit), paid: `${f.paid}`, middle: one((f.trigger + f.exit) / 2), below: one(f.trigger - f.mm[f.year]), gap: one(f.trigger - f.exit), pay: (100 * f.pay[f.year]).toFixed(0), average: pc(f.average), extra: pc(f.extra), premium: pc(f.premium), sd: pc(f.sd), miss: y(f.miss), missRain: one(f.mm[f.miss]), missLoss: one(f.loss[f.miss]), bad: `${f.bad}`, hit: `${f.hit}`, chance: one(f.chance)}
}
export const fill = (s: string, w: Record<string, string>) => s.replace(/\{(\w+)\}/g, (_, k) => w[k])
