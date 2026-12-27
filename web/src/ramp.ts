// Fixed scales, the same for all years and all datasets. season: July-October rain, week: rain in one 5-day period (mm)
export const SCALE = {season: [500, 1500], week: [0, 150]} as const
const S = [[254, 240, 200], [186, 222, 190], [95, 183, 196], [44, 119, 180], [24, 54, 118]]
export function ramp(mm: number, [lo, hi]: readonly [number, number]) { const t = Math.min(.9999, Math.max(0, (mm - lo) / (hi - lo))) * 4, i = Math.floor(t), f = t - i; return S[i].map((v, k) => Math.round(v + (S[i + 1][k] - v) * f)) }
// Loss classes of the country map, fixed for all years: from 0, 5, 10, 20 and 30% of the planted area
export const LOSS: [number, string][] = [[0, '#fdebd0'], [5, '#f9c58d'], [10, '#ee934f'], [20, '#cf5a24'], [30, '#8c2d10']]
export const NONE = '#dfe3e7' // province without data
export const lossColour = (v: number) => LOSS.filter(([from]) => v >= from).at(-1)![1]
export const gradient = `linear-gradient(90deg,${S.map(c => `rgb(${c.join()})`).join()})`
