declare module '*.css'
declare module '*/scene.js'
declare module '*.webp' { const s: string; export default s }
declare module '*.jpg' { const s: string; export default s }
declare module 'virtual:provinces' {
  export type Ds = 'chirps' | 'power' | 'era5land'
  type Index = {value: number[], trigger: number, exit: number, payout: number[], premium: number}
  type Grid = {west: number, north: number, dx: number, dy: number, nx: number, ny: number, cells: number}
  export type Province = {slug: string, years: number[], loss: number[], worst9: boolean[], datasets: Record<Ds, {rain: number[][], index: Record<'run' | 'driest30' | 'total', Index>}>, map: {outline: number[][], datasets: Record<Ds, Grid>}}
  type Name = {en: string, th: string}
  export type Country = {w: number, h: number, regions: Name[], provinces: (Name & {r: number, at: number[], d: string, slug?: string})[]}
  export type Around = {box: number[], countries: (Name & {d: string, at?: number[]})[], seas: (Name & {at: number[]})[]}
  export const list: {slug: string, th: string, en: string}[], first: Province
}
declare module '*?worker&inline' { const W: new () => Worker; export default W }
