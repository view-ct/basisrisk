// shadcn/ui input, combobox, toggle group and table, kept here so that the farm page does not carry their styles
import {Check, ChevronsUpDown, Copy, Search} from 'lucide-react'
import * as React from 'react'
import {ToggleGroup as Primitive} from 'radix-ui'
import {Button} from '@/components/ui/button'
import {cn} from '@/lib/utils'
const field = 'bg-muted h-11 w-full min-w-0 rounded-xl border border-transparent px-3 py-1 text-base sm:text-sm outline-none transition-[color,box-shadow] focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring disabled:opacity-50 aria-invalid:border-destructive'
export const Input = ({className, ...p}: React.ComponentProps<'input'>) => <input data-slot="input" className={cn(field, className)} {...p} />
const plain = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
/** A long list in groups that can be searched by typing: the shadcn/ui combobox, written without cmdk and a popover library to keep the page small. It opens to the side with more room and never leaves the window. */
export function Pick({value, groups, onChange, label, find, none}: {value: string, groups: [string, string[]][], onChange: (v: string) => void, label: string, find: string, none: string}) {
  const [room, setRoom] = React.useState<{up: boolean, height: number} | null>(null), [query, setQuery] = React.useState(''), [at, setAt] = React.useState(0), box = React.useRef<HTMLDivElement>(null), button = React.useRef<HTMLButtonElement>(null), id = React.useId()
  const words = plain(query).split(/[\s,]+/).filter(Boolean), found = groups.map(([name, list]) => [name, list.filter(v => words.every(w => plain(v).includes(w)))] as const).filter(g => g[1].length), flat = found.flatMap(g => g[1])
  const show = () => { const r = button.current!.getBoundingClientRect(), below = innerHeight - r.bottom, up = below < 330 && r.top > below; setQuery(''); setAt(Math.max(0, groups.flatMap(g => g[1]).indexOf(value))); setRoom({up, height: Math.min(300, Math.max(120, up ? r.top - 140 : below - 80))}) }
  const shut = () => { setRoom(null); button.current?.focus() }, take = (v: string) => { shut(); if (v !== value) onChange(v) }
  React.useEffect(() => { if (!room) return; const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setRoom(null) }; addEventListener('pointerdown', away, true); return () => removeEventListener('pointerdown', away, true) }, [room])
  React.useEffect(() => { if (room) document.getElementById(`${id}${at}`)?.scrollIntoView({block: 'nearest'}) }, [room, at, id])
  const key = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') shut(); else if (e.key === 'Enter') { if (flat[at]) take(flat[at]) }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') setAt(k => (k + (e.key === 'ArrowDown' ? 1 : -1) + flat.length) % (flat.length || 1)); else return
    e.preventDefault()
  }
  let k = -1
  return <div ref={box} data-slot="combobox" className="relative" onBlur={e => { if (e.relatedTarget && !box.current?.contains(e.relatedTarget)) setRoom(null) }}>
    <button ref={button} type="button" aria-haspopup="listbox" aria-expanded={!!room} aria-label={`${label}: ${value}`} onClick={() => room ? shut() : show()} className={cn(field, 'press hover:bg-accent flex items-center justify-between gap-2 px-4 text-left font-medium')}><span className="truncate">{value}</span><ChevronsUpDown aria-hidden className="size-4 shrink-0 opacity-60" /></button>
    {room && <div className={cn('bg-popover text-popover-foreground animate-in fade-in-0 zoom-in-95 absolute inset-x-0 z-20 overflow-hidden rounded-2xl border shadow-xl duration-150 motion-reduce:animate-none', room.up ? 'bottom-full mb-2 origin-bottom' : 'top-full mt-2 origin-top')}>
      <label className="flex items-center gap-2 border-b px-4"><Search aria-hidden className="size-4 shrink-0 opacity-60" />{/* on a touch screen the field is not focused at once, so that the keyboard does not cover the list */}
        <input role="combobox" aria-expanded aria-controls={`${id}list`} aria-activedescendant={flat[at] && `${id}${at}`} aria-autocomplete="list" aria-label={find} placeholder={find} autoFocus={matchMedia('(hover:hover)').matches} value={query} onChange={e => { setQuery(e.target.value); setAt(0) }} onKeyDown={key} className="placeholder:text-muted-foreground h-11 w-full bg-transparent text-base outline-none sm:text-sm" /></label>
      <div role="listbox" id={`${id}list`} aria-label={label} style={{maxHeight: room.height}} className="overflow-y-auto overscroll-contain px-1.5 pb-1.5">
        {found.map(([name, list]) => <div key={name} role="group" aria-label={name || label}>
          {name && <div aria-hidden className="bg-popover text-muted-foreground sticky top-0 px-3 pt-3 pb-1.5 text-sm font-medium">{name}</div>}
          {list.map(v => { const n = ++k; return <div key={v} id={`${id}${n}`} role="option" aria-selected={v === value} onPointerMove={() => setAt(n)} onClick={() => take(v)} className={cn('flex cursor-pointer items-center justify-between rounded-xl px-3 py-2.5 text-sm select-none', n === at && 'bg-accent', v === value && 'font-medium')}>{v}{v === value && <Check aria-hidden className="size-4 shrink-0" />}</div> })}</div>)}
        {!flat.length && <div role="status" className="text-muted-foreground px-3 py-6 text-center text-sm">{none}</div>}
      </div>
    </div>}
  </div>
}
/** One choice out of a few; clicking the chosen one again changes nothing. */
export const Choice = ({value, onChange, options, label, className, big}: {value: string, onChange: (v: string) => void, options: [string, string][], label: string, className?: string, big?: boolean}) =>
  <Primitive.Root type="single" data-slot="toggle-group" aria-label={label} value={value} onValueChange={v => v && onChange(v)} className={cn(big ? 'grid gap-2 sm:grid-cols-2' : 'flex flex-wrap gap-1.5', className)}>
    {options.map(([v, text]) => <Primitive.Item key={v} value={v} data-slot="toggle-group-item" className={cn('pane hover:bg-popover data-[state=on]:bg-primary data-[state=on]:text-primary-foreground focus-visible:ring-ring outline-none transition-colors focus-visible:ring-[3px]', big ? 'min-h-16 rounded-2xl px-5 py-3 text-left text-base font-medium' : 'min-h-10 rounded-full px-4 py-1.5 text-sm')}>{text}</Primitive.Item>)}
  </Primitive.Root>
/** The same choice as large tiles with a picture. */
export const Tiles = ({value, onChange, options, label}: {value: string, onChange: (v: string) => void, options: [string, React.ReactNode][], label: string}) =>
  <Primitive.Root type="single" data-slot="toggle-group" aria-label={label} value={value} onValueChange={v => v && onChange(v)} className="grid grid-cols-2 gap-2 sm:grid-cols-5">
    {options.map(([v, tile]) => <Primitive.Item key={v} value={v} data-slot="toggle-group-item" className="pane hover:bg-popover data-[state=on]:bg-primary data-[state=on]:text-primary-foreground focus-visible:ring-ring flex min-h-28 flex-col items-center justify-center gap-2.5 rounded-2xl px-2 py-4 text-center text-sm outline-none transition-colors last:odd:col-span-2 focus-visible:ring-[3px] sm:last:odd:col-span-1">{tile}</Primitive.Item>)}
  </Primitive.Root>
export const Table = ({className, ...p}: React.ComponentProps<'table'>) => <table data-slot="table" className={cn('w-full text-sm [&_td]:px-2 [&_td]:py-0.5 [&_th]:px-2 [&_th]:py-1 [&_th]:text-left [&_th]:font-medium [&_tr]:border-b [&_tr:last-child]:border-0', className)} {...p} />
/** A question that opens its answer in place. */
export const More = ({label, children, className}: {label: string, children: React.ReactNode, className?: string}) => <details className={cn('group text-sm open:w-full', className)}>
  <summary className="focus-visible:ring-ring inline-flex min-h-8 cursor-pointer items-center gap-2 rounded-md underline-offset-4 outline-none hover:underline focus-visible:ring-[3px]"><span aria-hidden className="bg-muted grid size-5 shrink-0 place-items-center rounded-full group-open:hidden">?</span><span aria-hidden className="bg-muted hidden size-5 shrink-0 place-items-center rounded-full group-open:grid">–</span>{label}</summary>
  <div className="text-muted-foreground max-w-[86ch] space-y-2 pt-1 pb-2 pl-7 text-left">{children}</div>
</details>
/** A long text as short paragraphs: the texts mark the breaks with a line end. */
export const Lines = ({text}: {text: string}) => <>{text.split('\n').map(l => <p key={l}>{l}</p>)}</>
/** A button for something that leaves no other trace on the page, such as saving a file: for two seconds it says that it is done. */
export function Doing({act, icon, label, done}: {act: () => unknown, icon: React.ReactNode, label: string, done: string}) {
  const [n, setN] = React.useState(0)
  React.useEffect(() => { if (!n) return; const w = setTimeout(() => setN(0), 2000); return () => clearTimeout(w) }, [n])
  return <Button variant="secondary" onClick={async () => { if (await act() !== false) setN(n + 1) }}>{n ? <Check key={n} aria-hidden className="pop" /> : icon}{n ? done : label}</Button>
}
/** Copies a line. Where the browser forbids it, the page says so instead of staying silent. */
export const CopyButton = ({line, label, done, failed}: {line: string, label: string, done: string, failed: string}) =>
  <Doing icon={<Copy aria-hidden />} label={label} done={done} act={async () => { try { await navigator.clipboard.writeText(line) } catch { notify(failed); return false } }} />

/** One short message at the foot of the window, with a way back where there is one. A new one takes the place of the last. */
type Note = {n: number, text: string, undo?: [string, () => void]}
let note: Note | null = null, count = 0, over: ReturnType<typeof setTimeout> | undefined
const ears = new Set<() => void>(), put = (x: Note | null) => { note = x; for (const f of ears) f() }
export function notify(text: string, undo?: [string, () => void]) { clearTimeout(over); put({n: ++count, text, undo}); over = setTimeout(() => put(null), undo ? 8000 : 3500) }
export function Notes() {
  const x = React.useSyncExternalStore(f => { ears.add(f); return () => { ears.delete(f) } }, () => note, () => null)
  return <div role="status" className="pointer-events-none fixed inset-x-0 top-[4.6rem] z-50 flex justify-center px-4">{x && <div key={x.n} className="toast bg-primary text-primary-foreground pointer-events-auto flex items-center gap-3 rounded-full px-5 py-2.5 text-sm font-medium shadow-lg">{x.text}{x.undo && <button type="button" className="press focus-visible:ring-ring rounded underline underline-offset-4 outline-none focus-visible:ring-[3px]" onClick={() => { x.undo![1](); put(null) }}>{x.undo[0]}</button>}</div>}</div>
}
/** How far the 3D land is: a bar that follows its real steps. It moves by transform, which goes on while the page is busy building. */
export const Loading = ({part, text, className = ''}: {part: number, text: string, className?: string}) => <div role="progressbar" aria-label={text} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(part * 100)} className={`glass text-foreground w-64 max-w-[80vw] rounded-2xl border px-4 py-3 text-left text-sm font-medium ${className}`}>
  <span className="flex justify-between gap-3"><span>{text}</span><span className="tabular-nums">{Math.round(part * 100)}%</span></span>
  <span className="bg-foreground/20 mt-2 block h-1.5 overflow-hidden rounded-full"><span className="bg-foreground block h-full origin-left rounded-full transition-transform duration-900 ease-out" style={{transform: `scaleX(${Math.max(.03, part)})`}} /></span>
</div>
