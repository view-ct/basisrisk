// A searchable menu in the shape of the shadcn/ui combobox (button, search field, list), written without cmdk and without a popover library to keep the page small.
import {useEffect, useId, useRef, useState} from 'react'
import {Check, ChevronsUpDown} from 'lucide-react'
import {Button} from '@/components/ui/button'
import {cn} from '@/lib/utils'

type Option = {value: string, label: string, search: string}
const plain = (s: string) => s.toLowerCase().replace(/[\s-]/g, '')

export function Combobox({value, options, onChange, label, placeholder, empty, className}: {value: string, options: Option[], onChange: (v: string) => void, label: string, placeholder: string, empty: string, className?: string}) {
  const [open, setOpen] = useState(false), [query, setQuery] = useState(''), [at, setAt] = useState(0), box = useRef<HTMLDivElement>(null), button = useRef<HTMLButtonElement>(null), id = useId()
  const found = options.filter(o => plain(o.search).includes(plain(query)))
  const show = (on: boolean) => { setOpen(on); setQuery(''); setAt(Math.max(0, options.findIndex(o => o.value === value))) }
  const pick = (v: string) => { show(false); button.current?.focus(); if (v !== value) onChange(v) }
  useEffect(() => { if (!open) return; const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false) }; addEventListener('pointerdown', away, true); return () => removeEventListener('pointerdown', away, true) }, [open])
  useEffect(() => { if (open) document.getElementById(`${id}${at}`)?.scrollIntoView({block: 'nearest'}) }, [open, at, id])
  const key = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') { show(false); button.current?.focus() } else if (e.key === 'Enter') { if (found[at]) pick(found[at].value) }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') setAt(k => (k + (e.key === 'ArrowDown' ? 1 : -1) + found.length) % (found.length || 1)); else return
    e.preventDefault()
  }
  return <div ref={box} data-slot="combobox" className="relative" onBlur={e => { if (e.relatedTarget && !box.current?.contains(e.relatedTarget)) setOpen(false) }}>
    <Button ref={button} variant="outline" size="sm" aria-haspopup="listbox" aria-expanded={open} aria-label={`${label}: ${options.find(o => o.value === value)?.label}`} onClick={() => show(!open)} className={cn('justify-between', className)}>{options.find(o => o.value === value)?.label}<ChevronsUpDown className="opacity-50" /></Button>
    {open && <div className="bg-popover text-popover-foreground absolute top-full left-0 mt-1 w-60 rounded-md border shadow-md">
      {/* on a touch screen the field is not focused at once, so that the keyboard does not cover the list */}
      <input role="combobox" aria-expanded aria-controls={`${id}list`} aria-activedescendant={found[at] && `${id}${at}`} aria-autocomplete="list" aria-label={placeholder} placeholder={placeholder} autoFocus={matchMedia('(hover:hover)').matches} value={query} onChange={e => { setQuery(e.target.value); setAt(0) }} onKeyDown={key} className="placeholder:text-muted-foreground h-9 w-full border-b border-(--input) bg-transparent px-3 text-sm outline-none max-lg:text-base" />
      <div role="listbox" id={`${id}list`} aria-label={label} className="max-h-72 overflow-y-auto p-1">
        {found.map((o, k) => <div key={o.value} id={`${id}${k}`} role="option" aria-selected={o.value === value} data-value={o.value} onPointerMove={() => setAt(k)} onClick={() => pick(o.value)} className={cn('flex cursor-default items-center justify-between rounded-sm px-2 py-1.5 text-sm select-none max-lg:py-2', k === at && 'bg-black/8')}>{o.label}{o.value === value && <Check className="size-4" />}</div>)}
        {!found.length && <div role="status" className="text-muted-foreground px-2 py-4 text-center text-sm">{empty}</div>}
      </div>
    </div>}
  </div>
}
