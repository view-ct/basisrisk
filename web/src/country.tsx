// Flat map, the two steps beyond the province map: the provinces of one region, then the four regions of the country. One drawing with two frames.
// Loads data/country.js (outlines, names), data/neighbours.js (land around Thailand) and data/loss.js the first time it opens.
import {useEffect, useLayoutEffect, useMemo, useRef, useState} from 'react'
import {Card, CardTitle} from '@/components/ui/card'
import {country} from './load'
import {LOSS, lossColour, NONE} from './ramp'
import {cn} from '@/lib/utils'
import {text, type Lang} from './text'

const LAND = '#cad6be', QUIET = '#d6dcd0', SEA = '#c3dcea', LINE = '#6b757d', FAR = 6000
type Box = {x: number, y: number, w: number, h: number}
type Props = {open: boolean, level: 'region' | 'country', lang: Lang, slug: string, yi: number, year: string, reg: number | null, onRegion: (r: number | null) => void, onPick: (slug: string) => void, onZoom: (f: number) => void, onMissing: (m: boolean) => void}

const join = (b: Box[]) => { const x = Math.min(...b.map(q => q.x)), y = Math.min(...b.map(q => q.y)); return {x, y, w: Math.max(...b.map(q => q.x + q.w)) - x, h: Math.max(...b.map(q => q.y + q.h)) - y} }
// largest place for the drawing's part b in the area that no panel covers. From 768 px on the view tabs reach into that area at its top left (to x = 410, y = 124): the map goes to their right, or below them
function place(b: Box, level: 'region' | 'country', W: number, H: number) {
  const wide = W >= 768, left = wide ? 300 : 8, right = W - (W >= 1024 ? 384 : wide ? 12 : 8), bottom = H - (W >= 1024 ? 12 : wide || level === 'country' ? 112 : 294)
  const fit = (top: number) => { const s = Math.min((right - left) / b.w, (bottom - top) / b.h); return {s, x: !wide && level === 'country' ? left : (left + right - b.w * s) / 2, y: (top + bottom - b.h * s) / 2} }
  let f = fit(wide ? 12 : 126); if (wide && f.x < 410) f = 410 + b.w * f.s <= right ? {...f, x: 410} : fit(132)
  return {s: f.s, x: f.x - b.x * f.s, y: f.y - b.y * f.s}
}
let pen: CanvasRenderingContext2D | null
const width = (s: string, px: number) => { pen ??= document.createElement('canvas').getContext('2d')!; pen.font = `500 ${px}px "Anuphan Variable"`; return pen.measureText(s).width }

export function CountryMap({open, level, lang, slug, yi, year, reg, onRegion, onPick, onZoom, onMissing}: Props) {
  const [data, setData] = useState<Awaited<ReturnType<typeof country>> | null>(null), [shown, setShown] = useState(false), [boxes, setBoxes] = useState<Box[] | null>(null), [out, setOut] = useState(false), [mark, setMark] = useState<{level: string, k: number} | null>(null), [[W, H], setSize] = useState([innerWidth, innerHeight])
  const root = useRef<HTMLDivElement>(null), paths = useRef<(SVGPathElement | null)[]>([]), groups = useRef<(SVGGElement | null)[]>([]), fingers = useRef(new Map<number, [number, number]>()), pinch = useRef(0), leaving = useRef(false), wheel = useRef({step: 0, last: 0}), byKey = useRef(false), L = text[lang]
  useEffect(() => { if (open) { leaving.current = false; setShown(true); if (!data) country().then(d => { onMissing(false); setData(d) }, () => onMissing(true)) } else { const id = setTimeout(() => setShown(false), 750); return () => clearTimeout(id) } }, [open])
  useEffect(() => { const f = () => setSize([innerWidth, innerHeight]); addEventListener('resize', f); return () => removeEventListener('resize', f) }, [])
  useLayoutEffect(() => { if (shown && data && !boxes) setBoxes(paths.current.map(p => { const b = p!.getBBox(); return {x: b.x, y: b.y, w: b.width, h: b.height} })) }, [shown, data])
  useEffect(() => { if (!open || !boxes) return setOut(false); const id = requestAnimationFrame(() => requestAnimationFrame(() => setOut(true))); return () => cancelAnimationFrame(id) }, [open, boxes])
  // what the pointer or the keyboard is on: a region in the country view, a province in the region view. A mark left over from the other view does not count
  const at = mark?.level === level ? mark.k : null, setAt = (k: number | null) => setMark(k === null ? null : {level, k})
  useEffect(() => { setAt(null); wheel.current = {step: performance.now(), last: performance.now()}; if (byKey.current) { byKey.current = false; if (open) requestAnimationFrame(() => (level === 'country' ? groups.current[now] : paths.current[stop])?.focus()) } }, [open, level])
  // a wheel event may only be stopped by a listener that is not passive. One step per turn of the wheel: the run-out of a touchpad does not count as a new one
  useEffect(() => { const e = root.current; if (!e) return; const turn = (v: WheelEvent) => { v.preventDefault(); const q = wheel.current, t = performance.now(), since = t - q.step, pause = t - q.last; q.last = t; if (since > 900 && (pause > 180 || since > 1800)) { q.step = t; v.deltaY < 0 ? inward() : onZoom(2) } }; e.addEventListener('wheel', turn, {passive: false}); return () => e.removeEventListener('wheel', turn) })

  const list = data?.map.provinces ?? [], chosen = list.findIndex(p => p.slug === slug), home = list[chosen]?.r ?? 0, now = reg ?? home, whole = level === 'country'
  const inside = useMemo(() => (data?.map.regions ?? []).map((_, r) => list.flatMap((p, k) => p.r === r ? [k] : [])), [data])
  // where the arrow keys start: the chosen province, or the largest one of another region
  const stop = !boxes ? 0 : at !== null && !whole ? at : home === now ? chosen : inside[now].reduce((a, b) => boxes[a].w * boxes[a].h > boxes[b].w * boxes[b].h ? a : b)
  // place of the drawing on the screen: a frame, or about as large as the 3D province map when it opens and closes
  const {s, x, y} = useMemo(() => {
    if (!boxes) return {s: 1, x: 0, y: 0}
    if (!open || !out) { const b = boxes[chosen], wide = W > 900, s = .55 * Math.min(W, H) / Math.max(b.w, b.h); return {s, x: (wide ? W / 2 - 165 : W / 2) - (b.x + b.w / 2) * s, y: H * (wide ? .45 : .35) - (b.y + b.h / 2) * s} }
    return place(whole ? join(boxes) : join(inside[now].map(k => boxes[k])), level, W, H)
  }, [boxes, open, out, level, now, chosen, W, H])
  // names in the region view: provinces with data first, then by size; a name that would touch another is left to the pointer and the keyboard
  const names = useMemo(() => {
    if (!boxes || whole) return []; const base = W < 768 ? 11 : 13, placed: Box[] = [], size = (k: number) => boxes[k].w * boxes[k].h + (list[k].slug ? 1e6 : 0)
    return [...inside[now]].sort((a, b) => size(b) - size(a)).flatMap(k => {
      // tried in turn: the middle, a little up, down or aside but still over the province, then the same one or two sizes smaller
      const p = list[k], q = boxes[k], words = p[lang].split(' '), shifts = [[0, 0], [0, -.12], [0, .12], [0, -.24], [0, .24], [-.12, 0], [.12, 0], [-.12, -.2], [.12, -.2], [-.12, .2], [.12, .2]]
      for (const px of [base, base - 1, base - 2]) {
        let lines = [p[lang]]
        if (words.length > 1 && width(p[lang], px) > q.w * s * .85) { const cut = words.map((_, i) => i).slice(1).reduce((a, i) => { const len = (j: number) => Math.max(words.slice(0, j).join(' ').length, words.slice(j).join(' ').length); return len(i) < len(a) ? i : a }, 1); lines = [words.slice(0, cut).join(' '), words.slice(cut).join(' ')] }
        const w = Math.max(...lines.map(l => width(l, px))) + 4, h = lines.length * px * 1.15 + 2
        for (const [dx, dy] of shifts) {
          const at = [p.at[0] + dx * q.w, p.at[1] + dy * q.h], b = {x: at[0] * s - w / 2, y: at[1] * s - h / 2, w, h}
          if (!placed.some(o => b.x < o.x + o.w && o.x < b.x + b.w && b.y < o.y + o.h && o.y < b.y + b.h)) { placed.push(b); return [{k, lines, px, at}] }
        }
      }
      return []
    })
  }, [boxes, level, now, s, lang])
  if (!shown || !data) return null

  const {regions} = data.map, {around} = data, loss = (k: number) => { const q = list[k].slug; return q ? data.loss[q][yi] : null }, fill = (k: number) => { const v = loss(k); return !whole && list[k].r !== now ? QUIET : v === null ? NONE : lossColour(v) }
  const known = (r: number) => inside[r].filter(k => list[k].slug).length
  const name = (k: number) => { const v = loss(k); return `${list[k][lang]} · ${v === null ? L.noData : `${v.toFixed(1)}%`}` }, regionName = (r: number) => `${regions[r][lang]} · ${known(r) ? L.regionData(known(r), inside[r].length) : L.noData}`
  const enter = (k: number) => { const q = list[k].slug; if (q && !leaving.current) { leaving.current = true; onPick(q) } }
  const open1 = (r: number) => onRegion(r === home ? null : r)
  // zooming in goes to what is under the pointer, otherwise to the chosen province or its region. A region without the chosen province has no way further in
  function inward() { if (!open || leaving.current) return; if (whole) return at !== null ? open1(at) : onZoom(.5); if (at !== null && list[at].slug) return enter(at); if (reg === null) { leaving.current = true; onZoom(.5) } }
  const move = (e: React.PointerEvent) => { const f = fingers.current; if (!f.has(e.pointerId)) return; f.set(e.pointerId, [e.clientX, e.clientY]); if (f.size !== 2 || pinch.current < 0) return; const [a, b] = [...f.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (!pinch.current) pinch.current = d; else if (d > pinch.current * 1.25) { pinch.current = -1; inward() } else if (d < pinch.current / 1.25) { pinch.current = -1; onZoom(2) } }
  const lift = (e: React.PointerEvent) => { fingers.current.delete(e.pointerId); if (!fingers.current.size) pinch.current = 0 }
  const centre = (k: number) => { const b = whole ? join(inside[k].map(i => boxes![i])) : boxes![k]; return {x: b.x + b.w / 2, y: b.y + b.h / 2} }
  function key(e: React.KeyboardEvent, k: number) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (whole) { byKey.current = true; open1(k) } else enter(k); return }
    const d = ({ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]} as Record<string, number[]>)[e.key]; if (!d) return
    e.preventDefault(); const c = centre(k); let best = -1, low = Infinity
    for (const i of whole ? regions.keys() : inside[now]) { if (i === k) continue; const q = centre(i), along = (q.x - c.x) * d[0] + (q.y - c.y) * d[1], side = Math.abs((q.x - c.x) * d[1] + (q.y - c.y) * d[0]); if (along > 2 && side < along * 1.5 && along + 2 * side < low) { low = along + 2 * side; best = i } }
    if (best >= 0) (whole ? groups : paths).current[best]!.focus()
  }
  const act = (k: number) => ({role: 'button', tabIndex: k === (whole ? at ?? now : stop) ? 0 : -1, 'aria-label': whole ? regionName(k) : name(k), onPointerEnter: () => setAt(k), onPointerLeave: (e: React.PointerEvent) => { if (e.pointerType === 'mouse') setAt(null) }, onFocus: () => setAt(k), onBlur: () => setAt(null), onKeyDown: (e: React.KeyboardEvent) => key(e, k), onClick: () => { setAt(k); whole ? open1(k) : enter(k) }})
  // a name of a country or a sea is left out where it would be cut by the edge of the screen
  const fits = (p: number[], w: number) => { const u = x + p[0] * s, v = y + p[1] * s; return u - w > 4 && u + w < W - 4 && v > 14 && v < H - 6 }
  const tag = (q: {at?: number[], en: string, th: string}, sea = false) => q.at && fits(q.at, width(q[lang], 12) / 2) && <text key={q.en} x={q.at[0]} y={q.at[1]} fontSize={12 / s} fill={sea ? '#41637a' : '#55634a'} fontStyle={sea ? 'italic' : undefined} textAnchor="middle">{q[lang]}</text>
  const [x0, y0, x1, y1] = around.box, tip = at === null || !boxes ? null : whole ? (b => [b.x + b.w / 2, b.y + b.h / 2])(join(inside[at].map(k => boxes[k]))) : list[at].at
  return <>
    <div ref={root} role="group" aria-label={whole ? L.country : L.region} data-country={level} className={cn('fixed inset-0 touch-none overflow-hidden transition-opacity duration-500 motion-reduce:transition-none', !(open && out) && 'pointer-events-none opacity-0')} style={{background: SEA}} onPointerDown={e => { fingers.current.set(e.pointerId, [e.clientX, e.clientY]) }} onPointerMove={move} onPointerUp={lift} onPointerCancel={lift}>
      <svg width={data.map.w} height={data.map.h} className="absolute top-0 left-0 origin-top-left overflow-visible transition-transform duration-700 ease-in-out motion-reduce:transition-none" style={{transform: `translate(${x}px,${y}px) scale(${s})`}} strokeLinejoin="round">
        <defs>{[[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]].map(([a, b, c, d], k) => <linearGradient key={k} id={`edge${k}`} x1={a} y1={b} x2={c} y2={d}><stop stopColor={SEA} /><stop offset="1" stopColor={SEA} stopOpacity="0" /></linearGradient>)}</defs>
        {/* land around Thailand. North of the file's edge (latitude 26) there is only land; at its other edges the land fades out */}
        <g className="pointer-events-none"><g fill={LAND} stroke="#edf2e6" strokeWidth={.8 / s}><path d={`M${x0} ${y0 + 2}V${y0 - FAR}H${x1}V${y0 + 2}z`} stroke="none" />{around.countries.map(c => <path key={c.en} d={c.d} />)}</g>
          <path fill={SEA} d={`M${x0 + 1} ${-FAR}h${-FAR}v${3 * FAR}h${FAR}zM${x1 - 1} ${-FAR}h${FAR}v${3 * FAR}h${-FAR}z`} /><rect x={x0} y={-FAR} width="200" height={3 * FAR} fill="url(#edge0)" /><rect x={x1 - 200} y={-FAR} width="200" height={3 * FAR} fill="url(#edge1)" /><rect x={x0} y={y1 - 200} width={x1 - x0} height="201" fill="url(#edge2)" />
          {around.countries.map(c => tag(c))}{around.seas.map(c => tag(c, true))}</g>
        {regions.map((r, i) => <g key={r.en} ref={e => { groups.current[i] = e }} {...whole && act(i)} className={cn('outline-none', whole ? 'cursor-pointer' : i !== now && 'pointer-events-none')}>
          {inside[i].map(k => <path key={list[k].en} ref={e => { paths.current[k] = e }} d={list[k].d} fill={fill(k)} stroke={whole || i === now ? LINE : '#a9b3a4'} strokeWidth={.7 / s} {...!whole && i === now && {...act(k), 'aria-pressed': list[k].slug ? k === chosen : undefined, 'aria-disabled': !list[k].slug || undefined}} className={cn('outline-none', !whole && list[k].slug && 'cursor-pointer')} />)}
        </g>)}
        {/* a region is marked by a thick line behind its provinces, so that only the outer edge shows */}
        <g className="pointer-events-none">{whole && at !== null && <>{inside[at].map(k => <path key={k} d={list[k].d} stroke="#111" strokeWidth={5 / s} />)}{inside[at].map(k => <path key={-k - 1} d={list[k].d} fill={fill(k)} stroke={LINE} strokeWidth={.7 / s} />)}</>}
          {(whole || home === now) && chosen >= 0 && <path d={list[chosen].d} fill="none" stroke="#111" strokeWidth={2.4 / s} />}{!whole && at !== null && <path d={list[at].d} fill="none" stroke="#111" strokeWidth={1.6 / s} />}
          {open && names.map(({k, lines, px, at: here}) => <text key={k} data-name fontSize={px / s} fontWeight="500" textAnchor="middle" fill="#111" stroke="#fff" strokeOpacity=".85" strokeWidth={3 / s} paintOrder="stroke">{lines.map((l, i) => <tspan key={i} x={here[0]} y={here[1] + (.35 + (i - (lines.length - 1) / 2) * 1.15) * px / s}>{l}</tspan>)}</text>)}</g>
      </svg>
      {tip && out && <div role="status" className="bg-popover text-popover-foreground pointer-events-none fixed rounded-md border px-2.5 py-1 text-sm font-medium whitespace-nowrap tabular-nums shadow-md" style={{left: Math.min(W - 130, Math.max(130, x + tip[0] * s)), top: y + tip[1] * s, transform: 'translate(-50%,calc(-100% - 14px))'}}>{whole ? regionName(at!) : name(at!)}</div>}
    </div>
    {open && <Card className={cn('fixed gap-2 p-3 md:top-[132px] md:left-3 md:w-[280px] lg:p-4', whole ? 'max-md:right-3 max-md:bottom-[108px] max-md:w-[168px]' : 'max-md:inset-x-3 max-md:bottom-[108px]')}>
      <CardTitle className="text-sm leading-snug">{!whole && <span className="block">{regions[now][lang]}</span>}{L.countryTitle} · {year}</CardTitle>
      <div className="flex flex-wrap gap-y-1 text-xs tabular-nums">{LOSS.map(([from, c], k) => <div key={from} className="flex-1"><div className="h-2.5" style={{background: c}} />{k === 4 ? `≥${from}%` : from}</div>)}<div className={cn('ml-2', whole && 'max-md:ml-0 max-md:w-full')}><div className="h-2.5 border border-[#6b757d]" style={{background: NONE}} />{L.noData}</div></div>
      <p className="text-muted-foreground text-xs leading-relaxed">{whole ? L.countryNote : known(now) ? L.regionNote : L.regionNone} {L.unitNote}</p></Card>}
  </>
}
