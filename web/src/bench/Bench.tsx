import {Languages, Menu, Moon, Sun, X} from 'lucide-react'
import {useEffect, useMemo, useRef, useState, type ReactNode} from 'react'
import {Button} from '@/components/ui/button'
import {Card} from '@/components/ui/card'
import behind from '../land/behind.webp'
import data from '../../../results/web_bench_page.json'
import {levelsLine} from './charts'
import {Daily, Guide, icons, type Draft, type Read, type Source} from './Guide'
import {Example} from './Example'
import {Home} from './Home'
import {About} from './pages/About'
import {Data as Sources} from './pages/Data'
import {Docs} from './pages/Docs'
import {Method} from './pages/Method'
import {Results} from './pages/Results'
import {command, headline, isTemplate, isYieldHeader, lossToCorrect, placeId, preset, ranked, readLevels, signal, startLang, table, template, triesAfter, verdict, versionOf, type Bad, type Data, type Kind} from './page.ts'
import {compare, second} from './drift.ts'
import {headerOf, readIndex, readLoss, readYields, type Series} from './read.ts'
import {Result} from './Result'
import {chanceInWorker} from './run.ts'
import {afterTries, cautions, exact, type Chance, type Exact, type Levels, type Scored} from './score.ts'
import {tell, text, type Lang} from './text.ts'
import {Lines, Notes, notify} from './ui'
import {Refused, type Sentence} from './words.ts'
const D = data as unknown as Data, bytes = (t: string) => new TextEncoder().encode(t), LIMIT = 5_000_000
const example: Read = {name: 'examples/my_index.csv', values: readIndex(bytes(D.example.index), ''), from: 'example'}, exampleLoss = readLoss(bytes(D.example.loss), '')
/** The address of the project on GitHub. The bar links to it and the commands under "How to use" name it. */
const GITHUB = 'https://github.com/view-ct/basisrisk'
/** The pages behind the menu, each with an address of its own. A page comes into this list when it is finished. */
const PAGES = {home: '#/', test: '#/test', example: '#/example', docs: '#/docs', method: '#/method', data: '#/data', results: '#/results'} as const
type Page = keyof typeof PAGES
/** The page the address names; #/example/result is the made-up example taken through the test. */
const here = (): Page | 'sample' | 'about' => location.hash === '#/example/result' ? 'sample' : location.hash === '#/about' ? 'about' : (Object.keys(PAGES) as Page[]).find(p => p !== 'home' && PAGES[p] === location.hash) ?? 'home'
function save(name: string, content: string) { const a = document.createElement('a'), url = URL.createObjectURL(new Blob([content], {type: 'text/csv;charset=utf-8'})); a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url), 5000) }
/** The random part for a result, worked out beside the page; null while it runs. */
function useChance(e: Scored | null, tries: number | null): Chance | 'failed' | null {
  const [chance, setChance] = useState<{of: Scored, tries: number, c: Chance | 'failed'} | null>(null)
  useEffect(() => {
    if (!e || !tries) return
    let live = true, stop = () => {}
    const wait = setTimeout(() => { try { const w = chanceInWorker(e, tries); stop = w.stop; w.answer.then(c => { if (live) setChance({of: e, tries, c}) }, () => { if (live) setChance({of: e, tries, c: 'failed'}) }) } catch { setChance({of: e, tries, c: 'failed'}) } }, 60)
    return () => { live = false; clearTimeout(wait); stop() }
  }, [e, tries])
  return chance && chance.of === e && chance.tries === tries ? chance.c : null
}

export default function Bench() {
  const [lang, setLang] = useState<Lang>(startLang), t = text[lang], [dark, setDark] = useState(() => matchMedia('(prefers-color-scheme: dark)').matches)
  const [page, setPage] = useState(here), sample = page === 'sample', [menu, setMenu] = useState(false), [stage, setStage] = useState<'guide' | 'result'>('guide'), view = sample ? 'result' : page === 'test' ? stage : '', [step, setStep] = useState(1), [editing, setEditing] = useState(false)
  const [kind, setKind] = useState<Kind>('rain'), [bad, setBad] = useState<Bad | ''>('low'), [ownName, setOwnName] = useState(''), [ownUnit, setOwnUnit] = useState('')
  const [ownIndex, setIndex] = useState<Read | null>(null), index = sample ? example : ownIndex, [indexError, setIndexError] = useState<Sentence | null>(null), [ownLoss, setOwnLoss] = useState<Read | null>(null), [lossError, setLossError] = useState<Sentence | null>(null), [holds, setHolds] = useState<'loss' | 'yield'>('loss')
  const [ownSource, setSource] = useState<Source | null>(null), source = sample ? 'example' : ownSource, [pick, setPick] = useState(''), [triesOwn, setTries] = useState('1'), triesText = sample ? '1' : triesOwn
  // The levels in use, the step while it is filled in, every choice of levels a result was shown for, and the number of versions after the page raised it
  const noDraft: Draft = {mine: false, start: '', full: ''}, [levels, setOwn] = useState<Levels | null>(null), own = sample ? null : levels, [draft, setDraft] = useState(noDraft), seen = useRef(new Set<string>()), [raised, setRaised] = useState(0)
  // The version counted on the way to step 5, with the number before it: who goes back and changes something again has still seen only one result
  const pending = useRef<{version: string, before: number, after: number} | null>(null), typed = useRef('1')
  useEffect(() => { document.documentElement.lang = lang; document.title = page === 'home' || page === 'sample' ? t.title : `${page === 'about' ? t.privacy : t.nav[page]} · ${t.title}` }, [lang, t, page]); useEffect(() => { document.documentElement.classList.toggle('dark', dark) }, [dark])
  // Every step of the test is an entry in the browser's history, so that its back button goes one step back. The entry holds only where the visitor was, never what was entered
  type Spot = {step: number, stage: 'guide' | 'result', editing: boolean, before?: number}
  const show = (s: Spot) => { setStep(s.step); setStage(s.stage); setEditing(s.editing) }, turn = (s: Spot) => { show(s); if (location.hash === PAGES.test) history.pushState({...s, before: stage === 'guide' && !editing ? step : undefined}, ''); else open('test') }
  const arrive = useRef<() => void>(() => {}); arrive.current = () => {
    setPage(here()); setMenu(false); if (location.hash !== PAGES.test) return
    const s = history.state as Spot | null; if (!s?.step) return history.replaceState({step, stage, editing}, '')
    // A step whose files were taken away since is not shown: the first one that lacks something is
    const lacks = [!bad, !ownIndex, ownSource === 'own' ? !ownLoss : !ownSource, false, !tries].findIndex(x => x) + 1, until = s.stage === 'result' ? 6 : s.step
    if (lacks && lacks < until) return show({step: lacks, stage: 'guide', editing: false})
    if (s.stage === 'result' && !sample) { count(own); setDraft(own ? {mine: true, start: String(own[0]), full: String(own[1])} : noDraft) }
    show(s)
  }
  useEffect(() => { if (location.hash === PAGES.test) history.replaceState({step: 1, stage: 'guide', editing: false}, ''); const f = () => arrive.current(); addEventListener('popstate', f); addEventListener('hashchange', f); return () => { removeEventListener('popstate', f); removeEventListener('hashchange', f) } }, [])
  const open = (p: Page) => { location.hash = PAGES[p] }
  // A link to the page one is on would do nothing: it leads to the top and the heading answers. A press beside the open menu closes it. A file let go beside the frame must not replace the page
  useEffect(() => {
    const press = (x: MouseEvent) => {
      const at = x.target as Element, a = at.closest?.('a[href^="#/"]'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches; if (!at.closest?.('header')) setMenu(false)
      if (a && a.getAttribute('href') === (location.hash || '#/')) { setMenu(false); scrollTo({top: 0, behavior: calm ? 'auto' : 'smooth'}); document.querySelector('[data-focus]')?.animate(calm ? {opacity: [.4, 1]} : {transform: ['none', 'scale(1.04)', 'none']}, 380) }
    }, over = (x: DragEvent) => { if (x.dataTransfer?.types.includes('Files')) x.preventDefault() }, drop = (x: DragEvent) => { if (!x.defaultPrevented && x.dataTransfer?.files.length) { x.preventDefault(); notify(t.reply.aside) } }
    addEventListener('click', press); addEventListener('dragover', over); addEventListener('drop', drop); return () => { removeEventListener('click', press); removeEventListener('dragover', over); removeEventListener('drop', drop) }
  }, [t])
  // Each new screen starts at its heading, for the eye and for screen readers
  const moved = useRef(false); useEffect(() => { if (!moved.current) { moved.current = true; return } scrollTo(0, 0); document.querySelector<HTMLElement>('[data-focus]')?.focus({preventScroll: true}) }, [page, stage, step])
  const tries = /^[0-9]{1,7}$/.test(triesText.trim()) && Number(triesText) >= 1 && Number(triesText) <= 1e6 ? Number(triesText) : null

  const places = useMemo(() => source === 'Brazil' || source === 'Sudan' ? ranked(D.countries, source) : null, [source]), listed = places ? [...places.good, ...places.rest] : [], place = listed.find(p => placeId(p) === pick) ?? listed[0]
  const loss = useMemo<Series | null>(() => source === 'example' ? exampleLoss : source === 'own' ? ownLoss?.values ?? null : place ? new Map(place.years.map((y, i) => [y, place.loss[i] ?? NaN])) : null, [source, ownLoss, place])
  const yields = source === 'own' ? ownLoss?.yields ?? null : null
  // The example is rain in mm where low is bad, whatever the visitor has chosen for a file of their own
  const isExample = index?.from === 'example', shownKind = isExample ? 'rain' : kind, side: Bad | '' = isExample && kind !== 'rain' ? 'low' : bad
  const named = (k: Kind) => k === 'other' && ownName.trim() || t.names[k], unitOf = (k: Kind) => k === 'other' ? ownUnit.trim() : t.units[k], name = named(shownKind), unit = unitOf(shownKind)
  const result = useMemo<Exact | Sentence | null>(() => { if (view !== 'result' || !index || !loss || !side) return null; try { return exact(index.values, loss, side, own, yields) } catch (e) { if (e instanceof Refused) return e.sentence; throw e } }, [view, index, loss, side, own, yields])
  const auto = useMemo(() => { if (view !== 'guide' || step !== 4 || !index || !loss || !side) return null; try { return exact(index.values, loss, side, null, yields) } catch (e) { if (e instanceof Refused) return null; throw e } }, [view, step, index, loss, side, yields])   // for the sentence on the levels the page would set
  const e = result && 'years' in result ? result : null, n = tries, answer = useChance(e, n), c = answer && answer !== 'failed' ? answer : null, said = e && c && n ? cautions(e, c, n, !!place) : null, base = said && verdict(said.cautions)
  // The second result, without the drift. Its random part starts after the first one's, so the first result never waits for it; only an answer that depends on it does
  const twice = useMemo(() => e && side ? second(e, side) : null, [e, side]), rest = twice && twice.left === null ? twice : null, answer2 = useChance(c && rest, n), c2 = answer2 && answer2 !== 'failed' ? answer2 : null
  const how = e && c && rest && c2 && n ? compare(e.rib, afterTries(c, n), rest.rib, afterTries(c2, n)) : null, v = base === 'trend' && rest && !answer2 ? null : base && headline(base, c && c.low, how, c && n ? afterTries(c, n) : null)

  // Whether this test has shown a result yet: only then can a refused file leave one unchanged
  const judged = useRef(false); useEffect(() => { if (e && !sample) judged.current = true }, [e, sample])

  async function take(f: File, isLoss: boolean) {
    const fail = isLoss ? setLossError : setIndexError
    try {
      if (f.size > LIMIT) throw new Refused('bigFile', {file: f.name})
      const b = new Uint8Array(await f.arrayBuffer().catch(() => { throw new Refused('notText', {file: f.name}) })), head = isLoss ? headerOf(b) : ''
      // The first row decides what the file holds, as in the command, whatever was chosen above the frame
      if (head === 'year,yield') setHolds('yield')
      const y = isLoss && (head === 'year,yield' || holds === 'yield' && head !== 'year,loss') ? readYields(b, f.name) : null, values = y ? y.loss : isLoss ? readLoss(b, f.name) : readIndex(b, f.name)
      if (isLoss) setHolds(y ? 'yield' : 'loss')
      fail(null); (isLoss ? setOwnLoss : setIndex)({name: f.name, values, yields: y, from: isTemplate(D, y ? y.yields : values, isLoss) ? 'fill' : 'file'})
    } catch (x) { if (x instanceof Refused) fail(x.sentence); else throw x }
  }
  const problem = (s: Sentence | null, daily: ReactNode = '') => { if (!s) return null; const hint = s.id === 'daily' ? daily : isYieldHeader(s) ? t.yieldFile : t.hint[s.id === 'lossHeader' ? 'header' : s.id]; return <>{isYieldHeader(s) ? t.yieldTitle : tell(s, lang)}{hint && <div className="mt-1">{typeof hint === 'string' ? <Lines text={hint} /> : hint}</div>}{index && <p className="mt-1">{t.unused[judged.current ? 1 : 0]}</p>}</> }
  // Two files that are refused together: the way back to the loss file, with everything else kept
  const fix = source === 'own' && !e && result && index && loss && lossToCorrect((result as Sentence).id, index.values, loss)
  const go = (n: number) => turn({step: n, stage: 'guide', editing: true})
  const next = (n: number) => {
    const now = step === 4 ? levelsOf(draft) : own; if (step === 4) setOwn(now)
    if (n === 5 && n > step) count(now, true)
    // Back on the page and back in the browser are the same step where they can be
    if (n === step - 1 && !editing && (history.state as Spot | null)?.before === n) history.back(); else turn({step: n, stage: 'guide', editing})
  }, levelsOf = (d: Draft) => { const r = readLevels(d.start, d.full, side); return d.mine && 'own' in r ? r.own : null }
  /** The version made of what is entered now; made-up figures are kept apart, because a look at the example is no try on real losses. */
  const version = (levels: Levels | null) => { const l = ownSource === 'example' ? exampleLoss : ownSource === 'own' ? ownLoss?.values : loss; if (!ownIndex || !l || !side) return null
    // What cannot be judged gives no result to choose from, so it is no version
    try { exact(ownIndex.values, l, side, levels, yields) } catch (x) { if (x instanceof Refused) return null; throw x }
    return (ownIndex.from === 'file' && (ownSource !== 'own' || ownLoss?.from === 'file') && ownSource !== 'example' ? 'real|' : 'made up|') + versionOf(ownIndex.values, side, l, levels) }
  /** Counts what is entered as one more version if a result was seen before and this is not one of those. `ahead`: before step 5, where the visitor sees the number and may correct it. */
  const count = (levels: Levels | null, ahead = false) => {
    const k = version(levels); if (!k || !tries || pending.current?.version === k && ahead) return
    const kind = k.slice(0, k.indexOf('|') + 1), last = pending.current, same = new Set([...seen.current].filter(x => x.startsWith(kind)))
    // What the page added while the example was looked at does not count for real losses; what the visitor typed always stays
    const from = kind === 'real|' && !same.size && raised === tries ? Number(typed.current) : last && last.after === tries ? last.before : tries, more = triesAfter(from, k, same)
    if (more !== tries) setTries(String(more)); if (more > from) setRaised(more); else if (more !== tries) setRaised(0)
    if (ahead) pending.current = {version: k, before: from, after: more}; else { seen.current.add(k); pending.current = null }
  }
  const finish = () => {
    const now = step === 4 ? levelsOf(draft) : own
    if (step === 5) { const k = version(now); if (k) seen.current.add(k); pending.current = null } else count(now)
    setOwn(now); turn({step, stage: 'result', editing: false})
  }
  const cancel = () => { setDraft(own ? {mine: true, start: String(own[0]), full: String(own[1])} : noDraft); turn({step, stage: 'result', editing: false}) }
  const start = () => { judged.current = false; const last = {step, kind, bad, levels, draft, seen: [...seen.current], raised, ownIndex, ownSource, triesOwn}
    notify(t.reply.fresh, [t.reply.undo, () => { setKind(last.kind); setBad(last.bad); setOwn(last.levels); setDraft(last.draft); seen.current = new Set(last.seen); setRaised(last.raised); setIndex(last.ownIndex); setSource(last.ownSource); setTries(last.triesOwn); pending.current = null; turn({step: last.step, stage: 'result', editing: false}) }])
    setOwn(null); setDraft(noDraft); setIndex(null); setIndexError(null); setLossError(null); setSource(null); turn({step: 1, stage: 'guide', editing: false}) }
  const example3 = new Map(kind === 'rain' ? example.values : D.templates[kind].map((v, i) => [D.years[0] + i, v] as const)), firstRows = [...(index && !isExample ? new Map([...index.values].filter(([, x]) => !Number.isNaN(x))) : example3)].slice(0, 3)
  const lacks = place && signal(place).lacks, about = !index ? '' : isExample && source === 'example' ? t.withExample : [isExample && t.exampleIndex, index.from === 'fill' && t.fillIndex, source === 'example' && t.exampleLoss, source === 'own' && ownLoss?.from === 'fill' && t.fillLosses, yields && t.yields.about, lacks && t.lacks[lacks]].filter(Boolean).join(' '), notice = [about, raised && raised === tries && t.raised(raised)].filter(Boolean).join(' ')
  const Icon = icons[shownKind], chips = [[1, <><Icon aria-hidden />{shownKind === 'other' ? name : t.kinds[shownKind]}: {side === 'high' ? t.high : t.low}</>], [2, isExample ? t.example : index?.name], [3, place ? `${place.region}, ${place.crop}` : source === 'example' ? t.losses.example : ownLoss?.name], [4, own ? levelsLine({own, levels: []}, side === 'low', unit, t) : t.chipAuto], [5, tries && t.versions(tries)]] as const

  const word = (p: Page) => <a key={p} href={PAGES[p]} aria-current={page === p || p === 'example' && sample ? 'page' : undefined} className="text-muted-foreground hover:text-foreground aria-[current]:text-foreground focus-visible:ring-ring rounded-md px-2.5 py-1.5 font-medium outline-none aria-[current]:underline aria-[current]:decoration-2 aria-[current]:underline-offset-8 focus-visible:ring-[3px]">{t.nav[p]}</a>, words = (Object.keys(PAGES) as Page[]).map(word)
  // The window is filled exactly: the page takes what the bar and the foot leave, so nothing hangs over the edge
  return <div className="relative flex min-h-dvh flex-col"><Notes /><div aria-hidden className="behind" style={{backgroundImage: `url(${behind})`}} /><header onKeyDown={k => { if (k.key === 'Escape') setMenu(false) }} className="sticky top-2 z-40 mx-2 flex h-14 shrink-0 items-center justify-between gap-2 sm:top-3 sm:mx-4">
      <div className="glass flex h-12 items-center rounded-full border px-1 sm:px-3"><a href="#/" className="mr-2 pl-1.5 text-lg font-semibold tracking-tight max-sm:hidden">basisrisk</a><nav aria-label={t.nav.menu} className="hidden text-sm lg:flex">{words}</nav>
      <Button variant="ghost" className="lg:hidden" aria-expanded={menu} aria-controls="menu" onClick={() => setMenu(!menu)}>{menu ? <X key="x" aria-hidden className="turn" /> : <Menu key="m" aria-hidden className="turn" />}{t.nav.menu}</Button></div>
      <div className="glass flex h-12 items-center gap-0.5 rounded-full border pr-1.5 pl-1">{GITHUB && <Button asChild variant="ghost" className="max-sm:hidden"><a href={GITHUB}>GitHub</a></Button>}<Button variant="ghost" lang={lang === 'en' ? 'th' : 'en'} onClick={() => setLang(lang === 'en' ? 'th' : 'en')}><Languages aria-hidden className="max-sm:hidden" />{t.other}</Button><Button variant="ghost" size="icon" className="max-[375px]:hidden" aria-label={dark ? t.light : t.dark} title={dark ? t.light : t.dark} onClick={() => setDark(!dark)}>{dark ? <Sun key="sun" aria-hidden className="turn" /> : <Moon key="moon" aria-hidden className="turn" />}</Button><Button asChild size="sm" className="ml-1 max-[345px]:px-2.5"><a href="#/test">{t.testMine}</a></Button></div>
      {menu && <nav id="menu" aria-label={t.nav.menu} className="enter bg-popover absolute inset-x-0 top-16 flex flex-col gap-1 rounded-2xl border p-3 text-lg shadow-lg lg:hidden">{words}{GITHUB && <Button asChild variant="ghost" className="text-muted-foreground justify-start px-3 text-lg font-normal sm:hidden"><a href={GITHUB}>GitHub</a></Button>}</nav>}
    </header>
  {page === 'home' && <Home t={t} />}
  {page === 'example' && <Example t={t} />}
  {page === 'docs' && <Docs lang={lang} address={GITHUB} />}
  {page === 'method' && <Method lang={lang} />}
  {page === 'data' && <Sources lang={lang} />}
  {page === 'results' && <Results lang={lang} />}
  {page === 'about' && <About lang={lang} />}
  {view && <main className={`wall flex-1 px-3 pt-5 sm:px-5 ${view === 'guide' ? 'flex flex-col pb-3 sm:justify-center' : 'pb-8 sm:pt-8'}`}><div className="mx-auto w-full max-w-[1180px]">
    {view === 'guide' && <Guide {...{t, lang, step, setStep: next, editing, draft, setDraft, auto, cancel, finish, kind, bad: step === 4 ? side : bad, setBad, ownName, setOwnName, ownUnit, setOwnUnit, index, take, sample: firstRows, lossSample: D.templates.loss.slice(0, 3).map((v, i) => [D.years[0] + i, v] as [number, number]), raised: raised === tries ? raised : 0, source, setSource, ownLoss, holds, setHolds: (h: 'loss' | 'yield') => { if (h !== holds) { setHolds(h); setOwnLoss(null); setLossError(null) } }, place, places, setPick, triesText, setTries: (s: string) => { setTries(s); setRaised(0); if (/^[1-9]\d{0,5}$/.test(s.trim())) typed.current = s.trim() }}} leave={() => open('home')} choose={k => { setKind(k); setBad(preset[k]); setOwn(null); setDraft(noDraft) }} name={named(kind)} unit={step === 4 ? unit : unitOf(kind)}
      indexError={problem(indexError, <Daily t={t} />)} lossError={problem(lossError)} fill={w => { const f = `${w}_to_fill_in.csv`; save(f, template(D, w)); notify(t.reply.filled(f)) }} useExample={() => { setIndex(example); setIndexError(null) }} triesOk={!!tries} />}
    {view === 'result' && <div className="space-y-3">
      {!sample && <div className="flex flex-wrap gap-2">{chips.map(([n, label]) => <Button key={n} variant="secondary" className="bg-card max-w-full border" title={t.change} onClick={() => go(n)}><span className="inline-flex min-w-0 items-center gap-1.5 truncate">{label}</span></Button>)}</div>}
      {!e && result && <Card role="alert" className="gap-3 px-5 py-6"><h1 tabIndex={-1} data-focus className="text-destructive text-lg font-medium outline-none">{tell(result as Sentence, lang)}</h1>{t.hint[(result as Sentence).id] && <div><Lines text={t.hint[(result as Sentence).id]!} /></div>}</Card>}
      {e && tries && index && <Result key={`${index.name}${source}`} {...{e, c, v, said, twice, c2, how, tries, t, lang, name, unit, low: side === 'low', about: notice}} waiting={answer === 'failed' ? t.noWorker : t.working} waiting2={answer === 'failed' || answer2 === 'failed' ? t.noWorker : t.working} line={command(index.name, side as Bad, place ?? (source === 'example' ? 'examples/my_yearly_loss.csv' : ownLoss?.name ?? ''), tries, D.files, own)} onSave={() => save('yearly_table.csv', table(e))} />}
      <div className="flex flex-wrap gap-2">{fix && <Button size="lg" onClick={() => go(3)}>{yields ? t.fixYield : t.fixLoss}</Button>}<Button size="lg" variant={fix ? 'outline' : 'default'} onClick={sample ? () => open('test') : start}>{sample ? t.testMine : t.tryOwn}</Button></div>
    </div>}
  </div></main>}
  {page !== 'example' && <footer className={page === 'home' ? 'dark lit absolute bottom-0 left-0 px-5 py-5 text-sm text-white sm:px-7' : 'glass text-foreground mx-3 mb-3 flex shrink-0 justify-center rounded-full border px-5 py-1.5 text-sm sm:mx-auto sm:w-fit'}>© 2026 view-chulachak · <a href="#/about" className="focus-visible:ring-ring ml-1 rounded underline underline-offset-4 outline-none focus-visible:ring-[3px]">{t.privacy}</a></footer>}</div>
}
