import {ChevronLeft, ChevronRight, Languages, Pause, Play, RotateCcw} from 'lucide-react'
import {useEffect, useRef, useState} from 'react'
import {Button} from '@/components/ui/button'
import {Card} from '@/components/ui/card'
import {example} from '../../../results/web_bench_page.json'
import {startLang} from '../bench/page.ts'
import {createField} from './scene.js'
import {count, story, text, type Outcome} from './story.ts'
type Scene = Awaited<ReturnType<typeof createField>>
const KINDS: Outcome[] = ['right', 'wrong', 'missed', 'none'], still = matchMedia('(prefers-reduced-motion: reduce)').matches, years = story(example), N = years.length, worst = count(years, 'right') + count(years, 'missed')

/** Four shapes that can be told apart without colour: full disc, ring, cross, dot. */
const Mark = ({o}: {o: Outcome}) => <svg viewBox="0 0 16 16" aria-hidden className="block h-4 w-full max-w-4">
  {o === 'right' ? <circle cx="8" cy="8" r="6.5" className="fill-pay" /> : o === 'wrong' ? <circle cx="8" cy="8" r="5.2" fill="none" strokeWidth="2.6" className="stroke-pay" /> : o === 'missed' ? <path d="M3 3l10 10M13 3L3 13" strokeWidth="3" className="stroke-loss" /> : <circle cx="8" cy="8" r="2" className="fill-muted-foreground" />}</svg>

export default function Field() {
  const [lang, setLang] = useState(startLang), t = text[lang], canvas = useRef<HTMLCanvasElement>(null), scene = useRef<Scene | null>(null)
  const [state, setState] = useState<'loading' | '3d' | 'flat'>('loading'), [i, setI] = useState(0), [told, setTold] = useState(still), [play, setPlay] = useState(!still), clock = useRef(0), at = useRef(0)
  const y = years[i], done = i === N - 1 && told
  useEffect(() => { document.documentElement.lang = lang; document.title = t.title }, [lang, t])
  useEffect(() => {
    const m = matchMedia('(prefers-color-scheme: dark)'), set = () => document.documentElement.classList.toggle('dark', m.matches); set(); m.addEventListener('change', set)
    let gone = false; const wait = setTimeout(() => createField(canvas.current!, {still}).then(s => { if (gone) return s.dispose(); scene.current = s; show(at.current, still ? 1 : 0); setState('3d') }, () => { if (!gone) setState('flat') }), 60)
    return () => { gone = true; clearTimeout(wait); m.removeEventListener('change', set); scene.current?.dispose(); scene.current = null }
  }, [])
  /** Puts the story at a point of a year: part goes from 0 (sowing) to 1 (harvest). */
  function show(k: number, part: number) { at.current = k; clock.current = part * years[k].seconds; scene.current?.year(.06 + .94 * years[k].wet, years[k].loss, part); setI(k); setTold(part > .6) }
  useEffect(() => {
    if (!play || state === 'loading') return
    let id = 0, last = 0
    const tick = (now: number) => {
      const s = clock.current + (last ? Math.min(.25, (now - last) / 1000) : 0), k = at.current; last = now
      if (s < years[k].seconds) show(k, s / years[k].seconds); else if (k < N - 1) show(k + 1, 0); else { show(k, 1); setPlay(false); return }
      id = requestAnimationFrame(tick)
    }
    id = requestAnimationFrame(tick); return () => cancelAnimationFrame(id)
  }, [play, state])
  const jump = (k: number) => { setPlay(false); show(Math.min(N - 1, Math.max(0, k)), 1) }, seen = years.slice(0, told ? i + 1 : i)

  return <main className="relative flex min-h-dvh flex-col justify-between gap-3 p-3 sm:p-4">
    <canvas ref={canvas} aria-hidden className={`fixed inset-0 h-dvh w-full transition-opacity duration-500 ${state === '3d' ? '' : 'opacity-0'}`} />
    <div className="relative flex items-start justify-between gap-3">
      <Card className="max-w-lg gap-1 px-4 py-3"><h1 className="text-lg font-semibold">{t.title}</h1><p className="text-sm">{t.intro(N)}</p>{state !== '3d' && <p role="status" className="text-muted-foreground text-xs">{state === 'flat' ? t.no3d : t.loading}</p>}</Card>
      <Button variant="outline" size="sm" className="bg-popover dark:bg-popover" lang={lang === 'en' ? 'th' : 'en'} onClick={() => setLang(lang === 'en' ? 'th' : 'en')}><Languages aria-hidden />{t.other}</Button>
    </div>
    <Card className={`relative mx-auto w-full max-w-4xl gap-3 px-4 py-3 ${state === 'flat' ? 'my-auto' : ''}`}>
      <div className="flex flex-wrap items-start justify-between gap-x-6 gap-y-2">
        <div className="min-h-18 min-w-0 flex-1 basis-80" aria-live={play ? 'off' : 'polite'}>
          <p className="flex items-center gap-2 text-lg font-semibold"><span className="tabular-nums">{y.year}</span>{told && <><span className="w-4 shrink-0"><Mark o={y.outcome} /></span><span>{t.outcome[y.outcome]}</span></>}</p>
          <p className="text-sm">{done ? t.end(count(years, 'right') + count(years, 'wrong'), N, worst, count(years, 'right')) : told ? t.why[y.outcome] : t.waiting}</p>
          <p className="text-muted-foreground text-sm tabular-nums">{t.rain} {Math.round(y.rain)} {t.mm}{told && <> · {t.lost} {(100 * y.loss).toFixed(0)}% {t.ofField} · {t.paid} {(100 * y.pay).toFixed(0)}% {t.ofSum}</>}</p>
        </div>
        <div className="flex gap-1.5">
          <Button variant="outline" size="icon" aria-label={t.back} disabled={i === 0} onClick={() => jump(i - 1)}><ChevronLeft aria-hidden /></Button>
          <Button onClick={() => { if (done && !play) show(0, 0); setPlay(!play) }}>{play ? <Pause aria-hidden /> : done ? <RotateCcw aria-hidden /> : <Play aria-hidden />}{play ? t.pause : done ? t.again : t.play}</Button>
          <Button variant="outline" size="icon" aria-label={t.next} disabled={i === N - 1 && told} onClick={() => jump(told ? i + 1 : i)}><ChevronRight aria-hidden /></Button>
        </div>
      </div>
      <div role="img" aria-label={`${t.row} ${KINDS.map(o => `${t.outcome[o]}: ${seen.filter(y => y.outcome === o).length}`).join('. ')}`} className="grid grid-cols-22 sm:grid-cols-44">
        {years.map((q, k) => <div key={q.year} title={String(q.year)} onClick={() => jump(k)} className={`flex h-7 cursor-pointer items-center justify-center rounded-sm px-px ${k === i ? 'bg-accent ring-ring ring-2' : 'hover:bg-muted'}`}>{k < seen.length ? <Mark o={q.outcome} /> : <span className="bg-border h-3 w-px" />}</div>)}
      </div>
      <ul className="grid gap-x-5 gap-y-1 text-xs sm:grid-cols-2">{KINDS.map(o => <li key={o} className="flex items-center gap-2"><span className="w-4 shrink-0"><Mark o={o} /></span><span>{t.outcome[o]}</span><b className="ml-auto tabular-nums sm:ml-0">{seen.filter(y => y.outcome === o).length}</b></li>)}</ul>
      <p className="text-muted-foreground text-xs">{t.bad(worst, N)}{state !== 'flat' && ` ${t.brown}`} <a href="THIRD_PARTY_NOTICES.txt" className="underline underline-offset-2">{t.parts}</a></p>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-t pt-2 text-sm"><p className="min-w-0 flex-1 basis-60">{t.so}</p><Button asChild size="sm" variant={done ? 'default' : 'outline'}><a href={`bench.html#${lang}`}>{t.test}</a></Button></div>
    </Card>
  </main>
}
