import {useEffect, useMemo, useRef, useState} from 'react'
import {ChevronLeft, ChevronRight, CodeXml, Database, GraduationCap, LoaderCircle, Minus, Pause, Play, Plus} from 'lucide-react'
import {Bar, BarChart, Cell} from 'recharts'
import {Alert, AlertTitle} from '@/components/ui/alert'
import {Badge} from '@/components/ui/badge'
import {Button} from '@/components/ui/button'
import {Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle} from '@/components/ui/card'
import {ChartContainer} from '@/components/ui/chart'
import {Combobox} from '@/components/ui/combobox'
import {Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle} from '@/components/ui/dialog'
import {Separator} from '@/components/ui/separator'
import {Slider} from '@/components/ui/slider'
import {Tabs, TabsList, TabsTrigger} from '@/components/ui/tabs'
import {cn} from '@/lib/utils'
import {first, list, type Ds} from 'virtual:provinces'
import {CountryMap} from './country'
import {gradient, SCALE} from './ramp'
import {Lesson} from './Lesson'
import {byChance, payout, premium, terms} from './contract'
import {province} from './load'
import poster from './poster.jpg'
import {createScene} from './scene.js'
import {published} from './site'
import {text, type Idx, type Lang, type Place, type Verdict} from './text'

type View = 'farm' | 'area' | 'map' | 'region' | 'country'
const NAME: Record<Ds, string> = {chirps: 'CHIRPS', power: 'NASA POWER', era5land: 'ERA5-Land'}, DATASETS = Object.keys(NAME) as Ds[], PLACES: Place[] = ['field', 'gauge', 'house'], IDX: Idx[] = ['run', 'driest30', 'total']
const BADGE: Record<Verdict, 'default' | 'secondary' | 'destructive' | 'outline'> = {ok: 'default', miss: 'destructive', extra: 'secondary', none: 'outline'}

const PROVINCES = list.map(p => ({value: p.slug, th: p.th, en: p.en, more: p.slug === 'nakhon-ratchasima' ? 'Korat โคราช' : ''}))

export default function App() {
  const [lang, setLang] = useState<Lang>('th'), [ds, setDs] = useState<Ds>('chirps'), [idx, setIdx] = useState<Idx>('run'), [yi, setYi] = useState(first.years.indexOf(2019)), [K, setK] = useState(first), [slug, setSlug] = useState(first.slug)
  const [step, setStep] = useState(9), [play, setPlay] = useState(false), [done, setDone] = useState(false), [started, setStarted] = useState(false), [place, setPlace] = useState<Place | null>(null), [ready, setReady] = useState(false), [view, setView] = useState<View>('farm'), [cell, setCell] = useState<number | null>(null), [span, setSpan] = useState<'week' | 'season'>('week'), [missing, setMissing] = useState(false)
  const now = useRef<object>({}), canvas = useRef<HTMLCanvasElement>(null), tags = useRef<Record<string, HTMLElement | null>>({}), scene = useRef<any>(null), L = text[lang]
  const [share, setShare] = useState(20), wanted = useRef(first.slug), provinceName = list.find(p => p.slug === K.slug)![lang]
  // the region shown on the flat map if it is not the chosen province's own; null again when that map closes
  const [reg, setReg] = useState<number | null>(null), flat = view === 'region' || view === 'country'
  useEffect(() => { if (!flat) setReg(null) }, [flat])
  const verdict = (pay: number, y: number): Verdict => pay > 0 ? (K.worst9[y] ? 'ok' : 'extra') : (K.worst9[y] ? 'miss' : 'none')
  // the numbers on the page change together, once the chosen province's file is there
  const pickProvince = (s: string) => { wanted.current = s; setSlug(s); setReg(null); province(s).then(p => { if (wanted.current === s) { setMissing(false); setK(p) } }, () => { if (wanted.current === s) { setMissing(true); setSlug(wanted.current = K.slug) } }) }
  const pickOnMap = (s: string) => { pickProvince(s); scene.current?.go('map') }
  const [built, setBuilt] = useState(0), [gone, setGone] = useState(false)
  useEffect(() => { if (!ready) return; const id = setTimeout(() => setGone(true), 900); return () => clearTimeout(id) }, [ready])
  const [lesson, setLesson] = useState(false), [sources, setSources] = useState(false)
  useEffect(() => { scene.current?.hold(lesson) }, [lesson, ready])
  const own = useMemo(() => Object.fromEntries(DATASETS.map(d => { const x = K.datasets[d].index[idx].value.map(v => idx === 'run' ? v : -v), [t, e] = terms(x, 1 - share / 100), pay = payout(x, t, e); return [d, {pay, trigger: Math.abs(t), premium: premium(pay), paid: pay.filter(p => p > 0).length, hit: pay.filter((p, k) => p > 0 && K.worst9[k]).length}] })) as Record<Ds, {pay: number[], trigger: number, premium: number, paid: number, hit: number}>, [K, idx, share])
  useEffect(() => { let gone = false; const id = setTimeout(async () => { const s: any = await createScene(canvas.current, first, {tags: tags.current, onStep: setStep, onPick: setPlace, onView: setView, onCell: setCell, onMissing: setMissing, onLoad: setBuilt, onEnd: (e: boolean) => { setDone(e); if (e) setPlay(false) }}); if (gone) return s.dispose(); scene.current = s; s.set({...now.current}); (window as any).__scene = s.debug; setReady(true); if (queued.current) s.start() }, 60); return () => { gone = true; clearTimeout(id); scene.current?.dispose() } }, [])
  useEffect(() => { now.current = {ds, yi, season: span === 'season', province: K}; scene.current?.set({...now.current}) }, [ds, yi, span, K])
  const [lo, hi] = SCALE[span], day = step % 6 * 5 + 1, dates = `${day}–${step % 6 < 5 ? day + 4 : [31, 31, 30, 31][Math.floor(step / 6)]} ${L.months[Math.floor(step / 6)]}`
  useEffect(() => { document.documentElement.lang = lang; document.title = L.title }, [lang, L])
  const queued = useRef(false)
  const begin = () => { setStarted(true); setPlay(true); if (scene.current) scene.current.start(); else queued.current = true }
  const run = (on: boolean) => { setPlay(on); scene.current?.set(on && done ? {play: on, t: 0} : {play: on}) }
  const pickYear = (y: number) => { setYi(y); setPlay(true); scene.current?.set({yi: y, t: 0, play: true}) }
  const seek = (k: number) => { setPlay(false); scene.current?.set({t: k >= 23 ? 24 : k, play: false}) }
  const D = K.datasets[ds], I = D.index[idx], O = own[ds], num = (x: number) => x.toLocaleString('en-US', {maximumFractionDigits: idx === 'run' ? 1 : 0}), year = lang === 'th' ? `พ.ศ. ${K.years[yi] + 543}` : `${K.years[yi]}`
  const agree = new Set(DATASETS.map(d => own[d].pay[yi] > 0)).size === 1, rainMax = Math.max(...DATASETS.flatMap(d => K.datasets[d].rain[yi]))
  const value: Record<Place, string> = {gauge: `${D.rain[yi][step].toFixed(0)} ${L.mm} / ${L.per}`, field: done ? `${L.loss} ${K.loss[yi].toFixed(1)}%` : '', house: done ? `${Math.round(O.pay[yi] * 100)}% ${L.of}` : ''}

  return <>
    {/* moves by itself while the scene is being built: these two run without the main thread */}
    <div className={cn('fixed inset-0 overflow-hidden', gone && 'hidden')}><img src={poster} alt="" className="drift size-full object-cover" /><div className="shower absolute -inset-[130px]" /></div>
    <canvas ref={canvas} className={cn('fixed inset-0 size-full touch-none transition-opacity duration-500', !ready && 'opacity-0')} />
    {PLACES.map(p => <Button key={p} ref={e => { tags.current[p] = e }} variant="outline" size="sm" onClick={() => setPlace(p)} className={cn('glass fixed top-0 left-0 h-auto flex-col items-start gap-0 px-2.5 py-1 text-xs leading-snug transition-none', !started && 'hidden')}>{L[p]}{value[p] && <span className="text-muted-foreground tabular-nums">{value[p]}</span>}</Button>)}

    <Button ref={e => { tags.current.here = e }} variant="outline" size="sm" onClick={() => scene.current.go('farm')} className={cn('glass fixed top-0 left-0 h-auto px-2.5 py-1 text-xs leading-snug transition-none', !started && 'hidden')}>{L.here}</Button>

    <Tabs value={lang} onValueChange={v => setLang(v as Lang)} className="fixed top-3 right-3 z-10"><TabsList className="glass border bg-card"><TabsTrigger value="th">ไทย</TabsTrigger><TabsTrigger value="en">EN</TabsTrigger></TabsList></Tabs>

    {!started && <Card className="fixed inset-x-3 bottom-3 gap-4 sm:right-auto sm:bottom-10 sm:left-10 sm:w-[430px]">
      <CardHeader><CardDescription>{provinceName} · {L.sub}</CardDescription><CardTitle className="text-4xl leading-snug font-semibold tracking-tight">{L.title}</CardTitle></CardHeader>
      <CardContent className="text-base leading-relaxed">{L.lead}</CardContent>
      <CardFooter className="flex-col items-start gap-4"><div className="flex flex-wrap gap-2"><Button size="lg" onClick={begin}><Play />{L.start}</Button><Button size="lg" variant="outline" onClick={() => setLesson(true)}><GraduationCap />{L.learn}</Button>{published && <Button size="lg" variant="outline" asChild><a href={published.code} target="_blank" rel="noreferrer"><CodeXml />{L.codeLink}</a></Button>}</div><p className="text-muted-foreground text-xs leading-relaxed">{L.why}</p><p className="text-muted-foreground text-xs leading-relaxed">{L.by}</p><Button size="sm" variant="outline" onClick={() => setSources(true)}><Database />{L.sources}</Button></CardFooter>
    </Card>}

    {started && <Button variant="outline" onClick={() => setLesson(true)} aria-label={L.lesson} className="glass bg-card fixed top-3 right-[104px] z-10"><GraduationCap /><span className="max-lg:hidden">{L.lesson}</span></Button>}
    <Lesson open={lesson} lang={lang} place={list[0][lang]} onClose={() => setLesson(false)} />

    {!ready && <Card role="status" className={cn('fixed left-1/2 w-60 -translate-x-1/2 gap-2 px-4 py-3 text-sm', started ? 'top-1/2' : 'top-16 sm:top-3')}><div className="flex items-center gap-2"><LoaderCircle className="size-4 animate-spin" />{L.loading}<span className="ml-auto tabular-nums" aria-hidden>{Math.round(built * 100)}%</span></div><div className="h-1 overflow-hidden rounded-full bg-black/10" aria-hidden><div className="bg-primary h-full origin-left transition-transform duration-500" style={{transform: `scaleX(${built})`}} /></div></Card>}
    {started && <CountryMap open={flat} level={view === 'country' ? 'country' : 'region'} lang={lang} slug={slug} yi={yi} year={year} reg={reg} onRegion={r => { setReg(r); scene.current?.go('region') }} onPick={pickOnMap} onZoom={f => scene.current?.zoom(f)} onMissing={setMissing} />}
    {started && <>
      <Card className="fixed top-3 left-3 z-10 gap-0 px-4 py-2.5 max-sm:py-1.5"><div className="flex items-center justify-between gap-2"><CardTitle className="leading-snug">{L.title}</CardTitle><Button variant="ghost" size="sm" onClick={() => setSources(true)} aria-label={L.sources} className="-my-1 -mr-2 h-7 px-2 text-xs has-[>svg]:px-2"><Database /><span className="max-sm:hidden">{L.sources}</span></Button></div><CardDescription className="flex items-center gap-1.5 text-xs"><Combobox value={slug} onChange={flat ? pickOnMap : pickProvince} options={PROVINCES.map(p => ({value: p.value, label: p[lang], search: `${p.th} ${p.en} ${p.more}`}))} label={L.province} placeholder={L.find} empty={L.notFound} className="text-foreground h-7 bg-(--secondary) px-2 text-[13px]" /><span className="max-sm:hidden">{L.sub}</span></CardDescription></Card>

      <div className="fixed top-[88px] left-3 max-sm:top-[78px] grid w-fit gap-2">
        <div className="flex gap-2 max-sm:gap-1.5"><Tabs value={view} onValueChange={v => scene.current?.go(v)}><TabsList className="glass bg-card">{(['farm', 'area', 'map', 'region', 'country'] as View[]).map(v => <TabsTrigger key={v} value={v} className="text-[13px] max-sm:px-1.5">{L[v]}</TabsTrigger>)}</TabsList></Tabs><Button variant="outline" size="icon" className="glass" disabled={view === 'region' && reg !== null} onClick={() => scene.current?.zoom(.5)} aria-label={L.zoomIn}><Plus /></Button><Button variant="outline" size="icon" className="glass" disabled={view === 'country'} onClick={() => scene.current?.zoom(2)} aria-label={L.zoomOut}><Minus /></Button></div>
        {missing && <Alert role="status" className="glass w-[280px] py-2"><AlertTitle className="line-clamp-none">{L.missing}</AlertTitle></Alert>}
        {view === 'map' && <Card className="w-[280px] gap-2 p-4 max-lg:p-3"><CardTitle className="text-sm leading-snug max-lg:hidden">{L.mapTitle}</CardTitle><Tabs value={span} onValueChange={v => setSpan(v as 'week' | 'season')}><TabsList className="w-full">{(['week', 'season'] as const).map(v => <TabsTrigger key={v} value={v} className="text-[13px]">{L[v]}</TabsTrigger>)}</TabsList></Tabs><div className="text-sm tabular-nums">{NAME[ds]} · {span === 'week' && `${dates} `}{year}</div><div className="h-2.5 rounded-full" style={{background: gradient}} /><div className="flex justify-between text-xs tabular-nums"><span>{lo ? '≤' : ''}{lo}</span><span>{(lo + hi) / 2}</span><span>≥{hi} {L.mm}</span></div><p className="text-muted-foreground text-xs leading-relaxed">{L.mapNote(K.map.datasets[ds].cells)}</p>{cell !== null && !missing && <div className="text-sm font-medium tabular-nums">{L.cell} {cell.toLocaleString('en-US')} {L.mm}</div>}<p className="text-muted-foreground text-xs leading-relaxed max-lg:hidden">{L.scale}</p></Card>}
      </div>

      <Card className={cn('fixed inset-x-3 bottom-[176px] gap-3 py-4 lg:inset-x-auto lg:top-[52px] lg:right-3 lg:bottom-auto lg:w-[360px] lg:gap-2 lg:py-2.5', flat && 'max-lg:hidden')}>
        <CardHeader className={cn('grid-cols-[1fr_auto] items-end px-4 lg:px-5', view === 'map' && 'max-lg:hidden')}><div><CardDescription>{L.year}</CardDescription><CardTitle className="text-2xl leading-snug font-semibold tracking-tight tabular-nums">{year}</CardTitle></div><div className="text-right"><CardDescription>{L.loss}</CardDescription><div className="text-2xl leading-snug font-semibold tracking-tight tabular-nums">{K.loss[yi].toFixed(1)}%</div></div></CardHeader>
        <Separator className="max-lg:hidden" />
        <CardContent className="grid gap-3 px-4 lg:gap-2 lg:px-5">
          <div className={cn('grid gap-1.5', view === 'map' && 'max-lg:hidden')}><span className="text-sm font-medium max-lg:hidden">{L.index}</span><Tabs value={idx} onValueChange={v => setIdx(v as Idx)}><TabsList className="w-full">{IDX.map(i => <TabsTrigger key={i} value={i} className="px-1 text-[13px]">{L[i]}</TabsTrigger>)}</TabsList></Tabs><p className="text-muted-foreground text-[13px] leading-relaxed">{L.rule[idx](num(I.value[yi]), num(O.trigger))}</p></div>
          {/* one row; from the fourth dataset on it scrolls sideways, so the panel does not grow */}
          <div className={cn('-m-px grid grid-flow-col gap-1.5 overflow-x-auto p-px', !done && view !== 'map' && 'max-lg:hidden')} style={{gridAutoColumns: DATASETS.length > 3 ? '29%' : 'calc((100% - .75rem) / 3)'}}>{DATASETS.map(d => { const v = verdict(own[d].pay[yi], yi); return <Button key={d} variant="outline" aria-pressed={d === ds} onClick={() => setDs(d)} className={cn('h-auto min-w-0 flex-col items-start justify-start gap-0.5 px-1.5 py-2 whitespace-normal', d === ds && 'border-primary ring-primary ring-1')}><span className="text-muted-foreground text-xs whitespace-nowrap">{NAME[d]}</span><span className="text-2xl leading-snug font-semibold tabular-nums">{done ? `${Math.round(own[d].pay[yi] * 100)}%` : '–'}</span>{done ? <Badge variant={BADGE[v]} className="rounded-md px-1.5 text-left leading-tight whitespace-normal">{L[v]}</Badge> : <Badge variant="outline" className="rounded-md px-1.5 text-left leading-tight whitespace-normal">{L.wait}</Badge>}</Button> })}</div>
          <div className={cn('grid gap-1.5', (!done || view === 'map') && 'max-lg:hidden')}><div className="flex justify-between text-sm"><span className="font-medium">{L.own}</span><span className="text-muted-foreground tabular-nums">{share}%</span></div><Slider value={[share]} min={10} max={50} step={1} onValueChange={([v]) => setShare(v)} aria-label={L.ownRule(share)} className="py-1" /><p className="text-[13px] leading-relaxed tabular-nums">{L.ownRule(share)} {L.result(O.paid, O.hit, byChance(O.paid, 9, K.years.length).toFixed(1), (O.premium * 100).toFixed(0))}</p><p className="text-muted-foreground text-xs leading-snug lg:leading-tight">{L.search} <span className="max-lg:hidden">{L.held} {L.note}</span><button className="font-medium underline underline-offset-2 lg:hidden" onClick={() => setPlace('house')}>{L.more}</button></p></div>
          {done && <Alert className="py-1.5 max-lg:hidden"><AlertTitle className="line-clamp-none">{!agree ? L.differ : !(own[DATASETS[0]].pay[yi] > 0) ? L.sameNone : new Set(DATASETS.map(d => Math.round(own[d].pay[yi] * 100))).size === 1 ? L.same : L.sameUneven}</AlertTitle></Alert>}
        </CardContent>
      </Card>

      {/* on the flat maps only the years stay, so that the map can use the height */}
      <Card className={cn('fixed inset-x-3 bottom-3 py-3', flat && 'lg:left-auto lg:w-[360px]')}>
        <CardContent className={cn('grid grid-cols-[auto_1fr] items-center gap-x-4 gap-y-2 px-4 lg:grid-cols-[auto_1fr_auto_1.1fr]', flat && 'grid-cols-1 lg:grid-cols-1')}>
          {!flat && <><Button size="icon" className="rounded-full" onClick={() => run(!play)} aria-label={play ? L.pause : L.play}>{play ? <Pause /> : <Play />}</Button>
          <div className="min-w-0">
            <div className="flex justify-between text-xs"><span className="text-muted-foreground">{L.rainTitle}</span><span className="tabular-nums">{L.months[Math.floor(step / 6)]} · {D.rain[yi][step].toFixed(0)} {L.mm}</span></div>
            <ChartContainer config={{r: {label: L.gauge}}} className="aspect-auto h-9 w-full lg:h-11"><BarChart data={D.rain[yi].map(r => ({r, m: rainMax}))} margin={{top: 2, bottom: 0, left: 0, right: 0}} barCategoryGap={2}><Bar dataKey={(q: any) => q.r / q.m} isAnimationActive={false} radius={2} minPointSize={1}>{D.rain[yi].map((_, k) => <Cell key={k} fill={k <= step ? 'var(--chart-2)' : 'var(--chart-3)'} />)}</Bar></BarChart></ChartContainer>
            <Slider value={[step]} max={23} step={1} onValueChange={([k]) => seek(k)} aria-label={L.rainTitle} className="py-1" />
          </div>
          <Separator orientation="vertical" className="max-lg:hidden data-[orientation=vertical]:h-14" /></>}
          <div className={cn('min-w-0', !flat && 'col-span-2 lg:col-span-1')}>
            <div className="flex items-center justify-between text-xs"><span className="text-muted-foreground flex flex-wrap items-center gap-x-2">{L.strip}<span className="flex items-center gap-1"><span className="size-2 rounded-xs bg-(--chart-1)" />{L.paid}</span></span><span className="flex"><Button variant="ghost" size="icon" className="size-6" disabled={yi === 0} onClick={() => pickYear(yi - 1)} aria-label={L.prev}><ChevronLeft /></Button><Button variant="ghost" size="icon" className="size-6" disabled={yi === 43} onClick={() => pickYear(yi + 1)} aria-label={L.next}><ChevronRight /></Button></span></div>
            <ChartContainer config={{l: {label: L.loss}}} className="aspect-auto h-8 w-full cursor-pointer lg:h-13"><BarChart data={K.loss.map((l, k) => ({l, k}))} margin={{top: 2, bottom: 0, left: 0, right: 0}} barCategoryGap={1} onClick={(e: any) => e?.activeTooltipIndex != null && pickYear(+e.activeTooltipIndex)}><Bar dataKey="l" isAnimationActive={false} radius={2} minPointSize={2}>{K.loss.map((_, k) => <Cell key={k} fill={O.pay[k] > 0 ? 'var(--chart-1)' : 'var(--chart-3)'} stroke={k === yi ? 'var(--foreground)' : 'none'} strokeWidth={1.5} />)}</Bar></BarChart></ChartContainer>
          </div>
        </CardContent>
      </Card>
    </>}

    <Dialog open={sources} onOpenChange={setSources}><DialogContent className="max-h-[calc(100dvh-1.5rem)] overflow-y-auto"><DialogHeader className="text-left"><DialogTitle className="leading-snug">{L.sources}</DialogTitle><DialogDescription>{L.sourcesNote}</DialogDescription></DialogHeader><dl className="grid gap-3 text-sm leading-relaxed">{L.credit.map(([what, who]) => <div key={what}><dt className="font-medium">{what}</dt><dd className="text-muted-foreground">{who}</dd></div>)}</dl></DialogContent></Dialog>
    <Dialog open={!!place} onOpenChange={o => !o && setPlace(null)}><DialogContent aria-describedby={undefined}>{place && <DialogHeader className="text-left"><DialogTitle className="leading-snug">{L.info[place][0]}</DialogTitle><DialogDescription className="text-foreground text-[15px] leading-relaxed">{L.info[place][1]}</DialogDescription><p className="text-muted-foreground text-sm leading-relaxed">{L.info[place][2]}{place === 'house' && ` ${L.held}`}</p></DialogHeader>}</DialogContent></Dialog>
  </>
}
