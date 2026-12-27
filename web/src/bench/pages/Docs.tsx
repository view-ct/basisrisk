// The page Docs: the same test as a command on the visitor's own computer. The commands and the printed lines are those of README.md; src/bench/pages.test.ts compares them
import {useState, type ReactNode} from 'react'
import {Choice, Table} from '../ui'
import {Command, Mixed, Page, Section, type Props} from './parts'
const FETCH = 'git clone --depth 1 --filter=blob:none --sparse ADDRESS basisrisk\ncd basisrisk\ngit sparse-checkout set basisrisk examples\n'
export const install = {unix: `${FETCH}python3 -m venv .venv\n. .venv/bin/activate\npip install .`, windows: `${FETCH}py -m venv .venv\n.venv\\Scripts\\activate\npip install .`}
export const commands = {
  example: 'python -m basisrisk test examples/my_index.csv --bad low --province "Khon Kaen" --tries 1',
  own: 'python -m basisrisk test my_index.csv --bad low --loss my_loss.csv --tries 1',
  daily: 'python -m basisrisk RAIN.csv --yearly T.csv --season 5-9 --index total',
  countries: 'git sparse-checkout add countries\npython -m basisrisk test examples/my_index.csv --bad low --loss countries/sudan/sudan_loss.csv --region Gedaref --crop "sorghum, mechanized rainfed" --tries 1',
}
/** Lines of the output, as the command prints them for the example. */
export const printed = ['Paid in 9 years. Hits: 1 of the 9 worst years; by chance 1.8.', 'Share of the money paid outside the worst years: 81%', 'Floor to ceiling (RIB): -0.356, 95% interval -1.016 to +0.100', 'chance that a useless index scores this high: about 66.0%', 'Base premium: 12.23% of the sum insured (mean payment, no loading)'] as const
export const tables = {value: [[2021, 412.5], [2022, 187], [2023, 390]], loss: [[2021, 3], [2022, 12], [2023, 5.5]]} as const
export const text = {
  en: {
    title: 'Run it on your computer',
    lead: 'This is the same test as on this page, as one command. It suits you if you want to repeat a test exactly, put the command into a report, or call it from a program of your own. It needs no account and sends your files nowhere.',
    install: 'Install it', need: 'You need git and Python 3.11 or newer. The download is under 1 MB. Open a terminal and enter these lines:',
    system: 'Your system', systems: {unix: 'Linux or macOS', windows: 'Windows'},
    address: 'Put the address of the project’s repository, the place where this page comes from, where it says `ADDRESS`.',
    venv: {unix: 'The two lines with `.venv` make a separate place for Python packages, because the Python of Ubuntu and Debian refuses to install without one. There you may first need `sudo apt install python3-venv`.', windows: 'The two lines with `.venv` make a separate place for Python packages, so that nothing else on your computer changes.'},
    again: 'When you come back another day, go into the folder `basisrisk` and enter only the line that ends in `activate`.',
    first: 'Try the example', firstText: 'The example holds a made-up yearly number against the official crop losses of the Thai province Khon Kaen:',
    prints: 'The command prints a table of all years and then its result. These are the lines to read first:',
    lines: ['Payments came in 9 years, and only one of these was among the 9 years with the largest losses. The same number of payments in years drawn by lot would meet 1.8 of them on average.', 'Of all the money paid, 81% went to years that were not among the worst.', 'The score. At 0 the insurance is as good as none, below 0 it is worse than none. At 1 it is as good as insurance that pays the part of the true loss above its worst-20% level, for the same premium. The interval shows how far the score moves when the same years are drawn again by lot. If it includes 0, as here, the insurance is not shown to be better than none.', 'A number that knows nothing about the harvest would score this high about 66 times in 100. The smaller this figure, the harder it is to explain the score by luck.', 'What the insurance pays out in an average year. For 1,000 insured that is 122.30 a year. A real premium is higher, because it also pays for costs and profit.'],
    verdict: 'So this example does worse than chance, as a made-up number may. Below these lines the command lists what the result cannot tell.',
    own: 'Use your own files', ownText: 'You need two tables with one row per year, both from the same place. In Excel, give the columns the names shown here and save each table as “CSV UTF-8”. The figures are made up.',
    valueTable: 'Your yearly number, here rain in mm', lossTable: 'The loss, in percent',
    ownRules: ['Years are in the common era: 2024, not 2567.', 'The loss is the part of the planted area that was not harvested. With 1,000 hectares planted and 880 harvested it is 12. Amounts of money cannot be used as they are.', 'If you have yields instead, such as tonnes per hectare, give the file the header `year,yield` and name it after `--loss` in the same way. The command works out the loss from the yields, so that loss is an estimate. Do not put yields under `loss`: a high yield would be read as a high loss.', 'Leave the cell of a missing year empty.'],
    ownRun: 'Put both files into the folder `basisrisk` and enter:',
    options: [['--bad', 'The side of your number that is bad for the crop: `low` for rain if you fear drought, `high` for heat.'], ['--tries', 'How many versions of the number you have looked at, this one included: other months, other sources, other places. The best of many looks good by luck alone, and the test allows for that.'], ['--loss', 'Your file with the losses.'], ['--start, --full', 'Only if you have a contract already: the level where payment starts and the level where it is full, for example `--start 100 --full 60`. Give both or neither. Without them the command sets the levels from the other years.']],
    daily: 'You have daily rain', dailyText: 'The command can turn a table with the columns `date` and `mm` into one number per year. Dates look like 1995-07-01. This line adds up all rain from May to September and writes it to `T.csv`, which then goes into the test:',
    dailyNote: 'Choose the months in which rain matters most to your crop. If you leave out the two choices at the end, you get the driest 30 days in a row between July and October, which may be wrong for your crop. Every choice you look at counts as one more version.',
    noLoss: 'You have no record of losses', noLossText: 'Loss records of Sudan and Brazil are in the repository. The first line fetches them, the second tests the example on one region and crop of Sudan. Take a region from which your own number comes, or the result means nothing.',
    more: 'The file `CONTRIBUTING.md` in the repository says more about each choice. The command prints in English.',
  },
  th: {
    title: 'รันบนคอมของคุณ',
    lead: 'คำสั่งนี้ทดสอบแบบเดียวกับหน้าเว็บนี้ เหมาะเมื่อคุณอยากทดสอบซ้ำให้ได้เหมือนเดิม ใส่คำสั่งไว้ในรายงาน หรือเรียกใช้จากโปรแกรมของคุณเอง ไม่ต้องสมัครบัญชี และไม่ส่งไฟล์ของคุณไปที่ไหน',
    install: 'ติดตั้ง', need: 'ต้องมี git และ Python 3.11 ขึ้นไป ขนาดที่ดาวน์โหลดไม่ถึง 1 MB เปิดเทอร์มินัลแล้วพิมพ์บรรทัดเหล่านี้',
    system: 'ระบบของคุณ', systems: {unix: 'Linux หรือ macOS', windows: 'Windows'},
    address: 'ตรงคำว่า `ADDRESS` ให้ใส่ที่อยู่ของ repository ของโครงการนี้ ซึ่งเป็นที่ที่คุณได้หน้าเว็บนี้มา',
    venv: {unix: 'สองบรรทัดที่มี `.venv` สร้างพื้นที่ติดตั้งแยกสำหรับ Python เพราะ Python ของ Ubuntu และ Debian ไม่ยอมให้ติดตั้งถ้าไม่มี และบนสองระบบนี้อาจต้องรัน `sudo apt install python3-venv` ก่อน', windows: 'สองบรรทัดที่มี `.venv` สร้างพื้นที่ติดตั้งแยกสำหรับ Python ส่วนอื่นในเครื่องของคุณจึงไม่เปลี่ยน'},
    again: 'ถ้ากลับมาใช้วันอื่น ให้เข้าไปในโฟลเดอร์ `basisrisk` แล้วพิมพ์เฉพาะบรรทัดที่ลงท้ายด้วย `activate`',
    first: 'ลองกับตัวอย่าง', firstText: 'ตัวอย่างนี้นำตัวเลขประจำปีที่สมมติขึ้นไปเทียบกับความเสียหายของพืชผลในจังหวัดขอนแก่น ซึ่งเป็นตัวเลขทางการ',
    prints: 'คำสั่งจะพิมพ์ตารางทุกปีก่อน แล้วจึงบอกผลเป็นภาษาอังกฤษ บรรทัดที่ควรอ่านก่อนมีดังนี้',
    lines: ['ประกันจ่าย 9 ปี แต่มีปีเดียวที่อยู่ใน 9 ปีที่เสียหายหนักที่สุด ถ้าจ่ายจำนวนปีเท่ากันแต่จับสลากเลือกปี จะตรงเฉลี่ย 1.8 ปี', 'เงินที่จ่ายทั้งหมด 81% ไปอยู่ในปีที่ไม่ได้เสียหายหนัก', 'บรรทัดนี้คือคะแนน 0 คือดีเท่ากับไม่มีประกัน ต่ำกว่า 0 คือแย่กว่าไม่มี ส่วน 1 คือดีเท่ากับประกันที่จ่ายความเสียหายจริงเฉพาะส่วนที่เกินระดับ 20% ที่แย่ที่สุด โดยเก็บเบี้ยเท่ากัน ช่วงตัวเลขที่ตามมาบอกว่าคะแนนขยับแค่ไหนเมื่อสุ่มหยิบปีชุดเดิมซ้ำ ถ้าช่วงนี้คลุมเลข 0 เหมือนในตัวอย่าง ก็ยังไม่ได้แสดงว่าดีกว่าไม่มีประกัน', 'ตัวเลขที่ไม่เกี่ยวกับผลผลิตเลยจะได้คะแนนสูงเท่านี้ราว 66 ครั้งใน 100 ครั้ง ยิ่งค่านี้น้อย ก็ยิ่งอธิบายคะแนนด้วยโชคได้ยาก', 'เงินที่ประกันจ่ายโดยเฉลี่ยต่อปี ถ้าเอาประกันไว้ 1,000 บาท ก็คือปีละ 122.30 บาท เบี้ยจริงจะสูงกว่านี้ เพราะต้องรวมค่าใช้จ่ายและกำไร'],
    verdict: 'ตัวอย่างนี้จึงแย่กว่าการสุ่ม ซึ่งไม่แปลกเพราะเป็นตัวเลขสมมติ ใต้บรรทัดเหล่านี้ คำสั่งจะบอกต่อว่าผลนี้บอกอะไรไม่ได้บ้าง',
    own: 'ใช้ไฟล์ของคุณเอง', ownText: 'ต้องมีสองตารางจากพื้นที่เดียวกัน ปีละหนึ่งแถว ถ้าทำใน Excel ให้ตั้งชื่อคอลัมน์ตามนี้ แล้วบันทึกแต่ละตารางเป็น “CSV UTF-8” ตัวเลขข้างล่างสมมติขึ้น',
    valueTable: 'ตัวเลขประจำปีของคุณ ในที่นี้คือฝน หน่วยมิลลิเมตร', lossTable: 'ความเสียหาย เป็นเปอร์เซ็นต์',
    ownRules: ['ปีต้องเป็น ค.ศ. เช่น 2024 ไม่ใช่ 2567', 'ความเสียหายคือส่วนของพื้นที่ปลูกที่ไม่ได้เก็บเกี่ยว ถ้าปลูก 1,000 ไร่ และเก็บเกี่ยวได้ 880 ไร่ ความเสียหายคือ 12 ส่วนจำนวนเงินนำมาใช้ตรง ๆ ไม่ได้', 'ถ้ามีข้อมูลเป็นผลผลิต เช่น กิโลกรัมต่อไร่ ให้ตั้งหัวตารางเป็น `year,yield` แล้วระบุไฟล์หลัง `--loss` เหมือนกัน คำสั่งจะคำนวณความเสียหายจากผลผลิตให้ ค่าที่ได้จึงเป็นค่าประมาณ อย่าใส่ผลผลิตในคอลัมน์ `loss` เพราะปีที่ผลผลิตสูงจะถูกอ่านเป็นปีที่เสียหายมาก', 'ปีที่ไม่มีข้อมูลให้เว้นช่องว่างไว้'],
    ownRun: 'วางสองไฟล์ไว้ในโฟลเดอร์ `basisrisk` แล้วพิมพ์',
    options: [['--bad', 'ตัวเลขฝั่งที่ไม่ดีต่อพืช ถ้าเป็นฝนและห่วงแล้งใช้ `low` ถ้าเป็นความร้อนใช้ `high`'], ['--tries', 'จำนวนแบบที่คุณดูมาแล้ว นับแบบนี้ด้วย ทั้งเดือนอื่น แหล่งข้อมูลอื่น และพื้นที่อื่น เมื่อลองหลายแบบ แบบที่ดีที่สุดมักดูดีได้ด้วยโชคอย่างเดียว การทดสอบจึงนำจำนวนนี้ไปคิดด้วย'], ['--loss', 'ไฟล์ความเสียหายของคุณ'], ['--start, --full', 'ใช้เมื่อมีสัญญาอยู่แล้วเท่านั้น คือระดับที่เริ่มจ่ายและระดับที่จ่ายเต็ม เช่น `--start 100 --full 60` ต้องใส่ทั้งคู่หรือไม่ใส่เลย ถ้าไม่ใส่ คำสั่งจะตั้งระดับให้จากปีอื่น ๆ']],
    daily: 'ถ้ามีฝนรายวัน', dailyText: 'คำสั่งนี้แปลงตารางที่มีคอลัมน์ `date` และ `mm` เป็นตัวเลขปีละหนึ่งค่าได้ วันที่ต้องเขียนแบบ 1995-07-01 บรรทัดนี้รวมฝนทั้งหมดตั้งแต่เดือนพฤษภาคมถึงกันยายน แล้วเขียนลง `T.csv` ซึ่งนำไปทดสอบต่อได้',
    dailyNote: 'ควรเลือกเดือนที่ฝนสำคัญต่อพืชของคุณที่สุด ถ้าไม่ใส่สองตัวเลือกท้ายบรรทัด จะได้ฝนของช่วง 30 วันติดกันที่แห้งที่สุดระหว่างเดือนกรกฎาคมถึงตุลาคม ซึ่งอาจไม่ตรงกับพืชของคุณ ทุกตัวเลือกที่ได้ดูผลให้นับเพิ่มเป็นอีกหนึ่งแบบ',
    noLoss: 'ถ้าไม่มีข้อมูลความเสียหาย', noLossText: 'ใน repository มีข้อมูลความเสียหายของซูดานและบราซิล บรรทัดแรกดาวน์โหลดข้อมูลนี้ บรรทัดที่สองทดสอบตัวอย่างกับพื้นที่และพืชหนึ่งของซูดาน ต้องเลือกพื้นที่เดียวกับที่มาของตัวเลขของคุณ ไม่อย่างนั้นผลจะไม่มีความหมาย',
    more: 'รายละเอียดของแต่ละตัวเลือกอยู่ในไฟล์ `CONTRIBUTING_TH.md` ใน repository',
  },
}
const P = ({children}: {children: string}) => <p><Mixed text={children} /></p>
const Terms = ({of}: {of: (readonly [string, ReactNode])[]}) => <dl className="space-y-3">{of.map(([k, v]) => <div key={k}><dt translate="no" className="font-mono text-sm font-medium [overflow-wrap:anywhere]">{k}</dt><dd className="text-muted-foreground mt-0.5">{v}</dd></div>)}</dl>
/** `address`: where the repository can be fetched from. Until it is given, the commands say ADDRESS and the page explains it. */
export function Docs({lang, address = ''}: Props & {address?: string}) {
  const t = text[lang], [system, setSystem] = useState<'unix' | 'windows'>(() => typeof navigator !== 'undefined' && /Windows/.test(navigator.userAgent) ? 'windows' : 'unix')
  const Small = ({title, head, rows}: {title: string, head: string, rows: readonly (readonly [number, number])[]}) => <div><h3 className="mb-1 text-sm font-medium">{title}</h3><Table><thead><tr translate="no"><th>year</th><th>{head}</th></tr></thead><tbody>{rows.map(([y, v]) => <tr key={y}><td>{y}</td><td>{v}</td></tr>)}</tbody></Table></div>
  return <Page title={t.title} lead={<p>{t.lead}</p>}>
    <Section title={t.install}><P>{t.need}</P><Choice label={t.system} value={system} onChange={v => setSystem(v as 'unix' | 'windows')} options={[['unix', t.systems.unix], ['windows', t.systems.windows]]} />
      <Command lang={lang} lines={address ? install[system].replace('ADDRESS', address) : install[system]} />{!address && <P>{t.address}</P>}<P>{t.venv[system]}</P><P>{t.again}</P></Section>
    <Section title={t.first}><P>{t.firstText}</P><Command lang={lang} lines={commands.example} /><P>{t.prints}</P><Terms of={printed.map((p, i) => [p, t.lines[i]] as const)} /><P>{t.verdict}</P></Section>
    <Section title={t.own}><P>{t.ownText}</P><div className="grid gap-5 sm:grid-cols-2"><Small title={t.valueTable} head="value" rows={tables.value} /><Small title={t.lossTable} head="loss" rows={tables.loss} /></div>
      <ul className="list-disc space-y-1 pl-5">{t.ownRules.map(r => <li key={r}><Mixed text={r} /></li>)}</ul><P>{t.ownRun}</P><Command lang={lang} lines={commands.own} /><Terms of={t.options.map(([k, v]) => [k, <Mixed key={k} text={v} />] as const)} /></Section>
    <Section title={t.daily}><P>{t.dailyText}</P><Command lang={lang} lines={commands.daily} /><P>{t.dailyNote}</P></Section>
    <Section title={t.noLoss}><P>{t.noLossText}</P><Command lang={lang} lines={commands.countries} /><P>{t.more}</P></Section>
  </Page>
}
