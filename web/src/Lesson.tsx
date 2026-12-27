// Teaching mode: "How is the premium worked out?" in eight steps. Texts come from data/lesson.js (loaded when it opens), figures from lesson-figures.ts, pictures are drawn here.
import {useEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode} from 'react'
import {ChevronLeft, ChevronRight} from 'lucide-react'
import {first} from 'virtual:provinces'
import {Button} from '@/components/ui/button'
import {Dialog, DialogContent, DialogDescription, DialogTitle} from '@/components/ui/dialog'
import {figures, fill, words, type Figures} from './lesson-figures'
import {lessonText} from './load'
import type {lesson} from './lesson-text'
import {text, type Lang} from './text'

const PAID = 'var(--chart-1)', RAIN = 'var(--chart-2)', REST = '#a3a7ab', INK = '#262626'
type Mark = {k: number, label: string}
type Size = {w: number, h: number}

// One bar per value. `order` gives the places, so the bars move when it changes. The figure of the bar under the pointer stands at the top right
function Bars({w, h, v, order, colour, marks = [], line, below, tip}: Size & {v: number[], order?: number[], colour: (k: number) => string, marks?: Mark[], line?: {at: number, label: string}, below: string[], tip: (k: number) => string}) {
  const [on, setOn] = useState<number | null>(null), top = 40, base = h - 20, max = Math.max(...v), each = w / v.length, y = (q: number) => base - (base - top) * q / max, place = order ? order.reduce<number[]>((a, k, i) => { a[k] = i; return a }, []) : v.map((_, k) => k)
  return <>
    <text x={w} y={12} textAnchor="end" fontWeight="600">{on === null ? '' : tip(on)}</text>
    {v.map((q, k) => <g key={k} style={{transform: `translateX(${place[k] * each}px)`}} className="transition-transform duration-1000 motion-reduce:transition-none" onPointerEnter={() => setOn(k)} onPointerLeave={() => setOn(null)}>
      <rect width={each} height={h} fill="transparent" /><rect x={1} y={Math.min(y(q), base - 1)} width={each - 2} height={Math.max(1, base - y(q))} rx={Math.min(3, each / 4)} fill={colour(k)} stroke={on === k || marks.some(m => m.k === k) ? INK : 'none'} strokeWidth={1.5} /></g>)}
    {marks.map(({k, label}) => { const x = (place[k] + .5) * each; return <g key={label} style={{transform: `translateX(${x}px)`}} className="pointer-events-none transition-transform duration-1000 motion-reduce:transition-none"><text y={y(v[k]) - 7} textAnchor={x < 70 ? 'start' : x > w - 70 ? 'end' : 'middle'} x={x < 70 ? -each / 2 : x > w - 70 ? each / 2 : 0} fontWeight="600">{label}</text></g> })}
    {line && <g className="pointer-events-none"><line x2={w} y1={y(line.at)} y2={y(line.at)} stroke={INK} strokeWidth={2} strokeDasharray="5 4" /><text y={y(line.at) - 7} fontWeight="600" stroke="#fff" strokeWidth={3} paintOrder="stroke">{line.label}</text></g>}
    <line x2={w} y1={base} y2={base} stroke="#d4d4d4" />{below.map((b, i) => <text key={b} x={below.length > 2 ? w * i / below.length : i * w} y={h - 4} textAnchor={below.length < 3 && i ? 'end' : 'start'} fill="#525252">{b}</text>)}
  </>
}
// Payment by rain: full below the exit, nothing above the trigger. One dot per year; `at` is the year worked out in the text
function Curve({w, h, f, names, at, tip}: Size & {f: Figures, names: string[], at?: Mark, tip: (k: number) => string}) {
  const [on, setOn] = useState<number | null>(null), gap = f.trigger - f.exit, lo = Math.min(f.mm[f.driest], f.exit - gap) - 15, hi = f.trigger + gap * 1.7, top = 40, base = h - 20, x = (mm: number) => (mm - lo) / (hi - lo) * w, y = (p: number) => base - (base - top) * p
  return <>
    <text x={w} y={12} textAnchor="end" fontWeight="600">{on === null ? '' : tip(on)}</text>
    {[f.exit, f.trigger].map((q, i) => <g key={i}><line x1={x(q)} x2={x(q)} y1={top - 8} y2={base} stroke="#a3a3a3" strokeDasharray="4 4" /><text x={x(q)} y={top - 14} textAnchor={i ? 'start' : 'end'} fontWeight="600">{names[i]}</text><text x={x(q)} y={h - 4} textAnchor="middle" fill="#525252">{q.toFixed(1)}</text></g>)}
    <line x2={w} y1={base} y2={base} stroke="#d4d4d4" /><path d={`M0 ${y(1)}H${x(f.exit)}L${x(f.trigger)} ${y(0)}H${w}`} fill="none" stroke={PAID} strokeWidth={2.5} strokeLinejoin="round" /><text x={2} y={y(1) + 17} fill="#525252">100%</text><text x={w} y={y(0) - 8} textAnchor="end" fill="#525252">0%</text>
    {at && <path d={`M${x(f.mm[at.k])} ${base}V${y(f.pay[at.k])}H0`} fill="none" stroke={INK} strokeWidth={1.5} strokeDasharray="5 4" />}
    {f.mm.map((q, k) => q < hi && <g key={k} onPointerEnter={() => setOn(k)} onPointerLeave={() => setOn(null)}><circle cx={x(q)} cy={y(f.pay[k])} r={14} fill="transparent" /><circle cx={x(q)} cy={y(f.pay[k])} r={at?.k === k ? 7 : 4.5} fill={at && at.k !== k ? REST : INK} stroke="#fff" strokeWidth={2} /></g>)}
    {at && <text x={x(f.mm[at.k]) + 12} y={y(f.pay[at.k]) - 8} fontWeight="600">{at.label}</text>}
  </>
}
function Sum({w, h, f, names}: Size & {f: Figures, names: string[]}) {
  const k = w / f.premium, a = f.average * k, y = h / 2 - 16, pc = (v: number) => `${(100 * v).toFixed(1)}%`
  return <><rect y={y} width={a - 1} height={36} rx={4} fill={PAID} /><rect x={a + 1} y={y} width={w - a - 1} height={36} rx={4} fill={RAIN} /><text y={y - 10} fontWeight="600">{names[0]} {pc(f.average)}</text><text x={w} y={y - 10} textAnchor="end" fontWeight="600">{names[1]} {pc(f.extra)}</text><path d={`M.5 ${y + 46}v7H${w - .5}v-7`} fill="none" stroke={INK} /><text x={w / 2} y={y + 72} textAnchor="middle" fontWeight="600" fontSize="16">{names[2]} {pc(f.premium)}</text></>
}

export function Lesson({open, lang, place, onClose}: {open: boolean, lang: Lang, place: string, onClose: () => void}) {
  const L = text[lang], [steps, setSteps] = useState<typeof lesson | null>(null), [missing, setMissing] = useState(false), [i, setI] = useState(0), [picked, setPicked] = useState<number | null>(null), [sorted, setSorted] = useState(false), [formula, setFormula] = useState(false), [[W, H], setSize] = useState([innerWidth, innerHeight]), box = useRef<HTMLDivElement>(null)
  const f = useMemo(() => figures(first), []), year = (y: number) => lang === 'th' ? `พ.ศ. ${y + 543}` : `${y}`, short = (k: number) => `${f.years[k] + (lang === 'th' ? 543 : 0)}`, q = useMemo(() => words(f, place, year), [f, place, lang])
  useEffect(() => { if (!open) return; setI(0); setPicked(null); lessonText().then(t => { setMissing(false); setSteps(t) }, () => setMissing(true)) }, [open])
  useEffect(() => { const r = () => setSize([innerWidth, innerHeight]); addEventListener('resize', r); return () => removeEventListener('resize', r) }, [])
  // the second step first shows the years in calendar order, then sorts them
  useEffect(() => { if (i !== 1) return setSorted(i > 1); const id = setTimeout(() => setSorted(true), 900); return () => clearTimeout(id) }, [i, open])
  const s = steps?.[lang][i], count = steps?.[lang].length ?? 0, go = (d: number) => { if (i + d < 0 || i + d >= count) return; setI(i + d); setPicked(null); box.current?.scrollTo(0, 0) }
  const key = (e: KeyboardEvent) => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); go(d) } }
  const size = {w: Math.min(W - 32, 720) - (W < 640 ? 34 : 50), h: H < 720 ? 170 : 210}, mm = (v: number) => `${v.toFixed(1)} ${L.mm}`, pc = (v: number) => `${v.toFixed(1)}%`
  const ends = [short(0), short(f.years.length - 1)], paid = (k: number) => f.pay[k] > 0 ? PAID : REST, payTip = (k: number) => `${short(k)} · ${mm(f.mm[k])} · ${pc(100 * f.pay[k])}`
  const picture = (): ReactNode => {
    if (i === 0) return <Bars key="rain" {...size} v={f.rain} colour={() => RAIN} below={L.months} tip={k => `${L.months[Math.floor(k / 6)]} · ${mm(f.rain[k])}`} />
    if (i < 3) return <Bars key="years" {...size} v={f.mm} order={sorted ? f.order : undefined} colour={i === 2 ? paid : () => REST} marks={i === 1 ? [{k: f.driest, label: short(f.driest)}] : []} line={i === 2 ? {at: f.trigger, label: `${L.trigger} ${mm(f.trigger)}`} : undefined} below={sorted ? [L.driestEnd, L.wettestEnd] : ends} tip={k => `${short(k)} · ${mm(f.mm[k])}`} />
    if (i < 5) return <Curve key="curve" {...size} f={f} names={[L.exit, L.trigger]} at={i === 4 ? {k: f.year, label: `${short(f.year)} · ${q.pay}%`} : undefined} tip={payTip} />
    if (i === 5) return <Bars key="pay" {...size} v={f.pay.map(p => 100 * p)} colour={paid} line={{at: 100 * f.average, label: `${L.average} ${q.average}%`}} below={ends} tip={payTip} />
    if (i === 6) return <Sum {...size} f={f} names={[L.average, L.margin, L.premium]} />
    return <Bars key="loss" {...size} v={f.loss} colour={paid} marks={[{k: f.miss, label: `${short(f.miss)} · ${q.missLoss}%`}]} below={ends} tip={k => `${short(k)} · ${L.loss} ${pc(f.loss[k])}`} />
  }
  return <Dialog open={open} onOpenChange={o => !o && onClose()}><DialogContent ref={box} onKeyDown={key} className="max-h-[calc(100dvh-1.5rem)] gap-3 overflow-y-auto p-4 sm:max-w-[720px] sm:p-6" style={{background: '#fff', backdropFilter: 'none'}}>
    <DialogDescription className="pr-6 text-xs">{L.lesson}{s && ` · ${i + 1}/${count}`}</DialogDescription>
    <DialogTitle className="text-xl leading-snug" aria-live="polite">{s ? s.title : missing ? L.missing : L.lesson}</DialogTitle>
    {s && <>
      <p className="text-[15px] leading-relaxed">{fill(s.text, q)}</p>
      <figure className="grid gap-1"><figcaption className="text-muted-foreground text-xs">{fill(s.picture, q)}</figcaption><svg width={size.w} height={size.h} role="img" aria-label={fill(s.picture, q)} fontSize="12" fill={INK} className="overflow-visible">{picture()}</svg></figure>
      <details open={formula} onToggle={e => setFormula(e.currentTarget.open)} className="text-sm"><summary className="w-fit cursor-pointer rounded-sm font-medium">{L.formula}</summary><p className="text-muted-foreground mt-1 leading-relaxed">{fill(s.formula, q)}</p></details>
      <div className="grid gap-2 rounded-lg border border-neutral-200 bg-neutral-50 p-3"><p className="text-sm leading-relaxed font-medium">{fill(s.ask, q)}</p>
        <div className="flex flex-wrap gap-2">{s.options.map((o, k) => <Button key={o} size="sm" variant={picked !== null && k === s.right ? 'default' : 'outline'} aria-pressed={picked === k} className="border-neutral-300" onClick={() => setPicked(k)}>{o}</Button>)}</div>
        <p role="status" className="text-sm leading-relaxed empty:hidden">{picked !== null && <><b>{picked === s.right ? L.correct : L.wrong}</b> {fill(s.answer, q)}</>}</p></div>
      <div className="flex items-center justify-between gap-2"><Button variant="outline" className="border-neutral-300" disabled={!i} onClick={() => go(-1)}><ChevronLeft />{L.back}</Button><Button onClick={() => i + 1 < count ? go(1) : onClose()}>{i + 1 < count ? <>{L.forward}<ChevronRight /></> : L.finish}</Button></div>
      <p className="text-muted-foreground text-xs leading-relaxed">{L.lessonNote}</p></>}
  </DialogContent></Dialog>
}
