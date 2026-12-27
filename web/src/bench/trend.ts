// The slowly changing level of a yearly series: basisrisk/trend.py. The Python package is the reference: change it first, then this copy.
const SHARE = 2 / 3, ROUNDS = 2
const median = (v: number[]) => { const s = [...v].sort((a, b) => a - b), h = s.length >> 1; return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2 }
/** Straight lines fitted near each year of `at` (two thirds of the years, tricube weights), twice more with less weight for years far off. null with too few years. */
export function level(y: number[], years: number[], at = years): number[] | null {
  const weights = (from: number[]) => from.map(a => { const d = years.map(b => Math.abs(a - b)), reach = [...d].sort((p, q) => p - q)[Math.ceil(SHARE * years.length) - 1]; return d.map(v => Math.max(0, 1 - (v / reach) ** 3) ** 3) })
  const lines = (from: number[], near: number[][], robust: number[]) => from.map((a, i) => {
    let s0 = 0, s1 = 0, s2 = 0, t0 = 0, t1 = 0; years.forEach((b, k) => { const w = near[i][k] * robust[k], x = b - a; s0 += w; s1 += w * x; s2 += w * x * x; t0 += w * y[k]; t1 += w * x * y[k] })
    const det = s0 * s2 - s1 * s1; return det > 1e-9 * s0 * s0 ? (s2 * t0 - s1 * t1) / det : NaN
  })
  const top = Math.max(...y.map(Math.abs)), inside = weights(years); let robust = y.map(() => 1)
  for (let r = 0; r < ROUNDS; r++) { const now = lines(years, inside, robust); if (now.some(Number.isNaN)) return null; const e = y.map((v, i) => Math.abs(v - now[i])), m = 6 * median(e); robust = e.map(v => m > 1e-12 * top ? Math.max(0, 1 - (v / m) ** 2) ** 2 : 1) }
  const out = lines(at, at === years ? inside : weights(at), robust); return out.some(Number.isNaN) ? null : out
}
/** The level of each year, worked out without that year. */
export function expected(y: number[], years: number[]): number[] | null {
  const out: number[] = []; for (let t = 0; t < y.length; t++) { const rest = (v: number[]) => v.filter((_, i) => i !== t), one = level(rest(y), rest(years), [years[t]]); if (!one) return null; out.push(one[0]) }
  return out
}
