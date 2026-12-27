// The result in three layers: the answer, then the score and the premium, then every note, the table and the questions
import {ChevronDown, Download, LoaderCircle, TriangleAlert} from 'lucide-react'
import {useState, type ReactNode} from 'react'
import {Button} from '@/components/ui/button'
import {Card} from '@/components/ui/card'
import {Drift, levelsLine, LevelYears, Score, show, signed, Years} from './charts'
import type {Compared, Second} from './drift.ts'
import {besideAnswer, nextLines, type Verdict} from './page.ts'
import {afterTries, type Chance, type Exact} from './score.ts'
import {tell, type Lang, type Text} from './text.ts'
import {CopyButton, Doing, Lines, More, Table} from './ui'
import {say, type Sentence} from './words.ts'
type Said = {cautions: Sentence[], real: Sentence[], notes: Sentence[]}

/** What a visitor sees at once. bench.test.ts counts its words. */
export function First({e, v, said, t, name, unit, about, waiting, onAll}: {e: Exact, v: Verdict | null, said: Said | null, t: Text, name: string, unit: string, about: string, waiting: string, onAll: () => void}) {
  const beside = said ? besideAnswer(said.cautions, v, !!e.own) : []
  return <>
    {about && <p className="bg-muted rounded-md px-3 py-1.5 text-sm">{about}</p>}
    <h1 tabIndex={-1} data-focus aria-live="polite" className="text-2xl leading-tight font-semibold text-balance outline-none sm:text-[2rem]">{v ? <span className="appear inline-block">{t.verdict[v]}</span> : <span className="inline-flex items-center gap-3"><LoaderCircle aria-hidden className="size-6 shrink-0 animate-spin" />{waiting}</span>}</h1>
    {/* the answer in two numbers first, how it came about in the chart below them */}
    <div className="flex flex-wrap gap-x-12 gap-y-3">{[[t.ofK(e.hits, e.worstCount), t.figureHits], [t.roughly(e.chanceHits.toFixed(1)), t.figureLuck]].map(([n, label], i) => <p key={label} className="text-base"><span className={`block font-semibold tracking-tight tabular-nums ${i ? 'text-muted-foreground text-3xl leading-[1.33] sm:text-4xl sm:leading-[1.33]' : 'text-4xl sm:text-5xl'}`}>{n}</span>{label}</p>)}</div>
    <Years e={e} t={t} name={name} unit={unit} />
    {(v === 'better' || v === 'beyondDrift') && <p className="text-sm">{t.costs}</p>}
    {beside.length > 0 && <p className="flex items-start gap-2 text-sm"><TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" /><span>{beside.map(s => say(s, t.short as Record<Sentence['id'], string>)).join(' ')} <button type="button" onClick={onAll} className="focus-visible:ring-ring rounded font-medium underline underline-offset-4 outline-none focus-visible:ring-[3px]">{t.all}</button></span></p>}
  </>
}
const isPremium = (s: Sentence) => s.id === 'realPremium' || s.id === 'realPremiumBoth'   // stands under the score, not among the cautions
/** The list that "Read all cautions" opens: the cautions in full, and the condition on fitting where it stands beside the answer without being one of them. Under `better` the full caution already says it. */
export function Cautions({e, v, said, t, lang}: {e: Exact, v: Verdict | null, said: Said, t: Text, lang: Lang}) {
  const more = v === 'better' ? [] : besideAnswer(said.cautions, v, !!e.own).filter(s => !said.cautions.includes(s))
  return <ul className="list-disc space-y-1 pl-5">{said.cautions.filter(s => !isPremium(s)).map((s, i) => <li key={i}>{tell(s, lang)}</li>)}{more.map(s => <li key={s.id}>{t.short[s.id]}</li>)}</ul>
}
/** One of the two results side by side. */
function Side({title, r, c, tries, t}: {title: string, r: Pick<Exact, 'rib' | 'hits' | 'worstCount' | 'chanceHits' | 'paid'>, c: Chance | null, tries: number, t: Text}) {
  return <div className="bg-muted min-w-0 space-y-1 rounded-lg px-4 py-3"><h3 className="font-medium">{title}</h3><p className="text-3xl font-semibold tabular-nums">{signed(r.rib)}</p>
    {c && <p>{t.drift.range} {c.low === null || c.high === null ? t.noInterval : `${signed(c.low)} … ${signed(c.high)}`}</p>}<p>{t.hits(r.hits, r.worstCount, r.chanceHits.toFixed(1), r.paid)}</p>{c && <p>{luck(c, tries, t) ?? t.short.noRandom}</p>}</div>
}
/** How often useless numbers do as well, in one sentence. */
const luck = (c: Chance, tries: number, t: Text) => { const p = afterTries(c, tries); return p === null ? null : t.chance(tries, p < .001 ? t.under : t.about((100 * p).toFixed(1))) }
/** The second result, with the drift taken out. Shown only where index or loss follows the years, as in the command. */
export function Twice({e, c, twice, c2, how, tries, waiting, t, name}: {e: Exact, c: Chance | null, twice: Second, c2: Chance | null, how: Compared | null, tries: number, waiting: string, t: Text, name: string}) {
  const d = t.drift
  return <section className="space-y-2"><h2 className="text-base font-semibold">{d.title}</h2>
    {twice.left === null && <p className="font-medium" aria-live="polite">{how ? d.says[how] : waiting}</p>}
    <p>{d.who[twice.who]}{twice.left !== 'ownLevels' && ` ${d.why}`}</p>{twice.left !== null && <p>{d.left[twice.left]}</p>}{e.yields && twice.left !== 'ownLevels' && <p>{d.yields}</p>}
    {twice.left === null && <div className="grid gap-3 sm:grid-cols-2"><Side title={d.asIs} r={e} c={c} tries={tries} t={t} /><Side title={d.without} r={twice} c={c2} tries={tries} t={t} /></div>}
    {twice.left !== 'ownLevels' && <><Drift e={e} t={t} name={name} /><div className="text-muted-foreground space-y-1"><Lines text={d.last} /></div></>}</section>
}
const Fold = ({open, onClick, children, id}: {open: boolean, onClick: () => void, children: ReactNode, id: string}) => <Button variant="secondary" size="lg" aria-expanded={open} aria-controls={id} className="h-11 w-full justify-between text-base" onClick={onClick}>{children}<ChevronDown aria-hidden className={`transition-transform ${open ? 'rotate-180' : ''}`} /></Button>
export function Result(p: {e: Exact, c: Chance | null, v: Verdict | null, said: Said | null, twice: Second | null, c2: Chance | null, how: Compared | null, waiting2: string, tries: number, t: Text, lang: Lang, name: string, unit: string, low: boolean, about: string, waiting: string, line: string, onSave: () => void}) {
  const {e, c, v, said, tries, t, lang, name, unit} = p, [two, setTwo] = useState(false), [three, setThree] = useState(false), left = [...new Set([...e.noIndex, ...e.noLoss])].sort()
  const all = () => { setTwo(true); setThree(true); setTimeout(() => { const h = document.getElementById('cautions'); h?.focus(); h?.scrollIntoView({block: 'start'}) }, 30) }
  const premium = said?.cautions.find(isPremium)
  const cover = said?.notes.find(s => s.id === 'cover')   // stands beside the score, not among the notes
  return <Card className="dense gap-4 px-4 py-5 sm:px-7">
    <First {...{e, v, said, t, name, unit}} about={p.about} waiting={p.waiting} onAll={all} />
    <Fold id="layer2" open={two} onClick={() => setTwo(!two)}>{t.score}</Fold>
    {two && <div id="layer2" className="enter space-y-5 text-sm">
      <section><Score e={e} c={c} t={t} />{premium && <p className="mt-2 font-medium">{tell(premium, lang)}</p>}<div className="mt-2 space-y-1"><Lines text={t.scoreHelp} /></div>{cover && <p className="mt-1">{tell(cover, lang)}</p>}{c && c.randomP !== null && <p className="mt-1">{luck(c, tries, t)}</p>}<p className="mt-1">{t.hits(e.hits, e.worstCount, e.chanceHits.toFixed(1), e.paid)}</p></section>
      {p.twice && <Twice {...{e, c, tries, t, name}} twice={p.twice} c2={p.c2} how={p.how} waiting={p.waiting2} />}
      {said && said.real.length > 0 && <section className="space-y-2"><p className="font-medium">{tell(said.real[0], lang)}</p><p>{tell(said.real[1], lang)}</p>
        <Table className="max-w-md"><thead><tr><th>{t.year}</th><th>{t.loss}, %</th><th>{t.payment}</th></tr></thead><tbody>{said.real.slice(2).map(({values: w}) => <tr key={w.year}><td>{w.year}</td><td>{w.lost}</td><td>{w.paid}</td></tr>)}</tbody></Table></section>}
      <section className="space-y-2"><h2 className="font-semibold">{t.stepLevels}</h2><p>{levelsLine(e, p.low, unit, t)}</p>{!e.own && <p className="text-muted-foreground">{t.autoHow}</p>}{e.equalLevels > 0 && <p className="text-muted-foreground">{t.equalLevels(e.equalLevels)}</p>}<LevelYears e={e} name={name} unit={unit} t={t} /></section>
      <section className="flex items-center gap-4"><span className="text-3xl font-semibold tabular-nums">{(100 * e.premium).toFixed(2)}%</span><p><b>{t.premium}</b> {t.premiumText}</p></section>
      {v && <section className="bg-muted rounded-lg px-4 py-3"><h2 className="font-semibold">{t.next}</h2><Lines text={nextLines(t, v, e.own)} /></section>}
      <div className="text-muted-foreground space-y-1"><Lines text={t.normal} /></div>
      <Fold id="layer3" open={three} onClick={() => setThree(!three)}>{t.everything}</Fold>
      {three && <div id="layer3" className="enter space-y-5">
        {said && <><section><h2 id="cautions" tabIndex={-1} className="mb-1 text-base font-semibold outline-none">{t.cautions}</h2><Cautions {...{e, v, said, t, lang}} /></section>
          <section><h2 className="mb-1 text-base font-semibold">{t.notes}</h2><ul className="text-muted-foreground list-disc space-y-1 pl-5">{said.notes.filter(s => s !== cover).map((s, i) => <li key={i}>{tell(s, lang)}</li>)}<li><Lines text={e.own ? t.levels.split('\n')[1] : t.levels} /></li></ul></section></>}
        <section><h2 className="mb-1 text-base font-semibold">{t.tableTitle}</h2><p className="text-muted-foreground mb-2">{t.skipped} {left.join(', ') || t.nothing}</p>
          <div tabIndex={0} role="region" aria-label={t.tableTitle} className="max-h-72 overflow-auto rounded-md border"><Table><thead><tr><th>{t.year}</th><th>{name}{unit && `, ${unit}`}</th><th>{t.loss}, %</th><th>{t.payment}</th><th>{t.remark}</th></tr></thead><tbody>{e.years.map((y, i) => <tr key={y}><td>{y}</td><td>{show(e.x[i])}</td><td>{(100 * e.loss[i]).toFixed(1)}</td><td>{(100 * e.pay[i]).toFixed(1)}</td><td>{e.worst[i] && t.worst}</td></tr>)}</tbody></Table></div>
          <div className="mt-3 flex flex-wrap gap-2"><Doing act={p.onSave} icon={<Download aria-hidden />} label={t.save} done={t.reply.saved} /><CopyButton line={p.line} label={t.copy} done={t.copied} failed={t.reply.noCopy} /></div>
          <code className="bg-muted mt-2 block rounded-md px-3 py-2 break-words select-all">{p.line}</code><p className="text-muted-foreground mt-1">{t.commandHelp}</p></section>
        <section><h2 className="mb-1 text-base font-semibold">{t.faq}</h2>{t.questions.map(([q, a]) => <More key={q} label={q}><Lines text={a} /></More>)}<p className="text-muted-foreground mt-3">{t.parts} <a href="THIRD_PARTY_NOTICES.txt" target="_blank" rel="noopener" className="underline underline-offset-4">THIRD_PARTY_NOTICES.txt</a></p></section>
      </div>}
    </div>}
  </Card>
}
