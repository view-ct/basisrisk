// The example of the twelve fields: twelve made-up seasons and one line. Pay whenever the rain is below the line, then see in which years the harvest was bad
export const RAIN = [210, 95, 240, 130, 180, 88, 260, 150, 105, 220, 140, 190]
/** The years with a bad harvest, counted from 0. Rain does not explain all of them: no line gets every one right without also paying in a good year. */
export const BAD = [1, 4, 8, 9]
export const MIN = 80, MAX = 270, STEP = 5, START = 120
export type Mark = 'right' | 'wrong' | 'missed' | 'none'
export const paid = (line: number) => RAIN.map(mm => mm < line)
export const marks = (line: number): Mark[] => paid(line).map((p, k) => BAD.includes(k) ? p ? 'right' : 'missed' : p ? 'wrong' : 'none')
/** Bad years that were paid, and how many it would be if the same number of payments fell on random years: paid years x bad years / years, as in the test itself. */
export function score(line: number) { const n = paid(line).filter(Boolean).length; return {right: marks(line).filter(m => m === 'right').length, bad: BAD.length, luck: n * BAD.length / RAIN.length} }
/** Out of 100 times, how often the same number of payments in random years reaches at least as many bad years. Counted exactly, for a line chosen before the harvest was seen. */
export function byLuck(line: number) {
  const n = paid(line).filter(Boolean).length, years = RAIN.length, bad = BAD.length, ways = (a: number, b: number): number => b < 0 || b > a ? 0 : b === 0 ? 1 : ways(a - 1, b - 1) * a / b
  let sum = 0; for (let j = score(line).right; j <= bad; j++) sum += ways(bad, j) * ways(years - bad, n - j)
  return {percent: Math.round(100 * sum / ways(years, n)), tells: n > 0 && n < years}
}
