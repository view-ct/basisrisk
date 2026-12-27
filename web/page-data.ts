// Turns results/web_*.json into what the page loads. index.html gets the province list and the first province (virtual:provinces).
// Everything else goes to dist/data/ as classic scripts that src/load.ts adds when they are needed (fetch does not work from file://):
//   <slug>.js           loss, rain bars, index values, outline and map grid of one province
//   country.js          outlines and names of all provinces (no figures); neighbours.js  outlines and names of the countries around; loss.js  loss by year of the provinces with data
//   lesson.js           texts of the teaching mode
//   <slug>-<dataset>-<decade>.js  map rain of that province: rainMap(slug, {dataset: {year: packed text}})
import {readFileSync} from 'node:fs'
import type {Plugin} from 'vite'
import {lesson} from './src/lesson-text.ts'
const read = (name: string) => JSON.parse(readFileSync(new URL(`../results/${name}.json`, import.meta.url), 'utf8'))

export function pageData(): Plugin {
  const list: {slug: string}[] = read('web_provinces'), files: Record<string, string> = {}, provinces: any[] = []
  for (const {slug} of list) {
    const numbers = read(`web_data/${slug}`), {outline, datasets} = read(`web_map/${slug}`), years: number[] = numbers.years
    const grids = Object.fromEntries(Object.entries<any>(datasets).map(([d, {mm, ...grid}]) => {
      const packs: Record<number, any> = {}; years.forEach((y, i) => { (packs[Math.floor(y / 10) * 10] ??= {})[y] = mm[i] })
      for (const [t, p] of Object.entries(packs)) files[`data/${slug}-${d}-${t}.js`] = `rainMap(${JSON.stringify(slug)},${JSON.stringify({[d]: p})})\n`
      return [d, grid]
    }))
    provinces.push({...numbers, map: {outline, datasets: grids}})
    files[`data/${slug}.js`] = `rainProvince(${JSON.stringify(provinces.at(-1))})\n`
  }
  files['data/country.js'] = `rainCountry(${JSON.stringify(read('web_country'))})\n`
  files['data/neighbours.js'] = `rainNeighbours(${JSON.stringify(read('web_neighbours'))})\n`
  files['data/lesson.js'] = `rainLesson(${JSON.stringify(lesson)})\n`
  files['data/loss.js'] = `rainLoss(${JSON.stringify(Object.fromEntries(provinces.map(p => [p.slug, p.loss])))})\n`
  return {
    name: 'page-data',
    resolveId: id => id === 'virtual:provinces' ? '\0provinces' : undefined,
    load: id => id === '\0provinces' ? `export const list = ${JSON.stringify(list)}, first = ${JSON.stringify(provinces[0])}` : undefined,
    generateBundle() { for (const [fileName, source] of Object.entries(files)) if (fileName !== `data/${list[0].slug}.js`) this.emitFile({type: 'asset', fileName, source}) },
    configureServer(s) { s.middlewares.use((q, r, next) => { const f = files[(q.url ?? '').split('?')[0].slice(1)]; if (!f) return next(); r.setHeader('Content-Type', 'text/javascript'); r.end(f) }) },
  }
}
