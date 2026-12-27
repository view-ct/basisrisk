// Writes dist/THIRD_PARTY_NOTICES.txt: every package that ends up inside the three built pages and the 3D land, with the licence text found in the package itself. Nothing is typed in here
import {readdirSync, readFileSync, writeFileSync} from 'node:fs'
import path from 'node:path'
import type {Plugin} from 'vite'
const ROOT = import.meta.dirname, FILE = 'dist/THIRD_PARTY_NOTICES.txt'
/** The folder of the package a file belongs to, as package-lock.json names it, or nothing for the project's own files. */
export const packageOf = (id: string) => /^.*\/web\/(node_modules\/(?:.*\/node_modules\/)?(?:@[^/]+\/)?[^/]+)\//.exec(id.replaceAll('\\', '/').replace(/^\0/, '').replace(/\?.*$/, ''))?.[1]
/** Notes which packages one page uses: code that is still there after unused parts are gone, and every package its style sheets import. */
export const collect = (page: string, into: Map<string, Set<string>>): Plugin => ({name: 'collect-packages', generateBundle(_, bundle) {
  const add = (id: string) => { const p = packageOf(id); if (p) into.set(p, (into.get(p) ?? new Set()).add(page)) }
  for (const f of Object.values(bundle)) if (f.type === 'chunk') for (const [id, m] of Object.entries(f.modules)) if (m.renderedLength > 0) add(id)
  const styles = (css: string) => { const text = readFileSync(css, 'utf8').replace(/\/\*[\s\S]*?\*\//g, ''); for (const [, , name] of text.matchAll(/(@import |url\()"([^"]+)"/g)) if (name.startsWith('.')) styles(path.resolve(path.dirname(css), name)); else if (!/^(data|https?):/.test(name)) add(path.join(ROOT, 'node_modules', name) + '/') }
  for (const id of this.getModuleIds()) if (/\.css$/.test(id.replace(/\?.*$/, '')) && !packageOf(id)) styles(id.replace(/\?.*$/, ''))
}})
export function notices(used: Map<string, Set<string>>) {
  const lock = JSON.parse(readFileSync(path.join(ROOT, 'package-lock.json'), 'utf8')).packages, line = '#'.repeat(78)
  const parts = [...used].sort(([a], [b]) => a < b ? -1 : 1).map(([dir, pages]) => {
    const p = JSON.parse(readFileSync(path.join(ROOT, dir, 'package.json'), 'utf8')), files = readdirSync(path.join(ROOT, dir)).filter(f => /^(licen[cs]e|copying|notice)/i.test(f)).sort()
    if (lock[dir]?.version !== p.version) throw new Error(`${dir} is ${p.version}, package-lock.json says ${lock[dir]?.version}: run npm ci`)
    const texts = files.map(f => readFileSync(path.join(ROOT, dir, f), 'utf8').replace(/\r\n/g, '\n').trim())
    return `${line}\n${p.name} ${p.version}\nLicence named by the package: ${typeof p.license === 'string' ? p.license : 'none'}\nUsed in: ${[...pages].sort().join(', ')}\n\n${texts.join('\n\n') || 'This package comes without a licence file.'}\n`
  })
  const copied = `${line}\nshadcn/ui\nCopied into web/src/components/ui and changed there; not a package. Licence text from the package shadcn.\nUsed in: bench.html, field.html, index.html\n\n${readFileSync(path.join(ROOT, 'SHADCN_LICENSE.txt'), 'utf8').trim()}\n`
  return `Notices for the packages inside index.html, bench.html, field.html and land.js\n\nThese files carry copies of the open-source packages below. Each keeps its own licence.\nThe licence of this project's own code and of the data is not stated here.\nWritten by web/notices.ts while the pages are built.\n\n${parts.join('\n')}\n${copied}`
}
export const write = (used: Map<string, Set<string>>) => writeFileSync(path.join(ROOT, FILE), notices(used))
