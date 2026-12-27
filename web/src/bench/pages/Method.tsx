// The page Method: METHOD.md and METHOD_TH.md as they stand in the repository, taken in when the page is built
import en from '../../../../METHOD.md?raw'
import th from '../../../../METHOD_TH.md?raw'
import {blocks, type Bit, type Block} from './markdown.ts'
import {Mixed, Out, Page, Section, type Props} from './parts'
export const source = {en, th}
const plain = (b: Block) => b.bits.map(x => x.text).join('')
const Bits = ({of}: {of: Bit[]}) => <>{of.map((b, i) => b.kind === 'link' ? <Out key={i} href={b.href!}>{b.text}</Out> : b.kind === 'code' ? <Mixed key={i} text={`\`${b.text}\``} /> : b.kind === 'bold' ? <strong key={i} className="font-semibold">{b.text}</strong> : b.text)}</>
export function Method({lang}: Props) {
  const all = blocks(source[lang]), first = all.findIndex(b => b.level === 2), parts: {title: string, body: Block[]}[] = []
  for (const b of all.slice(first)) if (b.level === 2) parts.push({title: plain(b), body: []}); else parts.at(-1)!.body.push(b)
  return <Page title={plain(all[0])} lead={all.slice(1, first).map((b, i) => <p key={i}><Bits of={b.bits} /></p>)}>
    {parts.map(p => <Section key={p.title} title={p.title}>{p.body.map((b, i) => {
      // A paragraph that opens with bold words gets them as a line of its own, so that the page can be skimmed
      const [head, ...rest] = b.bits; return head.kind === 'bold' && rest.length ? <div key={i} className="pt-1"><h3 className="font-medium">{head.text}</h3><p><Bits of={rest} /></p></div> : <p key={i}><Bits of={b.bits} /></p> })}</Section>)}
  </Page>
}
