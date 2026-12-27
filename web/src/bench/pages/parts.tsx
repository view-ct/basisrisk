// What the four pages for reading (Docs, Method, Data, Results) share: the pane, a section, a command with its copy button, and links
import {ArrowUpRight} from 'lucide-react'
import type {ReactNode} from 'react'
import {Card} from '@/components/ui/card'
import {text, type Lang} from '../text.ts'
import {CopyButton} from '../ui'
export type Props = {lang: Lang}
export const Page = ({title, lead, children}: {title: string, lead?: ReactNode, children: ReactNode}) => <main className="wall flex-1 px-3 pt-5 pb-8 sm:px-5 sm:pt-8">
  <Card className="dense enter mx-auto max-w-[860px] gap-8 px-5 py-7 sm:px-10 sm:py-10">
    <header><h1 tabIndex={-1} data-focus className="text-3xl font-semibold tracking-tight text-balance outline-none sm:text-4xl">{title}</h1>{lead && <div className="text-muted-foreground mt-3 max-w-[68ch] leading-relaxed sm:text-lg">{lead}</div>}</header>
    {children}
  </Card>
</main>
export const Section = ({title, children}: {title: string, children: ReactNode}) => <section className="space-y-3"><h2 className="text-xl font-semibold">{title}</h2><div className="max-w-[72ch] space-y-3 leading-relaxed">{children}</div></section>
const copy = {en: ['Copy', 'Copied'], th: ['คัดลอก', 'คัดลอกแล้ว']} as const
/** Lines for the terminal. They wrap instead of running out of the window; what is copied has no added breaks. */
export const Command = ({lines, lang}: {lines: string, lang: Lang}) => <div className="bg-muted rounded-2xl p-3 sm:p-4"><pre translate="no" className="font-mono text-sm leading-relaxed whitespace-pre-wrap [overflow-wrap:anywhere]">{lines}</pre><div className="mt-3"><CopyButton line={lines} label={copy[lang][0]} done={copy[lang][1]} failed={text[lang].reply.noCopy} /></div></div>
/** Leads out of the page and opens a new tab, so that a test that has been begun stays where it is. */
export const Out = ({href, children}: {href: string, children: ReactNode}) => <a href={href} target="_blank" rel="noreferrer" className="underline underline-offset-4 transition-opacity [overflow-wrap:anywhere] hover:opacity-70 active:opacity-50">{children}<ArrowUpRight aria-hidden className="ml-0.5 inline size-3.5 align-baseline" /></a>
/** Text with `code` in it. */
export const Mixed = ({text}: {text: string}) => <>{text.split(/`([^`]+)`/).map((s, i) => i % 2 ? <code key={i} translate="no" className="bg-muted rounded px-1 py-0.5 font-mono text-[.9em] [overflow-wrap:anywhere]">{s}</code> : s)}</>
