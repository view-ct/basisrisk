// Loads the files of dist/data/ (made by page-data.ts) as classic scripts, each once. Each file calls one of the functions put on window below.
import type {lesson} from './lesson-text'
import {first, type Around, type Country, type Ds, type Province} from 'virtual:provinces'
const provinces: Record<string, Province> = {[first.slug]: first}, packs: Record<string, Record<Ds, Record<string, string>>> = {}, files: Record<string, Promise<void>> = {}
const all: {map?: Country, around?: Around, loss?: Record<string, number[]>, lesson?: typeof lesson} = {}
Object.assign(window, {rainCountry: (c: Country) => { all.map = c }, rainNeighbours: (a: Around) => { all.around = a }, rainLoss: (l: Record<string, number[]>) => { all.loss = l }, rainLesson: (t: typeof lesson) => { all.lesson = t }, rainProvince: (p: Province) => { provinces[p.slug] = p }, rainMap: (slug: string, p: any) => { const q: any = packs[slug] ??= {} as any; for (const d in p) q[d] = {...q[d], ...p[d]} }})
const load = (name: string) => files[name] ??= new Promise<void>((ok, fail) => { const s = document.createElement('script'); s.src = `data/${name}.js`; s.onload = () => ok(); s.onerror = () => { s.remove(); delete files[name]; fail(new Error(s.src)) }; document.head.append(s) })
export async function province(slug: string) { if (!provinces[slug]) await load(slug); return provinces[slug] }
export async function country() { await Promise.all([load('country'), load('neighbours'), load('loss')]); return all as Required<typeof all> }
export async function lessonText() { await load('lesson'); return all.lesson! }

async function unpack(text: string) {
  const raw = Uint8Array.from(atob(text), c => c.charCodeAt(0)), b = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), n = b.length / 2
  return Uint16Array.from({length: n}, (_, i) => b[i] + 256 * b[n + i])
}
const done: Record<string, Uint16Array> = {}, asked = new Set<string>()
// Map rain of one year, 25 layers of cells: 24 five-day periods, then the season. Null while it is loading. onMissing(true) if the file is not there; the next try is 5 seconds later.
export function mapRain(slug: string, ds: Ds, year: number, onMissing: (m: boolean) => void) {
  const k = [slug, ds, year].join()
  if (!asked.has(k)) { asked.add(k); load(`${slug}-${ds}-${Math.floor(year / 10) * 10}`).then(async () => { done[k] = await unpack(packs[slug][ds][year]) }).catch(() => { onMissing(true); setTimeout(() => asked.delete(k), 5000) }) }
  return done[k] ?? null
}
