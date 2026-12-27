import {chance} from './score.ts'
self.onmessage = ({data: [exact, tries]}: MessageEvent<Parameters<typeof chance>>) => self.postMessage(chance(exact, tries))
