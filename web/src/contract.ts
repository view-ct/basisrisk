// Same formulas as basisrisk/contract.py. x is dryness: larger means drier.
export function quantile(x: number[], q: number) { const s = [...x].sort((a, b) => a - b), p = (s.length - 1) * q, i = Math.floor(p); return s[i] + (p - i) * ((s[i + 1] ?? s[i]) - s[i]) }
export function terms(x: number[], qTrigger = .8, qExit = .95): [number, number] { const a = quantile(x, qTrigger), b = quantile(x, qExit); return [a, b > a ? b : a + 1e-9] }
export const payout = (x: number[], trigger: number, exit: number) => x.map(v => Math.min(1, Math.max(0, (v - trigger) / (exit - trigger))))
export function premium(pay: number[], k = .2) { const m = pay.reduce((a, b) => a + b, 0) / pay.length; return m + k * Math.sqrt(pay.reduce((a, b) => a + (b - m) ** 2, 0) / pay.length) }
// How many of the `bad` worst years the same number of payments would hit on average if the paid years were drawn at random.
export const byChance = (paid: number, bad: number, years: number) => paid * bad / years
