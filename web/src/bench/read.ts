// Reads a yearly file as basisrisk/userdata.py does: the same files are accepted and refused, with the same sentence. Change the Python first, then this copy.
import {expected} from './trend.ts'
import {Refused, type Id, type Sentence, type Values} from './words.ts'

/** Value by year, in the order of the years. NaN = the cell was empty. */
export type Series = Map<number, number>
type Row = [line: number, key: string, text: string]

const CODES = [-99.9, -99.99, -999, -999.9, -999.99, -9999, -9999.9, -32768, -99999, -8888, -32767, -9999.99, -9999000]
const LOW_CODES = [-9, -9.9, -9.99, -88, -99]                                                    // codes when every other value is 0 or more
const YEARLY_HIGH = [99, 99.9, 99.99], HIGH_CODES = [999, 999.9, 999.99, 9999, 9999.9, 9999.99, 99999, ...YEARLY_HIGH]   // codes when far above every other value
const WORDS = ['na', 'n/a', '#n/a', 'nan', 'null', 'none', '-'], HUGE = 1e15
const refuse = (id: Id, values: Values = {}): never => { throw new Refused(id, values) }

// Python's white space and line ends, which are not quite those of JavaScript
const SPACE = '[\\t-\\r\\x1c- \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000]+', EDGES = new RegExp(`^${SPACE}|${SPACE}$`, 'g')
const strip = (s: string) => s.replace(EDGES, '')
function splitLines(text: string) { const l = text.split(/\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]/); if (l[l.length - 1] === '') l.pop(); return l }

/** One line of a CSV file, as Python's csv module splits it: quotes count only at the start of a cell. */
function split(line: string, separator: string) {
  const cells: string[] = []; let cell = '', state: 'start' | 'plain' | 'quoted' | 'closing' = 'start'
  const end = () => { if ([...cell].length > 131072) refuse('longCell'); cells.push(strip(cell)); cell = '' }
  for (const c of line) {
    if (state === 'quoted') { if (c === '"') state = 'closing'; else cell += c }
    else if (c === separator) { end(); state = 'start' }
    else if (c === '"' && state === 'start') state = 'quoted'
    else if (c === '"' && state === 'closing') { cell += c; state = 'quoted' }
    else { cell += c; state = 'plain' }
  }
  end(); return cells
}

function open(bytes: Uint8Array, file: string) {
  let text = ''
  try { text = new TextDecoder('utf-8', {fatal: true}).decode(bytes) } catch { refuse('notText', {file}) }
  if (text.includes('\0')) refuse('notText', {file})
  const lines = splitLines(text), first = lines[0] ?? '', separator = first.includes(';') ? ';' : ','
  return {lines, separator, header: strip(first) ? split(first, separator).map(c => c.toLowerCase()).join(',') : ''}
}
function* rows(lines: string[], separator: string): Generator<Row> {
  for (let i = 1; i < lines.length; i++) {
    if (!strip(lines[i])) continue
    const cells = split(lines[i], separator)
    if (cells.length !== 2) refuse('columns', {n: i + 1})
    yield [i + 1, cells[0], cells[1]]
  }
}
const needRows = (lines: string[]) => { if (!lines.slice(1).some(l => strip(l))) refuse('noRows') }

function number(n: number, text: string) {
  if (text === '') return NaN
  if (WORDS.includes(text.toLowerCase())) refuse('word', {n, text})
  if (!isNumber(text)) {
    const rest = strip(text.slice(0, -1))
    if (text.endsWith('%') && isNumber(rest)) refuse('percentSign', {n, text, write: rest})
    if (/^[+-]?[0-9]{1,3}(,[0-9]{3})+\.[0-9]+$/.test(text)) refuse('thousandsComma', {n, text, write: text.replaceAll(',', '')})
    refuse('number', {n})
  }
  return Number(text)
}
const isNumber = (text: string) => /^[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?$/.test(text) && Number.isFinite(Number(text))
function year(n: number, text: string) {
  if (!/^[0-9]{4}$/.test(text)) refuse('badYear', {n})
  const y = Number(text)
  if (y >= 2300 && y <= 2700) refuse('buddhist', {n, year: text, write: y - 543})
  if (y < 1800 || y > 2100) refuse('yearRange', {n, year: text})
  return y
}
function series(from: Iterable<Row>, check: (n: number, v: number, text: string) => void): Series {
  const out: Series = new Map()
  for (const [n, key, text] of from) {
    const y = year(n, key), v = number(n, text); check(n, v, text)
    if (out.has(y)) refuse('twice', {n})
    out.set(y, v)
  }
  return new Map([...out].sort((a, b) => a[0] - b[0]))
}

/** A point that separates thousands: every value with a point looks like 1.192, the others are whole and below 1000. */
function thousands(all: Row[]) {
  const point = all.filter(r => r[2].includes('.')), whole = all.map(r => r[2]).filter(t => t && !t.includes('.'))
  if (point.length && point.every(r => /^[1-9][0-9]{0,2}\.[0-9]{3}$/.test(r[2])) && whole.length && whole.every(t => /^[0-9]{1,3}$/.test(t)) && whole.some(t => Number(t) >= 100))
    refuse('thousands', {n: point[0][0], text: point[0][2], write: point[0][2].replaceAll('.', '')})
}
/** Some numbers are codes only beside the others. */
function codesByContext(cells: [number, number, string][], high = HIGH_CODES) {
  const either = (v: number) => LOW_CODES.includes(v) || high.includes(v), others = cells.map(c => c[1]).filter(v => !Number.isNaN(v) && !either(v))
  if (!others.length) return
  const noneBelow = others.every(v => v >= 0), big = others.reduce((m, v) => Math.max(m, Math.abs(v)), 0)
  for (const [n, v, text] of cells) if ((LOW_CODES.includes(v) && noneBelow) || (either(v) && Math.abs(v) > 2 * big)) refuse('code', {n, text})
}

/** The index: a year,value file. A daily date,mm file is refused as such, without looking at its rows. */
export function readIndex(bytes: Uint8Array, file: string): Series {
  const {lines, separator, header} = open(bytes, file)
  if (header !== 'year,value' && header !== 'date,mm') refuse('header', {header: 'year,value', got: header})
  needRows(lines)
  if (header === 'date,mm') refuse('daily')
  const all = [...rows(lines, separator)], cells: [number, number, string][] = []
  if (lines[0].includes(';')) thousands(all)
  const out = series(all, (n, v, text) => { if (CODES.includes(v) || Math.abs(v) >= HUGE) refuse('code', {n, text}); cells.push([n, v, text]) })
  codesByContext(cells); return out
}
/** Loss in percent: a year,loss file. */
export function readLoss(bytes: Uint8Array, file: string): Series {
  const {lines, separator, header} = open(bytes, file)
  if (header !== 'year,loss') refuse('lossHeader', {got: header})
  needRows(lines)
  const out = series(rows(lines, separator), (n, v) => { if (v < 0 || v > 100) refuse('lossRange', {n}) }), top = Math.max(0, ...known(out).values())
  if (top > 0 && top <= 1) refuse('shares')
  return out
}

/** What a file of yields gives: the yield, the yield the other years suggest, and the loss in percent, over the years with a yield. */
export type Yields = {yields: Series, usual: Series, loss: Series, /** The years whose cell was empty; the three series leave them out. */ empty: number[]}
/** The first row of a file in small letters; empty where it cannot be read. */
export const headerOf = (bytes: Uint8Array) => { try { return open(bytes, '').header } catch { return '' } }
/** Yields per area: a year,yield file. The loss is how far the yield falls short of the level the other years suggest. */
export function readYields(bytes: Uint8Array, file: string): Yields {
  const {lines, separator, header} = open(bytes, file)
  if (header !== 'year,yield') refuse('header', {header: 'year,yield', got: header})
  needRows(lines)
  const all = [...rows(lines, separator)], cells: [number, number, string][] = []
  if (lines[0].includes(';')) thousands(all)
  const read = series(all, (n, v, text) => { if (CODES.includes(v) || Math.abs(v) >= HUGE) refuse('code', {n, text}); if (v < 0 && !LOW_CODES.includes(v)) refuse('negativeYield', {n}); cells.push([n, v, text]) }), yields = known(read)
  codesByContext(cells, HIGH_CODES.filter(v => !YEARLY_HIGH.includes(v)))
  if (yields.size < 15) refuse('fewYields', {years: yields.size})
  const years = [...yields.keys()], y = [...yields.values()], level = expected(y, years); if (!level) return refuse('noLevel')
  const s = [...y].sort((a, b) => a - b), h = s.length >> 1, middle = s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2, none = level.findIndex(v => v <= 1e-9 * middle)
  if (none >= 0) refuse('zeroLevel', {year: years[none]})
  const loss = y.map((v, i) => { const l = 100 * Math.max(0, 1 - v / level[i]); return l < 1e-7 ? 0 : l }), of = (v: number[]): Series => new Map(years.map((a, i) => [a, v[i]]))
  return {yields, usual: of(level), loss: of(loss), empty: [...read.keys()].filter(a => !yields.has(a))}
}

/** The years that have a value. */
export const known = (s: Series): Series => new Map([...s].filter(([, v]) => !Number.isNaN(v)))

/** Python's {x:g}: six significant digits, no zeros at the end. */
export function general(x: number) {
  if (x === 0) return Object.is(x, -0) ? '-0' : '0'
  const [digits, power] = x.toExponential(5).split('e'), p = Number(power)
  if (p < -4 || p >= 6) return `${digits.replace(/\.?0+$/, '')}e${p < 0 ? '-' : '+'}${String(Math.abs(p)).padStart(2, '0')}`
  const s = x.toFixed(5 - p); return s.includes('.') ? s.replace(/\.?0+$/, '') : s
}

/** Losses of 99, 99.9 or 99.99 percent far above the others, in the years that are used. */
export function farLosses(loss: Series): Sentence[] {
  const percent = [...known(loss)].map(([y, v]) => [y, Number(v.toFixed(6))]), other = percent.map(p => p[1]).filter(v => !YEARLY_HIGH.includes(v)), most = Math.max(...other)
  return other.length ? percent.filter(([, v]) => YEARLY_HIGH.includes(v) && v > 2 * most).map(([y, v]) => ({id: 'farLoss', values: {year: y, value: general(v)}})) : []
}
/** Nearly all losses look like shares and one or a few like percent. */
export function mostlyShares(loss: Series) { const v = [...known(loss).values()].filter(x => x > 0); return v.length >= 10 && Math.max(...v) > 1 && v.filter(x => x <= 1).length / v.length >= .9 }
/** The smallest loss is more than half the usual one, as in a record of yields. */
export function likeYields(loss: Series) { const v = [...known(loss).values()].sort((a, b) => a - b), m = v.length >> 1; return v.length >= 10 && v[0] > .5 * (v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2) }
