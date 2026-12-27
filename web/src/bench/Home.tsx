// The start page is one window: a film of farmland, one question, one sentence and two buttons
import {Pause, Play} from 'lucide-react'
import {useEffect, useRef, useState} from 'react'
import {Button} from '@/components/ui/button'
import opening from '../land/still.webp'
import {borrow, giveUp, still, type Land} from './Example'
import type {Text} from './text.ts'
import {Loading} from './ui'

// Thai has no spaces between words: the parts of the question stay whole where the line breaks
const Whole = ({text}: {text: string}) => <>{text.split(' ').map((w, i) => <span key={i}>{i > 0 && ' '}<span className="inline-block">{w}</span></span>)}</>

/** A film of farmland over the still of its first shot, which is there from the start and stays where nothing should move. */
export function Home({t}: {t: Text}) {
  const canvas = useRef<HTMLDivElement>(null), land = useRef<Land | null>(null), [film, setFilm] = useState(false), [part, setPart] = useState<number | null>(null), [held, setHeld] = useState(false)
  useEffect(() => {
    if (still()) return
    let gone = false; const b = borrow(canvas.current!); b.on.place = null; b.on.progress = setPart; setPart(b.on.part ?? 0); b.on.tooSlow = () => { setFilm(false); setTimeout(giveUp, 1000) }
    b.land.then(l => { if (gone) return; land.current = l; l.hold(false); l.film(); setFilm(true); setPart(null) }).catch(() => { if (!gone) setPart(null) })
    return () => { gone = true; land.current = null; b.on.tooSlow = b.on.progress = null; b.el.remove() }
  }, [])
  // White letters, a white main button and dark glass on the film, whatever the rest of the page wears
  return <main className="land film dark relative -mt-14 flex min-h-dvh flex-col justify-center overflow-hidden text-white">
    <img src={opening} alt="" className="drift absolute inset-0 h-full w-full object-cover" />
    <div ref={canvas} aria-hidden className={`absolute inset-0 transition-opacity duration-[1600ms] ${film ? '' : 'opacity-0'}`} />
    <div aria-hidden className="shade absolute inset-0" />
    <div className="enter lit relative mx-auto max-w-4xl px-5 pt-24 pb-20 max-xl:pt-28 text-center">
      <p className="glass text-foreground inline-block rounded-full border px-3 py-1 text-sm font-medium">{t.pill}</p>
      <h1 tabIndex={-1} data-focus className="big mt-5 max-xl:mt-3 text-[2.6rem] font-semibold text-balance outline-none sm:text-6xl lg:text-7xl"><Whole text={t.title} /></h1>
      <p className="mx-auto mt-5 max-w-2xl text-lg text-balance">{t.intro}</p>
      <p className="mx-auto mt-3 max-w-xl text-sm text-balance">{t.who}</p>
      <div className="mt-7 flex flex-wrap justify-center max-xl:mt-5 gap-2.5"><Button asChild size="lg" className="h-12 px-7 text-base"><a href="#/test">{t.testMine}</a></Button><Button asChild size="lg" variant="ghost" className="glass text-foreground h-12 border px-7 text-base"><a href="#/example">{t.see}</a></Button></div>
      <p className="mt-4"><a href="#/docs" className="focus-visible:ring-ring rounded px-1 py-1 text-sm underline underline-offset-4 outline-none hover:opacity-80 focus-visible:ring-[3px]">{t.runIt}</a></p>
    </div>
    {/* Below 1280 px the line at the foot of the page reaches the middle, so there the bar is slim and lies between the menu and the text */}
    {part !== null && !film && <Loading className="absolute bottom-7 left-1/2 -translate-x-1/2 max-xl:top-[4.4rem] max-xl:bottom-auto max-xl:py-1 max-xl:[&>span+span]:mt-0.5 max-xl:[&>span+span]:h-1" part={part} text={t.loading} />}
    {film && <Button variant="ghost" size="icon" className="glass text-foreground absolute right-4 bottom-4 border sm:right-6 sm:bottom-6" aria-label={held ? t.go : t.pause} title={held ? t.go : t.pause} onClick={() => { land.current?.hold(!held); setHeld(!held) }}>{held ? <Play key="go" aria-hidden className="turn" /> : <Pause key="stop" aria-hidden className="turn" />}</Button>}
  </main>
}
