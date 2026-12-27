import {useEffect, useRef, useState} from 'react'
import type * as React from 'react'
import {labelled, spread, type Kind} from './page.ts'
import {fixedPayment, type Chance, type Exact, type Levels} from './score.ts'
import type {Yields} from './read.ts'
import type {Text} from './text.ts'
import {level} from './trend.ts'
function useWidth() {
  const ref = useRef<HTMLDivElement>(null), [w, set] = useState(600)
  useEffect(() => { const o = new ResizeObserver(([e]) => set(Math.max(240, e.contentRect.width))); o.observe(ref.current!); return () => o.disconnect() }, [])
  return [ref, w] as const
}
export const show = (v: number) => Math.abs(v) >= 1000 ? String(Math.round(v)) : String(Number(v.toPrecision(3)))
/** A score with its sign. */
export const signed = (v: number) => `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(2)}`
const pc = (v: number) => `${(100 * v).toFixed(v > 0 && v < .1 ? 1 : 0)}%`

export type Outcome = 'right' | 'wrong' | 'missed'
export const outcome = (e: Exact, i: number): Outcome | null => e.pay[i] > 0 ? e.worst[i] ? 'right' : 'wrong' : e.worst[i] ? 'missed' : null
/** One sign for each kind of year, told apart by its shape as well as its colour. */
export const Sign = ({kind, x, y, r}: {kind: Outcome, x: number, y: number, r: number}) => kind === 'right' ? <g><circle cx={x} cy={y} r={r} className="fill-pay" /><path d={`M${x - r * .45},${y}l${r * .33},${r * .36}l${r * .6},${-r * .72}`} className="fill-none stroke-popover" strokeWidth={Math.max(1.2, r * .26)} strokeLinecap="round" /></g>
  : kind === 'wrong' ? <path d={`M${x - r * .65},${y - r * .65}l${r * 1.3},${r * 1.3}m0,${-r * 1.3}l${-r * 1.3},${r * 1.3}`} className="stroke-loss" strokeWidth={Math.max(1.8, r * .36)} strokeLinecap="round" />
  : <circle cx={x} cy={y} r={r * .78} className="fill-none stroke-foreground" strokeWidth={Math.max(1.4, r * .26)} />

/** Harvest lost above the line of years, payment below it, on scales of their own; under each year that matters stands its sign. */
export function Years({e, t, name, unit, tall = 130}: {e: Exact, t: Text, name: string, unit: string, tall?: number}) {
  const [ref, W] = useWidth(), [at, setAt] = useState<number | null>(null), n = e.years.length, L = 44, R = 4, up = tall, down = tall * .5, top = 10, axis = top + up, below = axis + 24, step = (W - L - R) / n, bar = Math.min(28, Math.max(2, step * .68)), r = Math.min(9, Math.max(3.4, step * .44)), H = below + down + 2 * r + 10
  const most = Math.max(.01, ...e.loss), scale = [1, .75, .5, .4, .3, .2, .1, .05, .02, .01].filter(s => s >= most).pop()!, mid = (i: number) => L + step * (i + .5)
  const every = [1, 2, 5, 10, 20].find(k => step * k >= 44) ?? 20, i = at !== null && at < n ? at : null
  // A label is left out where missing years bring two of them too close together
  const labels = labelled(e.years, every, Math.ceil(42 / step))
  const pillar = (i: number, h: number, dir: 1 | -1) => { const c = Math.min(4, bar / 2, h), b = dir < 0 ? axis : below; return `M${mid(i) - bar / 2},${b}v${dir * (h - c)}q0,${dir * c} ${c},${dir * c}h${bar - 2 * c}q${c},0 ${c},${-dir * c}v${-dir * (h - c)}z` }
  const point = (p: React.PointerEvent<SVGSVGElement>) => { const k = Math.floor((p.clientX - p.currentTarget.getBoundingClientRect().left - L) / step); setAt(k >= 0 && k < n ? k : null) }, delay = (i: number) => ({animationDelay: `${Math.round(350 * i / n)}ms`})
  const count = (o: Outcome) => e.years.filter((_, i) => outcome(e, i) === o).length
  return <figure ref={ref} data-label="chart" className="min-w-0 overflow-hidden text-sm">
    <figcaption className="text-muted-foreground">{t.lostTitle}</figcaption>
    <svg width={W} height={H} role="img" tabIndex={0} aria-label={`${t.chart}. ${e.years.filter((_, i) => e.pay[i] > 0).join(', ')}: ${t.paid}`} className="focus-visible:ring-ring block rounded-md outline-none focus-visible:ring-[3px] focus-visible:ring-inset" onPointerLeave={() => setAt(null)} onPointerMove={point} onPointerDown={point}
      onKeyDown={k => { const d = k.key === 'ArrowRight' ? 1 : k.key === 'ArrowLeft' ? -1 : 0; if (d) { k.preventDefault(); setAt(((i ?? (d > 0 ? -1 : n)) + d + n) % n) } }}>
      {i !== null && <rect x={L + step * i} y={0} width={step} height={H} className="fill-muted" />}
      {([[top, `${Number((100 * scale).toFixed(1))}%`], [below + down, '100%']] as const).map(([y, label]) => <g key={y}><line x1={L} x2={W - R} y1={y} y2={y} className="stroke-border" /><text x={L - 6} y={y + 5} textAnchor="end" className="fill-muted-foreground">{label}</text></g>)}
      <line x1={L} x2={W - R} y1={axis} y2={axis} className="stroke-border" />
      {e.years.map((y, i) => { const o = outcome(e, i); return <g key={y}>
        {e.loss[i] > 0 && <path d={pillar(i, Math.max(1, up * e.loss[i] / scale), -1)} className="grow-up fill-foreground" style={delay(i)} opacity={e.worst[i] ? .78 : .27} />}
        {e.pay[i] > 0 && <path d={pillar(i, Math.max(2, down * e.pay[i]), 1)} className={`grow-down ${o === 'right' ? 'fill-pay' : 'fill-loss'}`} style={delay(i)} />}
        {o && <Sign kind={o} x={mid(i)} y={H - r - 2} r={r} />}
        {labels.has(y) && mid(i) < W - 16 && <text x={mid(i)} y={axis + 17} textAnchor="middle" className="fill-muted-foreground">{y}</text>}
      </g> })}
    </svg>
    <p className="text-muted-foreground">{t.paidTitle}</p>
    <div aria-live="polite" className="mt-2 flex min-h-12 flex-wrap content-start items-center gap-x-5 gap-y-1 sm:min-h-6">{i === null ? (['right', 'wrong', 'missed'] as const).map(o => <span key={o} className="inline-flex items-center gap-1.5"><svg width={18} height={18} aria-hidden><Sign kind={o} x={9} y={9} r={8} /></svg><b>{count(o)}</b> {t.signs[o]}</span>)
      : <span><b>{e.years[i]}</b> · {name} {show(e.x[i])} {unit} · {t.loss} {pc(e.loss[i])} · {t.paid} {pc(e.pay[i])}{e.worst[i] && ` · ${t.worst}`}</span>}</div>
  </figure>
}

/** The score between "no insurance" and "pays on the true loss". */
export function Score({e, c, t}: {e: Exact, c: Chance | null, t: Text}) {
  const [ref, W] = useWidth(), all = [e.rib, c?.low, c?.random95, c?.randomMean].filter((v): v is number => typeof v === 'number'), lo = Math.max(-2, Math.min(-.4, ...all) - .1), hi = Math.min(2, Math.max(1, e.rib, c?.high ?? 1) + .05), P = 10
  const narrow = W < 460, x = (v: number) => P + (W - 2 * P) * (Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo)
  const two = narrow || x(1) - x(0) < 440   // the label of 1 needs a line of its own
  return <div ref={ref} className="min-w-0 overflow-hidden">
    <svg width={W} height={two ? 98 : 84} role="img" aria-label={`${t.yours} ${signed(e.rib)}`} className="block">
      <line x1={P} x2={W - P} y1={44} y2={44} className="stroke-border" strokeWidth={2} />
      {c && c.randomMean !== null && c.random95 !== null && <rect x={x(c.randomMean)} y={52} width={Math.max(2, x(c.random95) - x(c.randomMean))} height={7} rx={3} className="fill-muted-foreground" opacity={.55} />}
      {[0, 1].map(v => <g key={v}><line x1={x(v)} x2={x(v)} y1={26} y2={64} className="stroke-foreground" /><text x={x(v)} y={v && two ? 94 : 79} textAnchor={v ? 'end' : 'middle'} className="fill-foreground text-sm">{v} = {v ? t.true1 : t.none0}</text></g>)}
      {c && c.low !== null && c.high !== null && <line x1={x(c.low)} x2={x(c.high)} y1={44} y2={44} className="stroke-pay" strokeWidth={6} opacity={.45} strokeLinecap="round" />}
      {c && c.low !== null && c.low < lo && <text x={0} y={34} className="fill-muted-foreground text-sm">◀</text>}
      <circle cx={x(e.rib)} cy={44} r={7} className="fill-pay stroke-popover" strokeWidth={2} /><text x={x(e.rib)} y={18} textAnchor={x(e.rib) < 60 ? 'start' : x(e.rib) > W - 60 ? 'end' : 'middle'} className="fill-foreground font-semibold">{t.yours} {signed(e.rib)}</text>
    </svg>
    <ul className="mt-1 space-y-0.5 text-sm text-muted-foreground">
      <li><span aria-hidden className="mr-2 inline-block h-1.5 w-5 rounded bg-pay/45 align-middle" />{t.interval}{c && `: ${c.low === null || c.high === null ? t.noInterval : `${signed(c.low)} … ${signed(c.high)}`}`}</li>
      {(!c || c.randomMean !== null) && <li><span aria-hidden className="mr-2 inline-block h-1.5 w-5 rounded bg-muted-foreground/55 align-middle" />{t.random}{c && c.randomMean !== null && c.random95 !== null && `: ${signed(c.randomMean)} … ${signed(c.random95)}`}</li>}
    </ul>
  </div>
}

/** Where payment starts and where it is full, in one sentence and in the visitor's unit. */
export function levelsLine(e: Pick<Exact, 'own' | 'levels'>, low: boolean, unit: string, t: Text) {
  const u = unit && ` ${unit}`; if (e.own) return t.chipOwn(e.own[0] + u, e.own[1] + u)
  const [start, full] = spread(e.levels).map(([a, b]) => t.range(show(a), show(b)) + u); return t.autoText(low, start, full)
}
/** Payment against the index for the visitor's own levels. */
export function Terms({own, bad, values, unit, t}: {own: Levels, bad: 'low' | 'high', values: number[], unit: string, t: Text}) {
  const [ref, W] = useWidth(), all = [...values, ...own], a = Math.min(...all), b = Math.max(...all), pad = (b - a || Math.abs(a) || 1) * .06, lo = a - pad, hi = b + pad, L = 46, R = 8, x = (v: number) => L + (W - L - R) * (v - lo) / (hi - lo), y = (p: number) => 28 + 70 * (1 - p)
  const [start, full] = own, at = (v: number) => `${x(v).toFixed(1)},${y(fixedPayment(v, bad, own)).toFixed(1)}`, bend = [start, full].sort((p, q) => p - q), zero = `${x(start).toFixed(1)},${y(0)}`, one = `${x(full).toFixed(1)},${y(1)}`
  const anchor = (v: number) => x(v) < L + 60 ? 'start' : x(v) > W - 70 ? 'end' : 'middle', label = (v: number) => `${v}${unit && ` ${unit}`}`
  return <figure ref={ref} className="min-w-0 overflow-hidden text-sm"><figcaption className="text-muted-foreground">{t.termsChart}</figcaption>
    <svg width={W} height={122} role="img" aria-label={`${t.termsChart}. ${t.chipOwn(label(start), label(full))}`} className="block">
      {[0, 1].map(p => <g key={p}><line x1={L} x2={W - R} y1={y(p)} y2={y(p)} className="stroke-border" /><text x={L - 6} y={y(p) + 5} textAnchor="end" className="fill-muted-foreground">{100 * p}%</text></g>)}
      <polyline points={[at(lo), ...(bend[0] === start ? [zero, one] : [one, zero]), at(hi)].join(' ')} className="fill-none stroke-pay" strokeWidth={3} strokeLinejoin="round" />
      <text x={x(full)} y={16} textAnchor={anchor(full)} className="fill-foreground">{t.fullLine}: {label(full)}</text><text x={x(start)} y={116} textAnchor={anchor(start)} className="fill-foreground">{t.startLine}: {label(start)}</text>
    </svg></figure>
}
/** The index in each year against the two levels; years that are paid are filled. */
export function LevelYears({e, name, unit, t}: {e: Exact, name: string, unit: string, t: Text}) {
  const [ref, W] = useWidth(), n = e.years.length, all = [...e.x, ...e.levels.flat()], lo = Math.min(...all), hi = Math.max(...all), L = 52, R = 6, H = 150, step = (W - L - R) / n, x = (i: number) => L + step * i, y = (v: number) => 10 + (H - 34) * (hi - v) / (hi - lo || 1), every = [1, 2, 5, 10, 20].find(k => step * k >= 44) ?? 20, labels = labelled(e.years, every, Math.ceil(42 / step))
  const line = (k: 0 | 1) => e.levels.map((l, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(l[k]).toFixed(1)}H${x(i + 1).toFixed(1)}`).join('')
  return <figure ref={ref} className="min-w-0 overflow-hidden text-sm"><figcaption className="text-muted-foreground">{t.levelsChart}</figcaption>
    <svg width={W} height={H} role="img" aria-label={`${t.levelsChart}: ${name}`} className="block">
      {[hi, lo].map(v => <text key={v} x={L - 8} y={y(v) + 5} textAnchor="end" className="fill-muted-foreground">{show(v)}</text>)}
      <path d={line(0)} className="fill-none stroke-pay" strokeWidth={2} strokeDasharray="5 4" /><path d={line(1)} className="fill-none stroke-pay" strokeWidth={2} />
      {e.x.map((v, i) => <circle key={e.years[i]} cx={x(i + .5)} cy={y(v)} r={Math.min(4.5, Math.max(2.4, step * .3))} className={e.pay[i] > 0 ? 'fill-pay stroke-pay' : 'fill-popover stroke-foreground'} strokeWidth={1.4} />)}
      {e.years.map((v, i) => labels.has(v) && x(i + .5) < W - 16 && <text key={v} x={x(i + .5)} y={H - 4} textAnchor="middle" className="fill-muted-foreground">{v}</text>)}
    </svg>
    <p className="text-muted-foreground flex flex-wrap gap-x-5">{([[t.startLine, '5 4'], [t.fullLine, undefined]] as const).map(([label, dash]) => <span key={label} className="inline-flex items-center gap-1.5"><svg width={26} height={10} aria-hidden><line x1={0} x2={26} y1={5} y2={5} className="stroke-pay" strokeWidth={2} strokeDasharray={dash} /></svg>{label}</span>)}<span className="inline-flex items-center gap-1.5"><svg width={12} height={12} aria-hidden><circle cx={6} cy={6} r={4.5} className="fill-pay" /></svg>{t.paid}</span>{unit && <span>{name}, {unit}</span>}</p>
  </figure>
}
/** One series over the years, with the slowly moving level that is taken out for the second result. */
function Slow({years, v, label, of}: {years: number[], v: number[], label: string, of: (v: number) => string}) {
  const [ref, W] = useWidth(), usual = level(v, years), all = [...v, ...usual ?? []], lo = Math.min(...all), hi = Math.max(...all), L = 52, R = 8, H = 104, first = years[0], last = years[years.length - 1], x = (y: number) => L + 6 + (W - L - R - 12) * (y - first) / (last - first || 1), y = (w: number) => 8 + (H - 36) * (hi - w) / (hi - lo || 1), line = (w: number[]) => w.map((u, i) => `${x(years[i]).toFixed(1)},${y(u).toFixed(1)}`).join(' ')
  return <div ref={ref} className="min-w-0 overflow-hidden"><p>{label}</p><svg width={W} height={H} role="img" aria-label={label} className="block">
    {[hi, lo].map(w => <text key={w} x={L - 8} y={y(w) + 5} textAnchor="end" className="fill-muted-foreground">{of(w)}</text>)}
    <polyline points={line(v)} className="fill-none stroke-muted-foreground" strokeWidth={1.2} opacity={.6} />{v.map((w, i) => <circle key={years[i]} cx={x(years[i])} cy={y(w)} r={2.4} className="fill-foreground" />)}
    {usual && <polyline points={line(usual)} className="fill-none stroke-pay" strokeWidth={3} strokeLinejoin="round" />}
    <text x={L} y={H - 4} className="fill-muted-foreground">{first}</text><text x={W - R} y={H - 4} textAnchor="end" className="fill-muted-foreground">{last}</text></svg></div>
}
/** Index and loss side by side, each with its slow drift. */
export const Drift = ({e, t, name}: {e: Exact, t: Text, name: string}) => <figure className="text-sm"><figcaption className="text-muted-foreground flex flex-wrap items-center gap-x-2"><svg width={26} height={10} aria-hidden><line x1={0} x2={26} y1={5} y2={5} className="stroke-pay" strokeWidth={3} /></svg>{t.drift.level}</figcaption>
  <div className="mt-1 grid gap-3 sm:grid-cols-2"><Slow years={e.years} v={e.x} label={name} of={show} />{!e.yields && <Slow years={e.years} v={e.loss} label={t.lostTitle} of={pc} />}</div></figure>
/** The yield of each year, the yield expected from the other years, and by how much it fell short. */
export function YieldYears({y: {yields, usual, loss}, t}: {y: Yields, t: Text}) {
  const [ref, W] = useWidth(), years = [...yields.keys()], all = [...yields.values(), ...usual.values()], hi = Math.max(...all), L = 52, R = 8, H = 170, first = years[0], last = years[years.length - 1], x = (a: number) => L + 6 + (W - L - R - 12) * (a - first) / (last - first || 1), y = (v: number) => 10 + (H - 38) * (hi - v) / hi
  return <figure ref={ref} className="min-w-0 overflow-hidden"><figcaption className="text-muted-foreground">{t.yields.chart}</figcaption>
    <svg width={W} height={H} role="img" aria-label={t.yields.chart} className="block">
      {[hi, 0].map(v => <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} className="stroke-border" /><text x={L - 8} y={y(v) + 5} textAnchor="end" className="fill-muted-foreground">{show(v)}</text></g>)}
      {years.map(a => loss.get(a)! > 0 && <line key={a} x1={x(a)} x2={x(a)} y1={y(usual.get(a)!)} y2={y(yields.get(a)!)} className="stroke-loss" strokeWidth={4} opacity={.55} />)}
      <polyline points={years.map(a => `${x(a).toFixed(1)},${y(usual.get(a)!).toFixed(1)}`).join(' ')} className="fill-none stroke-pay" strokeWidth={2.5} strokeLinejoin="round" />
      {years.map(a => <circle key={a} cx={x(a)} cy={y(yields.get(a)!)} r={3} className="fill-foreground" />)}
      <text x={L} y={H - 4} className="fill-muted-foreground">{first}</text><text x={W - R} y={H - 4} textAnchor="end" className="fill-muted-foreground">{last}</text>
    </svg>
    <p className="text-muted-foreground flex flex-wrap gap-x-5"><span className="inline-flex items-center gap-1.5"><svg width={10} height={10} aria-hidden><circle cx={5} cy={5} r={3} className="fill-foreground" /></svg>{t.yields.got}</span><span className="inline-flex items-center gap-1.5"><svg width={26} height={10} aria-hidden><line x1={0} x2={26} y1={5} y2={5} className="stroke-pay" strokeWidth={2.5} /></svg>{t.yields.expected}</span><span className="inline-flex items-center gap-1.5"><svg width={10} height={14} aria-hidden><line x1={5} x2={5} y1={0} y2={14} className="stroke-loss" strokeWidth={4} opacity={.55} /></svg>{t.yields.short}</span></p>
  </figure>
}
export type Named = {kind: Kind, name: string, unit: string}
