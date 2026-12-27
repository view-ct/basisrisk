import {readFileSync} from 'node:fs'
import path from 'node:path'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import {build, defineConfig, type Plugin} from 'vite'
import {viteSingleFile} from 'vite-plugin-singlefile'
import {collect, write} from './notices.ts'
import {pageData} from './page-data.ts'
import {shorterShaders} from './shorter-shaders.ts'
import {published, socialTags} from './src/site.ts'
// Link previews: off until src/site.ts holds the page's address. The tags stand before the long script, because readers of link previews look only at the start of a page
const linkPreview = (): Plugin => ({name: 'link-preview', transformIndexHtml: html => html.replace('<title>', () => `${socialTags(published)}<title>`), generateBundle() { if (published) this.emitFile({type: 'asset', fileName: 'share.jpg', source: readFileSync(new URL('./share.jpg', import.meta.url))}) }})
const used = new Map<string, Set<string>>()
// The test page and the field scene that explains it have files of their own, dist/bench.html and dist/field.html, and the 3D land of the test page's opening is dist/land.js. When all are built, the notices of their packages are written
const testPages = (): Plugin => ({name: 'test-pages', apply: 'build', closeBundle: async () => { for (const page of ['bench.html', 'field.html']) await build({configFile: path.resolve(import.meta.dirname, 'vite.bench.config.ts'), plugins: [collect(page, used)], build: {rolldownOptions: {input: path.resolve(import.meta.dirname, page)}}}); await build({configFile: path.resolve(import.meta.dirname, 'vite.land.config.ts'), plugins: [collect('land.js', used)]}); write(used) }})
// dist/index.html opens without a server; other provinces and the map rain sit beside it in dist/data/ and load only when they are needed
export default defineConfig({plugins: [collect('index.html', used), shorterShaders(), react(), tailwindcss(), viteSingleFile(), pageData(), linkPreview(), testPages()], resolve: {alias: {'@': path.resolve(import.meta.dirname, 'src')}}, server: {host: '127.0.0.1', port: 8791, fs: {allow: ['..']}}, build: {chunkSizeWarningLimit: 5000}})
