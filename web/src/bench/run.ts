import Worker from './worker.ts?worker&inline'
import type {Chance, Scored} from './score.ts'
/** chance() in a worker that is part of the page itself, so it also starts from disk. `stop` ends a calculation whose answer is no longer wanted. */
export function chanceInWorker({pay, loss, ceiling, rib}: Scored, tries: number): {answer: Promise<Chance>, stop: () => void} {
  const w = new Worker(), answer = new Promise<Chance>((ok, no) => { w.onmessage = e => { ok(e.data); w.terminate() }; w.onerror = e => { no(new Error(e.message)); w.terminate() } })
  w.postMessage([{pay, loss, ceiling, rib}, tries]); return {answer, stop: () => w.terminate()}
}
