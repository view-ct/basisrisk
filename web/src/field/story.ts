// The made-up example of the test page, told year by year. Every figure comes from the same calculation as there (bench/score.ts); nothing is set by hand.
import {readIndex, readLoss} from '../bench/read.ts'
import {exact} from '../bench/score.ts'
export type Outcome = 'right' | 'wrong' | 'missed' | 'none'
export type Year = {year: number, rain: number, wet: number, loss: number, pay: number, outcome: Outcome, seconds: number}
const bytes = (t: string) => new TextEncoder().encode(t)
export function story({index, loss}: {index: string, loss: string}): Year[] {
  const e = exact(readIndex(bytes(index), ''), readLoss(bytes(loss), ''), 'low'), seen = new Set<Outcome>()
  return e.years.map((year, i) => {
    const outcome: Outcome = e.pay[i] > 0 ? e.worst[i] ? 'right' : 'wrong' : e.worst[i] ? 'missed' : 'none', first = !seen.has(outcome); seen.add(outcome)
    // wet: the share of the other years with less rain, for the picture. The first year of each kind stays long enough to be read
    return {year, rain: e.x[i], wet: e.x.filter(v => v < e.x[i]).length / (e.x.length - 1), loss: e.loss[i], pay: e.pay[i], outcome, seconds: first ? 6 : .85}
  })
}
export const count = (list: Year[], o: Outcome) => list.filter(y => y.outcome === o).length

const en = {
  title: 'The idea in one minute', other: 'ไทย',
  intro: (n: number) => `An insurer pays farmers whenever the season’s rain is very low, without visiting a field. But rain and harvest do not always agree. Here are ${n} made-up years.`,
  rain: 'Rain', lost: 'Lost', paid: 'Paid', mm: 'mm', ofField: 'of the planted area', ofSum: 'of the sum insured',
  outcome: {right: 'Paid, and the harvest was bad', wrong: 'Paid, but the harvest was fine', missed: 'Not paid, though the harvest was bad', none: 'Not paid, and the harvest was fine'} as Record<Outcome, string>,
  why: {right: 'Low rain and a bad harvest: the money came in the right year.', wrong: 'The rain was low, but this was not one of the bad harvests. The money came in the wrong year.', missed: 'The rain was not low enough for a payment, yet much was lost. The farmer gets nothing.', none: 'Enough rain, no bad harvest: nothing was due.'} as Record<Outcome, string>,
  waiting: 'The season has begun …', bad: (k: number, n: number) => `“Bad” means one of the ${k} worst harvests of the ${n} years.`, brown: 'The brown part of the field is the part that was lost; where it lies is chosen at random.',
  play: 'Play', pause: 'Pause', again: 'Play again', back: 'Year before', next: 'Next year', loading: 'The field is being drawn …', no3d: 'This browser cannot show the field in 3D, so the years are told here without it.',
  row: 'All years in a row. A click shows a year.',
  end: (paid: number, n: number, bad: number, hit: number) => `The insurance paid in ${paid} of ${n} years. Of the ${bad} bad harvests, ${hit} were paid and ${bad - hit} were not.`,
  parts: 'Open-source parts and licences', so: 'Is that good, or just luck? The test page works it out, for this example and for your own number.', test: 'Go to the test page',
}
export type Text = typeof en
const th: Text = {
  title: 'เข้าใจแนวคิดในหนึ่งนาที', other: 'English',
  intro: n => `บริษัทประกันจ่ายเงินให้เกษตรกรทุกครั้งที่ฝนทั้งฤดูน้อยมาก โดยไม่ต้องไปดูแปลงเลย แต่ฝนกับผลผลิตไม่ได้ไปทางเดียวกันเสมอ นี่คือ ${n} ปีที่สมมติขึ้น`,
  rain: 'ฝน', lost: 'เสียหาย', paid: 'จ่าย', mm: 'มม.', ofField: 'ของพื้นที่ปลูก', ofSum: 'ของทุนประกัน',
  outcome: {right: 'จ่าย และปีนั้นเสียหายหนักจริง', wrong: 'จ่าย ทั้งที่ปีนั้นไม่ได้เสียหายหนัก', missed: 'ไม่จ่าย ทั้งที่ปีนั้นเสียหายหนัก', none: 'ไม่จ่าย และปีนั้นไม่ได้เสียหายหนัก'},
  why: {right: 'ฝนน้อยและเสียหายหนัก เงินมาถูกปี', wrong: 'ฝนน้อย แต่ไม่ใช่ปีที่เสียหายหนัก เงินมาผิดปี', missed: 'ฝนไม่น้อยพอที่จะได้เงิน แต่เสียหายมาก เกษตรกรไม่ได้อะไรเลย', none: 'ฝนพอและไม่ได้เสียหายหนัก จึงไม่ต้องจ่าย'},
  waiting: 'ฤดูเพาะปลูกเริ่มแล้ว …', bad: (k, n) => `“เสียหายหนัก” คือ ${k} ปีที่เสียหายมากที่สุดจาก ${n} ปี`, brown: 'ส่วนสีน้ำตาลในแปลงคือส่วนที่เสียหาย ตำแหน่งในแปลงมาจากการสุ่ม',
  play: 'เล่น', pause: 'หยุด', again: 'เล่นอีกครั้ง', back: 'ปีก่อนหน้า', next: 'ปีถัดไป', loading: 'กำลังวาดแปลงเพาะปลูก …', no3d: 'เบราว์เซอร์นี้แสดงแปลงแบบสามมิติไม่ได้ จึงเล่าทีละปีโดยไม่มีภาพ',
  row: 'ทุกปีเรียงกัน กดที่ปีใดก็ได้เพื่อดูปีนั้น',
  end: (paid, n, bad, hit) => `ประกันจ่าย ${paid} ปีจาก ${n} ปี ในปีที่เสียหายหนัก ${bad} ปี ได้เงิน ${hit} ปี และไม่ได้เงิน ${bad - hit} ปี`,
  parts: 'ส่วนประกอบโอเพนซอร์สและสัญญาอนุญาต', so: 'แบบนี้ดีแล้วหรือแค่โชค หน้าทดสอบคำนวณให้ได้ ทั้งตัวอย่างนี้และตัวเลขของคุณเอง', test: 'ไปหน้าทดสอบ',
}
export const text = {en, th}
