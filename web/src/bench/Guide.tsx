// Four short steps, one on the screen at a time, and the question on versions just before the result
import {ArrowLeft, ArrowRight, Check, CloudRain, Download, FileUp, Leaf, LoaderCircle, Shapes, Thermometer, Waves} from 'lucide-react'
import {useId, useState, type ReactNode} from 'react'
import {Button} from '@/components/ui/button'
import {Card} from '@/components/ui/card'
import {levelsLine, show, Terms, YieldYears} from './charts'
import {DAILY, HEADS, MONTHLY, placeId, readLevels, signal, type Bad, type Kind, type Place} from './page.ts'
import type {Series, Yields} from './read.ts'
import type {Exact} from './score.ts'
import type {Text} from './text.ts'
import {Choice, CopyButton, Doing, Input, Lines, More, Pick, Table, Tiles} from './ui'
export type Read = {name: string, values: Series, yields?: Yields | null, from: 'example' | 'fill' | 'file'}
export type Source = 'example' | 'own' | Place['country']
/** The step on payment levels as it is filled in; it counts once the visitor goes on. */
export type Draft = {mine: boolean, start: string, full: string}
export const icons = {rain: CloudRain, heat: Thermometer, green: Leaf, river: Waves, other: Shapes}
const KINDS = ['rain', 'heat', 'green', 'river', 'other'] as const

function Drop({label, onFile, error, now, children, t}: {t: Text, label: string, onFile: (f: File) => Promise<void>, error?: ReactNode, now?: ReactNode, children?: ReactNode}) {
  const [over, setOver] = useState(false), [busy, setBusy] = useState(false), [n, setN] = useState(0), id = useId(), Icon = busy ? LoaderCircle : now && !over ? Check : FileUp
  const take = async (f?: File) => { if (!f) return; setBusy(true); await onFile(f); setBusy(false); setN(x => x + 1) }
  return <div>
    <label htmlFor={id} onDragOver={e => { e.preventDefault(); setOver(true) }} onDragLeave={e => { if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setOver(false) }} onDrop={e => { e.preventDefault(); setOver(false); void take(e.dataTransfer.files[0]) }}
      className={`border-input has-focus-visible:ring-ring flex min-h-44 cursor-pointer flex-col items-center justify-center gap-2 rounded-2xl pane border-2 border-dashed px-4 py-5 text-center transition-colors has-focus-visible:ring-[3px] ${over ? 'border-foreground scale-[1.015] border-solid' : 'hover:bg-muted'}`}>
      <Icon key={`${n}${now ?? ''}${over}`} aria-hidden className={`size-8 shrink-0 ${busy ? 'animate-spin' : over || now ? 'pop' : ''}`} />{busy || over ? <span role="status" className="text-lg font-semibold">{busy ? t.reply.reading : t.reply.release}</span> : now ? <span className="font-medium break-all">{now}</span> : <span className="text-lg font-semibold">{label}</span>}{children}
      <input id={id} type="file" aria-label={label} aria-invalid={!!error} aria-describedby={error ? `${id}-error` : undefined} accept=".csv,.txt,text/csv,text/plain" className="sr-only" onChange={e => { const f = e.target.files?.[0]; void take(f); e.target.value = '' }} />
    </label>
    {error && <div key={n} role="alert" id={`${id}-error`} className="shake border-destructive text-destructive mt-2 rounded-xl border px-3 py-2 text-sm">{error}</div>}
  </div>
}
/** What may be read but need not be: below the buttons, small and quiet. */
const Help = ({children}: {children: ReactNode}) => <div className="text-muted-foreground order-last flex flex-wrap items-start gap-x-6 gap-y-1 border-t border-foreground/10 pt-4">{children}</div>
/** A row to copy: a command or a formula. */
const Row = ({line, t}: {line: string, t: Text}) => <div className="text-foreground flex flex-wrap items-center gap-2"><code translate="no" className="bg-muted rounded-md px-2 py-1 [overflow-wrap:anywhere]">{line}</code><CopyButton line={line} label={t.copyRow} done={t.copied} failed={t.reply.noCopy} /></div>
/** The way on for a daily or monthly table; stands under the refused file and in the help of step 2. */
export const Daily = ({t}: {t: Text}) => <div className="space-y-2"><p>{t.daily}</p><p>{t.dailyWays[0]}</p><Row line={DAILY.command} t={t} /><p>{t.dailyWays[1]}</p><Row line={DAILY.sheet} t={t} /><Lines text={t.dailyWays[2]} /><p>{t.dailyWays[3]}</p><Row line={MONTHLY} t={t} /><Lines text={t.dailyWays[4]} /></div>
/** A file as it must look, with the names its first row really needs. */
export const Pictured = ({heads, rows}: {heads: readonly [string, string], rows: (readonly [number, number])[]}) => <Table translate="no" className="max-w-64"><thead><tr>{heads.map(h => <th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map(([y, x]) => <tr key={y}><td>{y}</td><td>{show(x)}</td></tr>)}</tbody></Table>
/** What was read from a file. A row without a value is counted apart: the calculation leaves it out. */
export const span = (r: Read, t: Text) => { const none = r.yields?.empty ?? [], y = [...r.values.keys(), ...none]; return y.length ? t.read(y.length, Math.min(...y), Math.max(...y), none.length + [...r.values.values()].filter(Number.isNaN).length) : '' }

/** How the loss was worked out from yields: the chart, what can mislead, and every year. */
export const Worked = ({y, t}: {y: Yields, t: Text}) => <section className="space-y-3 text-sm"><YieldYears y={y} t={t} /><p>{t.yields.estimate}</p><p>{t.yields.jump}</p>
  <div tabIndex={0} role="region" aria-label={t.yields.table} className="max-h-52 overflow-auto rounded-md border"><Table><thead><tr><th>{t.year}</th><th>{t.yields.got}</th><th>{t.yields.expected}</th><th>{t.loss}, %</th></tr></thead><tbody>{[...y.yields].map(([a, v]) => <tr key={a}><td>{a}</td><td>{show(v)}</td><td>{show(y.usual.get(a)!)}</td><td>{y.loss.get(a)!.toFixed(1)}</td></tr>)}</tbody></Table></div></section>

export type GuideProps = {
  t: Text, lang: string, step: number, setStep: (n: number) => void, leave: () => void, finish: () => void, editing: boolean
  kind: Kind, choose: (k: Kind) => void, bad: Bad | '', setBad: (b: Bad) => void, ownName: string, setOwnName: (s: string) => void, ownUnit: string, setOwnUnit: (s: string) => void, unit: string, name: string
  index: Read | null, indexError: ReactNode, take: (f: File, isLoss: boolean) => Promise<void>, sample: [number, number][], lossSample: [number, number][], raised: number, fill: (what: Kind | 'loss' | 'yield') => void, useExample: () => void
  source: Source | null, setSource: (s: Source) => void, ownLoss: Read | null, holds: 'loss' | 'yield', setHolds: (h: 'loss' | 'yield') => void, lossError: ReactNode, place: Place | undefined, places: {good: Place[], rest: Place[]} | null, setPick: (s: string) => void
  draft: Draft, setDraft: (d: Draft) => void, auto: Exact | null, cancel: () => void
  triesText: string, setTries: (s: string) => void, triesOk: boolean
}
export function Guide(p: GuideProps) {
  const {t, step, kind, draft} = p, levels = readLevels(draft.start, draft.full, p.bad), ready = [!!p.bad, !!p.index, p.source === 'own' ? !!p.ownLoss : !!p.source, !draft.mine || 'own' in levels, p.triesOk][step - 1], titles = [t.step1, t.step2, t.step3, t.stepLevels, t.step4]
  // The button is never dead: pressed too early, it says what is still missing
  const [asked, setAsked] = useState(0), [was, setWas] = useState({step, back: false, moved: false}); if (was.step !== step) { setWas({step, back: step < was.step, moved: true}); setAsked(0) }
  const next = () => !ready ? setAsked(asked + 1) : p.editing || step === 5 ? p.finish() : p.setStep(step + 1), need = step === 3 && p.source === 'own' ? t.reply.needLoss : t.reply.need[step - 1]
  return <Card key={step} className={`enter ${was.moved ? was.back ? 'back' : 'on' : ''} mx-auto max-w-[720px] gap-6 px-5 py-6 sm:px-10 sm:py-7`}>
    <div><ol aria-label={t.stepsName} className="flex items-center gap-2">{titles.map((title, i) => { const n = i + 1, circle = 'grid size-7 shrink-0 place-items-center rounded-full text-sm font-medium tabular-nums'
      return <li key={n} aria-current={n === step ? 'step' : undefined} className={`flex items-center gap-2 ${n < 5 ? 'flex-1' : ''}`}>
        {n < step ? <button type="button" aria-label={`${t.stepOf(n)}: ${title}`} title={title} onClick={() => p.setStep(n)} className={`${circle} press bg-secondary hover:bg-accent focus-visible:ring-ring outline-none focus-visible:ring-[3px]`}><Check aria-hidden className="size-4" /></button> : <span className={`${circle} ${n === step ? 'pop bg-primary text-primary-foreground' : 'bg-secondary text-muted-foreground'}`}><span className="sr-only">{t.stepOf(n)}</span><span aria-hidden>{n}</span></span>}
        {n < 5 && <span aria-hidden className="bg-input/50 h-0.5 flex-1 rounded-full">{n < step && <span className={`bg-primary block h-full rounded-full ${n === step - 1 && !was.back ? 'fill-in' : ''}`} />}</span>}</li> })}</ol>
      <h1 tabIndex={-1} data-focus className="mt-8 text-3xl font-semibold tracking-tight text-balance outline-none sm:text-4xl short:mt-5">{titles[step - 1]}</h1><p className="text-muted-foreground mt-2 text-base sm:text-lg">{t.leads[step - 1]}</p></div>
    {step === 1 && <>
      <Tiles label={t.step1} value={kind} onChange={k => p.choose(k as Kind)} options={KINDS.map(k => { const Icon = icons[k]; return [k, <><Icon aria-hidden strokeWidth={1.6} className="size-8" /><span className="font-medium">{t.kinds[k]}</span></>] })} />
      {kind === 'other' && <div className="grid grid-cols-[2fr_1fr] gap-2"><Input aria-label={t.ownName} placeholder={t.ownName} maxLength={40} value={p.ownName} onChange={x => p.setOwnName(x.target.value)} /><Input aria-label={t.ownUnit} placeholder={t.ownUnit} maxLength={12} value={p.ownUnit} onChange={x => p.setOwnUnit(x.target.value)} /></div>}
      <section><h2 className="mb-2.5 text-lg font-semibold">{t.bad}</h2><Choice label={t.bad} value={p.bad} onChange={b => p.setBad(b as Bad)} options={[['low', t.low], ['high', t.high]]} /><p className="text-muted-foreground mt-2 text-sm">{t.badHint[kind]}</p></section>
      <Help><More label={t.what}><p>{t.lead}</p><p>{t.who}</p><p><a href={`field.html#${p.lang}`} className="underline underline-offset-4">{t.idea1}</a></p></More>
      <More label={t.mean}><p>{t.story[kind]} {t.madeUp}</p><Lines text={t.idea} /><p>{t.sameSums}</p></More></Help>
    </>}
    {step === 2 && <>
      <div><Drop t={t} label={t.drop} onFile={f => p.take(f, false)} now={p.index && (p.index.from === 'example' ? t.example : p.index.name)} error={p.indexError}><span className="text-muted-foreground text-sm">{p.index ? span(p.index, t) : t.stays}</span></Drop>
        <div className="mt-3 flex flex-wrap justify-center gap-2"><Doing act={() => p.fill(kind)} icon={<Download aria-hidden />} label={t.fill} done={t.reply.saved} /><Button variant="ghost" aria-pressed={p.index?.from === 'example'} onClick={p.useExample}>{p.index?.from === 'example' && <Check aria-hidden className="pop" />}{t.useExample}</Button></div></div>
      <Help><More label={t.looks}><Pictured heads={HEADS.index} rows={p.sample} /><p>{t.valueIs(`${p.name}${p.unit && `, ${p.unit}`}`)}</p>
        <ul className="list-disc pl-5">{t.threeRules.map(r => <li key={r}>{r}</li>)}</ul></More><More label={t.haveDaily}><Daily t={t} /></More><More label={t.haveNone}><Lines text={t.none} /></More><More label={t.mean}><p>{t.means(p.sample[0][0], `${show(p.sample[0][1])}${p.unit && ` ${p.unit}`}`)}</p><p>{t.asText} <code>year,value</code>{p.sample.slice(0, 2).map(([y, x]) => <code key={y}> ⏎ {y},{show(x)}</code>)}</p><p>{t.rules}</p></More></Help>
    </>}
    {step === 3 && <>
      <Choice big label={t.step3} value={p.source ?? ''} onChange={s => { setAsked(0); p.setSource(s as Source) }} options={(['own', 'Brazil', 'Sudan', 'example'] as const).map(s => [s, t.losses[s]])} />
      {p.source === 'own' && <section><h2 className="mb-2.5 text-lg font-semibold">{t.holdsAsk}</h2><Choice label={t.holdsAsk} value={p.holds} onChange={h => { setAsked(0); p.setHolds(h as 'loss' | 'yield') }} options={[['loss', t.holds.loss], ['yield', t.holds.yield]]} /></section>}
      {p.source === 'own' && <div><Drop t={t} label={p.holds === 'yield' ? t.yields.drop : t.lossDrop} onFile={f => p.take(f, true)} now={p.ownLoss?.name} error={p.lossError}><span className="text-muted-foreground text-sm">{p.ownLoss ? span(p.ownLoss, t) : <>{t.firstRow}: <code translate="no">{HEADS[p.holds].join()}</code><br />{p.holds === 'yield' ? t.yields.head : t.lossHead}</>}</span></Drop><div className="mt-3"><Doing act={() => p.fill(p.holds)} icon={<Download aria-hidden />} label={p.holds === 'yield' ? t.yields.fill : t.fillLoss} done={t.reply.saved} /></div></div>}
      {p.source === 'own' && p.ownLoss?.yields && <Worked y={p.ownLoss.yields} t={t} />}
      {p.place && <div className="space-y-2 text-sm"><Pick label={`${t.region}, ${t.crop}`} find={t.findPlace} none={t.noPlace} value={placeId(p.place)} onChange={p.setPick} groups={p.places!.rest.length ? [[t.canTest, p.places!.good.map(placeId)], [t.cannotTest, p.places!.rest.map(placeId)]] : [['', p.places!.good.map(placeId)]]} />
        <p>{t.figures(signal(p.place))}</p>{signal(p.place).lacks && <p className="text-destructive">{t.lacks[signal(p.place).lacks!]}</p>}
        <p className="font-medium">{t.sameRegion}</p><p className="text-muted-foreground">{t.credit[p.place.country]}</p></div>}
      {p.source === 'example' && <p className="text-sm">{t.exampleLoss}</p>}
      <Help><More label={t.lossAsk}><Lines text={t.lossWhat} /><p>{t.looks}</p><Pictured heads={HEADS.loss} rows={p.lossSample} /></More><More label={t.questions[0][0]}><Lines text={t.questions[0][1]} /></More>{p.place && <More label={t.missing}><p>{t.kept}</p></More>}</Help>
    </>}
    {step === 4 && <>
      <Choice big label={t.stepLevels} value={draft.mine ? 'mine' : 'auto'} onChange={v => p.setDraft({...draft, mine: v === 'mine'})} options={[['auto', t.auto], ['mine', t.ownLevels]]} />
      {!draft.mine && p.auto && <div className="pane text-muted-foreground space-y-2 rounded-2xl px-5 py-4 text-sm"><p className="text-foreground text-lg font-semibold">{levelsLine(p.auto, p.bad === 'low', p.unit, t)}</p><p>{t.autoHow}</p>{p.auto.equalLevels > 0 && <p>{t.equalLevels(p.auto.equalLevels)}</p>}</div>}
      {draft.mine && <><div className="grid grid-cols-2 gap-3 sm:max-w-md">{([['start', t.startAt], ['full', t.fullAt]] as const).map(([k, label]) => <label key={k} className="text-sm font-medium">{label}{p.unit && `, ${p.unit}`}<Input inputMode="text" className="mt-1 h-11 text-lg sm:text-lg" maxLength={20} aria-invalid={'wrong' in levels && levels.wrong !== 'empty'} aria-describedby="level-help" value={draft[k]} onChange={x => p.setDraft({...draft, [k]: x.target.value})} /></label>)}</div>
        <p id="level-help" aria-live="polite" className={`text-sm ${'wrong' in levels && levels.wrong !== 'empty' ? 'text-destructive' : ''}`}>{'wrong' in levels && levels.wrong === 'number' ? t.levelBad : 'wrong' in levels && levels.wrong === 'order' ? t.levelOrder(p.bad === 'low') : t.ownHow}</p>
        {'own' in levels && p.bad && <Terms own={levels.own} bad={p.bad} values={p.index ? [...p.index.values.values()].filter(v => !Number.isNaN(v)) : []} unit={p.unit} t={t} />}</>}
    </>}
    {step === 5 && <>
      <div className="flex items-center gap-4"><Input aria-label={t.step4} aria-invalid={!p.triesOk} inputMode="numeric" className="pane h-20 w-36 shrink-0 rounded-2xl text-center text-4xl font-semibold sm:text-4xl" value={p.triesText} onChange={x => p.setTries(x.target.value)} /><p className="text-sm">{p.triesOk ? t.triesShort : <span className="text-destructive">{t.triesBad}</span>}</p></div>
      {p.raised > 0 && <p role="status" className="bg-muted rounded-2xl px-4 py-2 font-medium">{t.counted(p.raised)}</p>}
      <Help><More label={t.why}><Lines text={t.tries} /></More></Help>
    </>}
    <div><div className="flex justify-between gap-3"><Button variant="ghost" size="lg" className="-ml-4" onClick={() => p.editing ? step === 4 ? p.cancel() : p.finish() : step === 1 ? p.leave() : p.setStep(step - 1)}><ArrowLeft aria-hidden className="home" />{t.back}</Button><Button key={ready ? 'go' : asked} size="lg" aria-disabled={!ready} autoFocus={asked > 0 && !ready} className={ready ? '' : `opacity-50 ${asked ? 'shake' : ''}`} onClick={next}>{step === 5 || p.editing ? t.showResult : t.next3}<ArrowRight aria-hidden className="go" /></Button></div>
      <p role="alert" className="text-destructive mt-2 text-right text-sm font-medium empty:hidden">{asked > 0 && !ready && need}</p></div>
  </Card>
}
