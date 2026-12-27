import {readFileSync} from 'node:fs'
import path from 'node:path'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import {defineConfig, type Plugin} from 'vite'
import {viteSingleFile} from 'vite-plugin-singlefile'
import {shorterShaders} from './shorter-shaders.ts'
// Years that follow each other are written as first year and number of years, equal values in a row as value and number, and the names of the columns only once. The page gets the same figures from a file about 30 KB smaller
const shortYears = (): Plugin => ({name: 'short-years', enforce: 'pre', load(id) {
  if (!id.endsWith('web_bench_page.json')) return
  const d = JSON.parse(readFileSync(id, 'utf8'))
  // A percentage becomes a whole number of base 36 (its last decimal stands in front of the series), a missing one a point, and equal ones in a row one entry with their number
  const pack = (loss: (number | null)[]) => { const out: [string, number][] = [], places = [0, 1, 2, 3, 4, 5, 6].find(k => loss.every(v => v === null || Math.round(v * 10 ** k) / 10 ** k === v)); if (places === undefined) throw new Error('more than six decimals'); for (const v of loss) { const w = v === null ? '.' : Math.round(v * 10 ** places).toString(36), last = out.at(-1); if (last?.[0] === w) last[1]++; else out.push([w, 1]) }
    return JSON.stringify(places + out.map(([w, n]) => n > 1 ? `${w}*${n}` : w).join(' ')) }
  let list = d.countries.map((c: Record<string, any>) => { const y: number[] = c.years, row = y.every((v, i) => v === y[0] + i) ? `y(${y[0]},${y.length})` : JSON.stringify(y)
    return `p(${[c.country, c.region, c.crop].map(v => JSON.stringify(v))},${row},${c.area},${pack(c.loss)})` }).join()
  // What occurs often, such as the name of a crop, gets a short name
  const seen = list.match(/"[^"]+"|\by\(\d+,\d+\)/g)!, often = [...new Set<string>(seen)].filter(w => w.length > 5 && seen.filter((v: string) => v === w).length > 2)
  often.forEach((w, i) => { list = list.replaceAll(w, `_${i}`) })
  const {countries: _, ...rest} = d, make = `(()=>{const y=(a,n)=>Array.from({length:n},(_,i)=>a+i),u=t=>t.slice(1).split(' ').flatMap(w=>{const[v,k]=w.split('*');return Array(+k||1).fill(v==='.'?null:parseInt(v,36)/10**t[0])}),p=(country,region,crop,years,area,loss)=>({country,region,crop,area,years,loss:u(loss)})${often.map((w, i) => `,_${i}=${w}`).join('')};return[${list}]})()`
  return {code: `${Object.entries(rest).map(([k, v]) => `export const ${k}=${JSON.stringify(v)};`).join('')}export const countries=/*#__PURE__*/${make};export default {${Object.keys(d)}}`, moduleType: 'js'}
}})
// The test page: one file, dist/bench.html, that opens from disk. vite.config.ts builds it and dist/field.html with these settings after the farm page, so `npx vite build` makes all three
export default defineConfig({root: import.meta.dirname, plugins: [shortYears(), shorterShaders(), react(), tailwindcss(), viteSingleFile()], resolve: {alias: {'@': path.resolve(import.meta.dirname, 'src')}}, server: {host: '127.0.0.1', port: 8792, fs: {allow: ['..']}}, build: {modulePreload: false, emptyOutDir: false, rolldownOptions: {input: path.resolve(import.meta.dirname, 'bench.html')}}})
