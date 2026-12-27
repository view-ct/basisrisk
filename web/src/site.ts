// What only makes sense once the page is public: the "Code on GitHub" button and the tags for link previews.
// This is the one switch. null = off. To switch both on, give the two addresses and build again:
//   {page: address of the folder that holds index.html, with / at the end, code: address of the repository}
export type Site = {page: string, code: string}
export const published: Site | null = null

const TITLE = 'ฝนนี้จ่ายไหม · Does this rain pay?', ABOUT = 'ประกันดัชนีฝนจำลองสำหรับข้าวไทย เลือกข้อมูลฝนคนละชุด ชาวนาอาจได้เงินหรือไม่ได้เงิน · Simulated rainfall insurance for Thai rice: choose the rainfall dataset and see whether the contract pays.'
const safe = (s: string) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')
// Tags for link previews. The picture (web/share.jpg, 1200x630) needs a full address, so there are none without one
export function socialTags(site: Site | null) {
  if (!site) return ''
  const picture = new URL('share.jpg', site.page).href, tags: [string, string, string][] = [
    ['name', 'description', ABOUT], ['property', 'og:type', 'website'], ['property', 'og:url', site.page], ['property', 'og:title', TITLE], ['property', 'og:description', ABOUT], ['property', 'og:locale', 'th_TH'], ['property', 'og:locale:alternate', 'en_US'],
    ['property', 'og:image', picture], ['property', 'og:image:type', 'image/jpeg'], ['property', 'og:image:width', '1200'], ['property', 'og:image:height', '630'], ['property', 'og:image:alt', TITLE], ['name', 'twitter:card', 'summary_large_image']]
  return tags.map(([kind, key, value]) => `<meta ${kind}="${key}" content="${safe(value)}">`).join('')
}
