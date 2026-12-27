// Just enough Markdown for METHOD.md and METHOD_TH.md: headings, paragraphs, bold words, `code` and links. Anything else is refused, so that a new kind of mark is noticed by the test and not shown as raw signs
export type Bit = {kind: 'text' | 'bold' | 'code' | 'link', text: string, href?: string}
export type Block = {level: 0 | 1 | 2, bits: Bit[]}
export function bits(s: string): Bit[] {
  const out: Bit[] = [], mark = /\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)/g; let at = 0
  for (const m of s.matchAll(mark)) {
    if (m.index > at) out.push({kind: 'text', text: s.slice(at, m.index)})
    // A file of the repository cannot be opened from a page that was downloaded alone, so its path is shown as a path
    out.push(m[1] ? {kind: 'bold', text: m[1]} : m[2] ? {kind: 'code', text: m[2]} : /^https:\/\//.test(m[4]) ? {kind: 'link', text: m[3], href: m[4]} : {kind: 'code', text: m[4]})
    at = m.index + m[0].length
  }
  if (at < s.length) out.push({kind: 'text', text: s.slice(at)})
  return out
}
export const blocks = (md: string): Block[] => md.replace(/\r/g, '').trim().split(/\n\s*\n/).map(p => {
  const m = /^(#{1,2}) (.+)$/.exec(p.trim()), text = m ? m[2] : p.trim().replace(/\s*\n\s*/g, ' ')
  const b = bits(text); if ((!m && /^(#|[-*+] |\d+\. |>|\||```|!\[)/.test(text)) || b.some(x => x.kind !== 'code' && /\*\*|`|\]\(/.test(x.text))) throw new Error(`Markdown this page cannot show: ${text.slice(0, 60)}`)
  return {level: (m ? m[1].length : 0) as 0 | 1 | 2, bits: b}
})
