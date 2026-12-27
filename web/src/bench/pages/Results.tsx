// The page Results: results/results_table.csv as a table for people, taken in when the page is built. The texts around it are compared with the files in src/bench/pages.test.ts
import csv from '../../../../results/results_table.csv?raw'
import {Mixed, Page, Section, type Props} from './parts'
import {rows, signed, type Row} from './table.ts'
export const list = rows(csv)
/** Nine provinces with 42 years each; the nine worst years of each province are its bad years. */
export const study = {provinces: 9, years: 42, worst: 9}
export const BAD = study.provinces * study.worst
export const text = {
  en: {
    title: 'What has been tried',
    lead: (n: number) => `The table shows ${n} yearly numbers, all scored in the same way on losses of rice in nine provinces of north-east Thailand, over 42 years. None of them is shown to be better than no insurance. The project looked at other rain figures before these, for example the longest dry spell of a season. They are not in the table.`,
    // By the letter the row begins with in the file. A row without a name here is shown under the name in the file
    names: {R: 'Rain of the driest 30 days in a row, CHIRPS', T: 'All rain from July to October, CHIRPS', E: 'Rain of the driest 30 days in a row, ERA5-Land', C: 'Greenness and warmth of the ground together', D: 'Greenness seen by satellite, slow change over the years removed', H: 'Warmth of the ground seen by satellite', M: 'Half driest 30 days (CHIRPS), half greenness', S: 'Dry soil in September and October, ERA5-Land', V: 'Greenness seen by satellite'} as Record<string, string>,
    table: 'The table', how: 'The dot is the score and the bar its range (95%). At 0 an insurance built on this number is as good as none. At 1 it is as good as insurance that pays the part of the province’s true loss above its worst-20% level, for the same premium. Every range here reaches down to 0 or below. The order says nothing about which is best.',
    index: 'Yearly number', score: 'Score, and its range', hits: 'Bad years paid', luck: 'By luck', tries: 'Versions tried', first: 'comparison',
    none: '0: no insurance', best: '1', range: (r: Row) => `${signed(r.score)}, from ${signed(r.low)} to ${signed(r.high)}`,
    counts: `The nine years with the largest losses in each of the nine provinces are its bad years, ${BAD} in all. “Bad years paid” says in how many of them the insurance would have paid. “By luck” is the average for the same number of payments in years drawn by lot. “Comparison” marks the three rain figures the others are set against; the file gives no number of versions for them.`,
    limits: 'What the table does not show',
    points: ['A higher place proves nothing. The project had looked at the losses of these provinces many times before.', 'The driest 30 days with CHIRPS rain were picked because they did well on these same provinces. On six other provinces, set aside until then, they met 13 bad years against 12.1 by luck.', 'More bad years paid than by luck is not enough. The score also counts what the insurance costs in all the other years, and there the gain can be lost.', 'The mixture of rain and greenness pays small sums in more years than the others. Compare its bad years only with its own figure for luck.', 'The premium in the score covers no costs and no profit. A real one is higher, so every score would be lower.', 'The figures are for whole provinces and for losses from any cause, flood and pests included. They cannot say what happens on a single field.'],
    add: 'Add your own number', addText: 'Anybody can add a row, for example with another satellite product. The files needed are described in `submissions/README.md` in the repository. The number of versions tried stands beside every such row.',
  },
  th: {
    title: 'ผลที่ลองแล้ว',
    lead: (n: number) => `ตารางนี้มีตัวเลขประจำปี ${n} แบบ ทุกแบบคิดคะแนนด้วยวิธีเดียวกัน กับความเสียหายของข้าวในเก้าจังหวัดภาคอีสาน รวม 42 ปี ยังไม่มีแบบใดแสดงให้เห็นว่าดีกว่าไม่มีประกัน ก่อนหน้านี้โครงการเคยดูตัวเลขฝนแบบอื่นด้วย เช่น ช่วงฝนทิ้งที่ยาวที่สุดของฤดู ซึ่งไม่ได้อยู่ในตาราง`,
    names: {R: 'ฝนของช่วง 30 วันติดกันที่แห้งที่สุด (CHIRPS)', T: 'ฝนรวมเดือนกรกฎาคมถึงตุลาคม (CHIRPS)', E: 'ฝนของช่วง 30 วันติดกันที่แห้งที่สุด (ERA5-Land)', C: 'ความเขียวของพืชรวมกับความร้อนของผิวดิน', D: 'ความเขียวจากดาวเทียม ตัดการเปลี่ยนแปลงช้า ๆ ตามปีออกแล้ว', H: 'ความร้อนของผิวดินจากดาวเทียม', M: 'ช่วง 30 วันที่แห้งที่สุด (CHIRPS) ครึ่งหนึ่ง ความเขียวครึ่งหนึ่ง', S: 'ดินแห้งในเดือนกันยายนและตุลาคม (ERA5-Land)', V: 'ความเขียวจากดาวเทียม'} as Record<string, string>,
    table: 'ตารางผล', how: 'จุดคือคะแนน แถบคือช่วงของคะแนน (95%) ที่ 0 ประกันที่ใช้ตัวเลขนี้ดีเท่ากับไม่มีประกัน ที่ 1 ดีเท่ากับประกันที่จ่ายความเสียหายจริงของจังหวัดเฉพาะส่วนที่เกินระดับ 20% ที่แย่ที่สุด โดยเก็บเบี้ยเท่ากัน ทุกแถบในตารางนี้ลงไปถึง 0 หรือต่ำกว่า ลำดับในตารางไม่ได้บอกว่าแบบไหนดีที่สุด',
    index: 'ตัวเลขประจำปี', score: 'คะแนนและช่วงของคะแนน', hits: 'ปีแย่ที่ได้เงิน', luck: 'ถ้าสุ่ม', tries: 'จำนวนแบบที่ลอง', first: 'ตัวเทียบ',
    none: '0: ไม่มีประกัน', best: '1', range: (r: Row) => `${signed(r.score)} ช่วง ${signed(r.low)} ถึง ${signed(r.high)}`,
    counts: `ปีแย่คือเก้าปีที่เสียหายมากที่สุดของแต่ละจังหวัด เก้าจังหวัดรวมเป็น ${BAD} ปี “ปีแย่ที่ได้เงิน” บอกว่าประกันจะจ่ายในปีเหล่านี้กี่ปี ส่วน “ถ้าสุ่ม” คือค่าเฉลี่ยเมื่อจ่ายจำนวนปีเท่ากันแต่จับสลากเลือกปี “ตัวเทียบ” คือตัวเลขฝนสามแบบที่ใช้เทียบกับแบบอื่น ซึ่งไฟล์ผลไม่ได้ระบุจำนวนแบบที่ลอง`,
    limits: 'สิ่งที่ตารางนี้ไม่ได้บอก',
    points: ['คะแนนที่สูงกว่ายังไม่พิสูจน์อะไร เพราะโครงการเปิดดูความเสียหายของจังหวัดเหล่านี้มาแล้วหลายครั้ง', 'ฝนของช่วง 30 วันที่แห้งที่สุดจาก CHIRPS ถูกเลือกเพราะได้ผลดีกับจังหวัดชุดนี้เอง เมื่อนำไปทดสอบกับอีกหกจังหวัดที่กันไว้ จ่ายตรงปีแย่ 13 ปี ขณะที่การสุ่มจะตรงราว 12.1 ปี', 'การจ่ายตรงปีแย่มากกว่าสุ่มยังไม่พอ คะแนนคิดด้วยว่าประกันทำให้เสียเงินไปเท่าไรในปีอื่นทั้งหมด ซึ่งอาจทำให้ประโยชน์หายไป', 'แบบที่รวมฝนกับความเขียวจ่ายเงินก้อนเล็กในจำนวนปีที่มากกว่าแบบอื่น จึงควรเทียบปีแย่ที่ได้เงินกับค่า “ถ้าสุ่ม” ของแบบนี้เองเท่านั้น', 'เบี้ยที่ใช้คิดคะแนนยังไม่รวมค่าใช้จ่ายและกำไร เบี้ยจริงสูงกว่านี้ คะแนนทุกแบบจึงจะต่ำลงอีก', 'ตัวเลขเป็นของทั้งจังหวัดและรวมความเสียหายทุกสาเหตุ ทั้งน้ำท่วมและศัตรูพืช จึงบอกไม่ได้ว่าเกิดอะไรขึ้นในแปลงใดแปลงหนึ่ง'],
    add: 'เพิ่มตัวเลขของคุณ', addText: 'ใครก็เพิ่มแถวในตารางได้ เช่น ใช้ข้อมูลดาวเทียมชุดอื่น ไฟล์ที่ต้องเตรียมอธิบายไว้ใน `submissions/README.md` ใน repository และทุกแถวที่เพิ่มจะมีจำนวนแบบที่ลองกำกับไว้',
  },
}
// The scale of the small pictures runs from -1 to 1
const place = (v: number) => (Math.min(1, Math.max(-1, v)) + 1) * 50
/** Dot and range of one score over the marks for 0 and 1. The same figures stand beside it as text. */
const Range = ({r}: {r: Row}) => <div aria-hidden className="relative h-5 w-full"><span className="bg-border absolute inset-x-0 top-1/2 h-px" /><span className="bg-foreground/60 absolute inset-y-0 left-1/2 w-px" /><span className="bg-foreground/60 absolute inset-y-0 right-0 w-px" />
  <span className="bg-pay/45 absolute top-1/2 h-1.5 -translate-y-1/2 rounded-full" style={{left: `${place(r.low)}%`, width: `${place(r.high) - place(r.low)}%`}} /><span className="bg-pay absolute top-1/2 size-3 -translate-1/2 rounded-full" style={{left: `${place(r.score)}%`}} /></div>
export function Results({lang}: Props) {
  const t = text[lang], cell = 'max-sm:flex max-sm:justify-between max-sm:gap-4 sm:px-3 sm:py-3 sm:text-right sm:align-top tabular-nums', small = (s: string) => <span aria-hidden className="text-muted-foreground sm:hidden">{s}</span>
  return <Page title={t.title} lead={<p>{t.lead(list.length)}</p>}>
    <section className="space-y-4"><h2 className="text-xl font-semibold">{t.table}</h2><p className="max-w-[72ch] leading-relaxed">{t.how}</p>
      {/* On a phone every row becomes a small block with its labels; the roles keep it a table for screen readers */}
      <table role="table" className="block w-full text-sm sm:table"><thead role="rowgroup" className="max-sm:sr-only sm:table-header-group"><tr role="row" className="border-b align-bottom [&_th]:px-3 [&_th]:py-2 [&_th]:font-medium"><th role="columnheader" scope="col" className="w-[30%] pl-0! text-left">{t.index}</th><th role="columnheader" scope="col" className="w-[34%] text-left">{t.score}<span aria-hidden className="text-muted-foreground relative mt-1 block h-4 text-xs font-normal max-sm:hidden"><span className="absolute left-1/2 -translate-x-1/2 whitespace-nowrap">{t.none}</span><span className="absolute right-0">{t.best}</span></span></th>{[t.hits, t.luck, t.tries].map(h => <th key={h} role="columnheader" scope="col" className="text-right">{h}</th>)}</tr></thead>
        <tbody role="rowgroup" className="max-sm:block">{list.map(r => <tr key={r.name} role="row" className="border-b last:border-0 max-sm:block max-sm:space-y-1 max-sm:py-4"><th role="rowheader" scope="row" className="text-left font-medium max-sm:block sm:py-3 sm:pr-3 sm:align-top">{t.names[/^([A-Z]):/.exec(r.name)?.[1] ?? ''] ?? r.name}</th>
          <td role="cell" className="max-sm:block sm:px-3 sm:py-3 sm:align-top"><Range r={r} /><span className="text-muted-foreground tabular-nums">{t.range(r)}</span></td>
          <td role="cell" className={cell}>{small(t.hits)}{r.hits} / {BAD}</td><td role="cell" className={cell}>{small(t.luck)}{r.chance.toFixed(1)}</td><td role="cell" className={cell}>{small(t.tries)}{r.tries ?? t.first}</td></tr>)}</tbody></table>
      <p className="text-muted-foreground max-w-[72ch] text-sm leading-relaxed">{t.counts}</p></section>
    <Section title={t.limits}><ul className="list-disc space-y-2 pl-5">{t.points.map(p => <li key={p}>{p}</li>)}</ul></Section>
    <Section title={t.add}><p><Mixed text={t.addText} /></p></Section>
  </Page>
}
