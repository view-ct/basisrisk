// Reads results/results_table.csv, the table code/results_table.py writes. Names and sources may hold commas, so cells may stand in quotation marks
export type Row = {name: string, score: number, low: number, high: number, paid: number, hits: number, chance: number, tries: number | null}
const cells = (line: string) => [...line.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(m => m[1] !== undefined ? m[1].replaceAll('""', '"') : m[2])
/** The indices, in the order of the file; the two reference lines, 0 and 1, have no range and are left out. `tries` is null for the rows the others are compared with. */
export function rows(csv: string): Row[] {
  const [head, ...lines] = csv.replace(/\r/g, '').trim().split('\n').map(cells), at = (c: string) => { const i = head.indexOf(c); if (i < 0) throw new Error(`no column ${c}`); return i }
  const [name, score, low, high, paid, hits, chance, tries] = ['name', 'RIB', '95% low', '95% high', 'paid', 'hits', 'chance', 'tries'].map(at)
  return lines.filter(l => l[low] !== '').map(l => { const n = (i: number) => { const v = Number(l[i]); if (l[i] === '' || !Number.isFinite(v)) throw new Error(`${l[name]}: ${l[i]} is no number`); return v }
    return {name: l[name], score: n(score), low: n(low), high: n(high), paid: n(paid), hits: n(hits), chance: n(chance), tries: l[tries] === 'baseline' ? null : n(tries)} })
}
/** One figure with a real minus sign and always two decimals. */
export const signed = (v: number) => { const s = (Math.round(Math.abs(v) * 100 + 1e-6) / 100).toFixed(2); return Number(s) === 0 ? s : (v < 0 ? '−' : '+') + s }
