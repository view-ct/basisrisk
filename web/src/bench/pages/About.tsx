// Privacy, and what to know before using the page. Short on purpose; tests/test_web.py and pages.test.ts check that what it says about files and storage is true of the code
import {Page, Section, type Props} from './parts'
export const text = {
  en: {title: 'Privacy and before you use this', parts: [
    ['Your files stay with you', ['The files you choose are read and calculated inside your own browser. They are not sent anywhere, and nobody who made this page can see them.', 'The page sets no cookies, counts no visitors and remembers nothing. When you close it, your figures are gone.', 'The service that hosts the page may keep ordinary records of visits, such as an internet address and a time, by its own rules.']],
    ['What the result is, and is not', ['This is a tool for learning and research. Its result is not financial or insurance advice, and not a promise that an index will pay in the right years to come.', 'No independent expert has checked the method yet, and there may be mistakes. Please check the result yourself before a decision depends on it.', 'The loss records are for whole states and regions. They say nothing about one single farm.']],
    ['Whose work this is', ['© 2026 view-chulachak. The code is under the MIT licence: anyone may use, change and pass it on, as long as this notice stays with it.', 'The data belong to their sources and keep their own terms, which are listed on the page Data and research.']]] as [string, string[]][]},
  th: {title: 'ความเป็นส่วนตัวและข้อควรรู้ก่อนใช้', parts: [
    ['ไฟล์ของคุณอยู่กับคุณ', ['ไฟล์ที่คุณเลือกถูกอ่านและคำนวณในเบราว์เซอร์ของคุณเอง ไม่ถูกส่งไปที่ใด และผู้ทำเว็บนี้มองไม่เห็น', 'เว็บนี้ไม่ใช้คุกกี้ ไม่นับผู้เข้าชม และไม่จำอะไรไว้ เมื่อปิดหน้าเว็บ ตัวเลขของคุณก็หายไป', 'ผู้ให้บริการที่ฝากเว็บไว้อาจเก็บบันทึกการเข้าชมตามปกติ เช่น หมายเลขอินเทอร์เน็ตและเวลา ตามกฎของเขาเอง']],
    ['ผลที่ได้บอกอะไร และไม่ได้บอกอะไร', ['เครื่องมือนี้ทำขึ้นเพื่อการเรียนรู้และงานวิจัย ผลที่ได้ไม่ใช่คำแนะนำทางการเงินหรือการประกันภัย และไม่ได้รับรองว่าดัชนีจะจ่ายถูกปีในอนาคต', 'วิธีคำนวณยังไม่มีผู้เชี่ยวชาญอิสระตรวจ และอาจมีข้อผิดพลาด โปรดตรวจผลด้วยตัวเองก่อนนำไปใช้ตัดสินใจ', 'ข้อมูลความเสียหายเป็นระดับรัฐหรือภูมิภาค จึงบอกอะไรเกี่ยวกับไร่นาแห่งใดแห่งหนึ่งไม่ได้']],
    ['ใครเป็นเจ้าของ', ['© 2026 view-chulachak โค้ดใช้สัญญาอนุญาต MIT ใครก็นำไปใช้ แก้ไข และเผยแพร่ต่อได้ โดยต้องคงข้อความนี้ไว้', 'ข้อมูลเป็นของแหล่งที่มาแต่ละแห่ง และใช้เงื่อนไขของแหล่งนั้น ดูได้ในหน้าข้อมูลและงานวิจัย']]] as [string, string[]][]},
}
export function About({lang}: Props) {
  const t = text[lang]
  return <Page title={t.title}>{t.parts.map(([title, lines]) => <Section key={title} title={title}>{lines.map(l => <p key={l}>{l}</p>)}</Section>)}</Page>
}
