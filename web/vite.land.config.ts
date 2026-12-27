import path from 'node:path'
import {defineConfig} from 'vite'
import {shorterShaders} from './shorter-shaders.ts'
// dist/land.js: the 3D land of the opening, as a classic script, because a page opened from disk cannot load modules. bench.html works without it
export default defineConfig({root: import.meta.dirname, plugins: [shorterShaders()], build: {emptyOutDir: false, copyPublicDir: false, modulePreload: false, rolldownOptions: {input: path.resolve(import.meta.dirname, 'src/land/land.js'), output: {format: 'iife', entryFileNames: 'land.js'}}}})
