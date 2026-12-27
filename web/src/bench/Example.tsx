// The example: twelve made-up seasons, one field each, one line to set, and what luck alone would do. The 3D land comes from a file of its own and only when this page is opened
import {ArrowRight, Banknote, LoaderCircle} from 'lucide-react'
import {Slider as Primitive} from 'radix-ui'
import {useEffect, useRef, useState} from 'react'
import {Button} from '@/components/ui/button'
import {Card} from '@/components/ui/card'
import opening from '../land/still.webp'
import fields from '../land/fields.webp'
import {Loading} from './ui'
import {Sign} from './charts'
import {BAD, byLuck, marks, MAX, MIN, paid, RAIN, score, START, STEP} from './game.ts'
import type {Text} from './text.ts'
export type Land = {hold: (on: boolean) => void, film: () => void, play: (mm: number[], landed: () => void, now: boolean) => void, harvest: (bad: number[], now: boolean) => void, dispose: () => void}
type On = {place?: ((k: number, x: number, y: number) => void) | null, tooSlow?: (() => void) | null, part?: number, progress?: ((v: number) => void) | null}
type Maker = {create: (el: HTMLCanvasElement, on: On) => Promise<Land>}
export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches, saving = () => !!(navigator as {connection?: {saveData?: boolean}}).connection?.saveData
/** True where nothing should move or cannot. */
export const still = () => calm() || saving() || !document.createElement('canvas').getContext('webgl2')
/** The 3D land, from the file land.js beside this page. A page opened alone does without it. */
let file: Promise<Maker> | null = null
const maker = () => file ??= new Promise<Maker>((yes, no) => { const s = document.createElement('script'); s.src = 'land.js'; s.onload = () => { const m = (window as unknown as {basisLand?: Maker}).basisLand; if (m) yes(m); else no() }; s.onerror = no; document.head.append(s) })

/** One land for all pages: it is built once, and its canvas moves to the page that shows it. Away from a page it stands still. */
let stage: {el: HTMLCanvasElement, on: On, land: Promise<Land>} | null = null
export function borrow(home: HTMLElement) {
  if (!stage) { const el = document.createElement('canvas'), on: On = {}; el.setAttribute('aria-hidden', 'true'); el.className = 'absolute inset-0 h-full w-full'; home.append(el); stage = {el, on, land: new Promise<void>(r => setTimeout(r, 60)).then(maker).then(m => m.create(el, on))}; stage.land.catch(() => { stage = null }) }
  else home.append(stage.el)
  return stage
}
export function giveUp() { stage?.land.then(l => l.dispose()).catch(() => {}); stage = null }

export function Example({t}: {t: Text}) {
  const [ready, setReady] = useState(false), [part, setPart] = useState(0), [plain, setPlain] = useState(false), [line, setLine] = useState(START), [set, setSet] = useState(START), [told, setTold] = useState<'no' | 'soon' | 'yes'>('no'), [seen, setSeen] = useState<number[]>([]), [picked, setPicked] = useState<number | null>(null)
  const canvas = useRef<HTMLDivElement>(null), land = useRef<Land | null>(null), signs = useRef<(HTMLElement | null)[]>([]), at = useRef(told); at.current = told
  const place = (k: number, x: number, y: number) => { const e = signs.current[k], c = canvas.current; if (e && c) e.style.transform = `translate(${(x * c.clientWidth).toFixed(1)}px,${(y * c.clientHeight).toFixed(1)}px) translate(-50%,-100%)` }
  useEffect(() => {
    if (still()) return setPlain(true)
    let gone = false; const b = borrow(canvas.current!); b.on.place = place; b.on.tooSlow = null; b.on.progress = setPart; setPart(b.on.part ?? 0)
    b.land.then(l => { if (gone) return; land.current = l; l.hold(false); l.play(RAIN, () => {}, true); if (at.current !== 'no') l.harvest(BAD, true); setReady(true) }).catch(() => { if (!gone) setPlain(true) })
    return () => { gone = true; land.current = null; b.on.place = b.on.progress = null; b.el.remove() }
  }, [])
  const show = () => { setSeen([line]); setSet(line); land.current?.harvest(BAD, false); if (calm()) setTold('yes'); else setTold('soon') }
  useEffect(() => { if (told !== 'soon') return; const w = setTimeout(() => setTold('yes'), 2000); return () => clearTimeout(w) }, [told])
  // Every line tried after the harvest was seen is one more version
  const commit = (v: number) => { setSet(v); if (told === 'yes') setSeen(s => s.includes(v) ? s : [...s, v]) }
  const pays = paid(line), mark = marks(line), s = score(set), luck = byLuck(set), done = told === 'yes', num = (v: number) => v.toFixed(Number.isInteger(v) ? 0 : 1)

  return <main className={`flex flex-1 flex-col gap-3 px-3 pt-3 pb-3 sm:px-5 sm:pb-5 ${done ? 'lg:flex-row' : ''}`}>
        <div className="land relative flex min-h-[360px] flex-1 overflow-hidden rounded-3xl">
      <img src={plain ? opening : fields} alt="" className={`absolute inset-0 h-full w-full object-cover ${plain ? '' : 'scale-110 blur-md'}`} />
      <div ref={canvas} aria-hidden className={`absolute inset-0 transition-opacity duration-700 ${ready ? '' : 'opacity-0'}`} />
      {!ready && !plain && <Loading className="absolute top-1/2 left-1/2 z-10 -translate-1/2" part={part} text={t.game.wait} />}
      <ul aria-label={t.game.fields} className={ready ? 'landed absolute inset-0' : !plain ? 'invisible absolute' : 'enter relative m-auto mt-32 grid w-full max-w-4xl grid-cols-6 gap-1 px-2 sm:gap-2'}>
        {RAIN.map((mm, k) => <li key={k} data-field ref={e => { signs.current[k] = e }} className={ready ? 'absolute top-0 left-0' : `flat flex justify-center rounded-md pt-8 pb-2 ${told === 'no' ? 'green' : BAD.includes(k) ? 'broken' : 'gold'}`} style={ready ? undefined : {transform: 'none'}}>
          <button type="button" className={`press group relative flex flex-col items-center rounded-md outline-none ${picked === k ? 'bg-black/35 ring-4 ring-black/35' : ''}`} aria-pressed={picked === k} onClick={() => setPicked(picked === k ? null : k)} aria-label={t.game.field(k + 1, mm, pays[k], done ? BAD.includes(k) : null)}>
            <span aria-hidden className={`absolute -top-7 z-20 ${picked === k ? 'pop block' : 'hidden'} rounded-md bg-black/80 text-white px-2 py-0.5 text-sm whitespace-nowrap tabular-nums group-hover:block group-focus-visible:block`}>{mm} {t.units.rain}</span>
            <span aria-hidden className="grid size-6 place-items-center sm:size-7">{done ? mark[k] !== 'none' && <span className="appear-now grid size-full place-items-center rounded-full bg-popover shadow-md"><svg width="18" height="18"><Sign kind={mark[k]} x={9} y={9} r={8} /></svg></span> : pays[k] && <span className="pop grid size-full place-items-center rounded-full bg-pay text-white shadow-md"><Banknote className="size-4" /></span>}</span>
            <span aria-hidden className={`tube relative mt-1 block w-4 overflow-hidden rounded-sm sm:w-5 ${pays[k] ? 'ring-2 ring-white' : ''}`}><span className="absolute inset-x-0 bottom-0 bg-linear-to-t from-[#1f66bd] to-[#7dbbff]" style={{height: `${mm / 2.8}%`}} /><span className="absolute inset-x-0 h-0.5 bg-white shadow-[0_0_3px_#000]" style={{bottom: `${line / 2.8}%`}} /></span>
            <span aria-hidden className="mt-1 text-sm font-semibold whitespace-nowrap text-white tabular-nums [text-shadow:0_1px_3px_#000,0_0_8px_#000a]">{k ? k + 1 : `${t.game.year} 1`}</span>
          </button></li>)}
      </ul>
      <div className="lit pointer-events-none absolute inset-x-0 top-0 bg-linear-to-b from-black/55 to-transparent px-5 pt-5 pb-14 text-center text-white"><h1 tabIndex={-1} data-focus className="text-xl font-semibold text-balance outline-none sm:text-3xl">{t.game.ask}</h1><p className="mx-auto mt-1.5 max-w-2xl text-sm text-balance sm:text-base">{done ? t.game.after : t.game.task}</p></div>
    </div>
    {/* The harvest waits until the rain of every field can be seen: without it there would be nothing to compare */}
    <Card className={`mx-auto w-full max-w-4xl gap-3 px-4 py-4 sm:px-6 ${done ? 'lg:w-[380px] lg:self-center lg:gap-5 lg:py-7' : ''}`}>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <div className="min-w-0 flex-1 basis-64"><p className="flex items-baseline justify-between gap-2 font-medium"><span>{t.game.line}</span><b className="text-xl whitespace-nowrap tabular-nums">{line} {t.units.rain}</b></p>
          <Primitive.Root data-slot="slider" min={MIN} max={MAX} step={STEP} value={[line]} onValueChange={([v]) => setLine(v)} onValueCommit={([v]) => commit(v)} disabled={told === 'soon'} className="relative flex h-9 transition-opacity data-[disabled]:opacity-50 w-full touch-none items-center select-none"><Primitive.Track className="bg-accent relative h-2 grow overflow-hidden rounded-full"><Primitive.Range className="bg-primary absolute h-full" /></Primitive.Track><Primitive.Thumb aria-label={t.game.line} aria-valuetext={`${line} ${t.units.rain}`} className="border-primary focus-visible:ring-ring block size-6 rounded-full border-2 bg-white shadow-sm outline-none focus-visible:ring-4" /></Primitive.Root></div>
        {!done && <Button size="lg" className="w-full sm:w-auto" aria-disabled={told === 'soon' || !(ready || plain)} onClick={() => told === 'no' && (ready || plain) && show()}>{told === 'soon' ? <><LoaderCircle aria-hidden className="animate-spin" />{t.reply.cutting}</> : t.game.show}</Button>}
      </div>
      <div role="status" className="space-y-2 empty:hidden">{done && <><p className="text-lg leading-snug font-semibold sm:text-xl">{t.game.result(s.right, s.bad, num(s.luck))}</p>
        <p>{luck.tells ? t.game.byLuck(luck.percent) : t.game.empty}</p>
        {seen.length > 1 && <p key={seen.length} className="appear-now bg-muted rounded-2xl px-4 py-2 font-medium">{t.game.tried(seen.length)}</p>}</>}</div>
      {done && <><div className="flex flex-wrap gap-x-4 gap-y-1 text-sm">{(['right', 'wrong', 'missed'] as const).map(o => <span key={o} className="inline-flex items-center gap-1.5"><svg width={18} height={18} aria-hidden><Sign kind={o} x={9} y={9} r={8} /></svg>{t.signs[o]}</span>)}</div>
        <div className="flex flex-wrap gap-2"><Button asChild size="lg"><a href="#/test">{t.testMine}<ArrowRight aria-hidden className="go" /></a></Button><Button asChild size="lg" variant="secondary"><a href="#/example/result">{t.fullExample}</a></Button></div></>}
    </Card>
  </main>
}
