// The wide landscape around the farm (invented: roads, villages, a town, a river) and the province map laid over it when zoomed far out.
// The map colours are real: rain per grid cell from results/web_map/<province>.json, loaded by load.ts.
import * as THREE from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {ramp, SCALE} from './ramp'
import {mapRain} from './load'

const SIZE = 1800, Y0 = -.62
const curve = p => new THREE.CatmullRomCurve3(p.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, 'centripetal')
const RIVER = curve([[-250, -900], [-205, -520], [-265, -330], [-150, -190], [-128, -80], [-190, 60], [-125, 200], [-200, 420], [-120, 620], [-170, 900]])
const HIGHWAY = curve([[-900, -300], [-520, -235], [-330, -205], [-200, -135], [-90, -72], [30, -62], [260, -92], [560, -60], [900, -110]])
const LANES = [curve([[52, -64], [50, -20], [56, 60], [40, 160], [76, 330], [60, 560], [110, 900]]), curve([[-62, -66], [-70, -160], [-40, -300], [-80, -520], [-30, -900]]), curve([[-900, 180], [-520, 120], [-330, 175], [-210, 150]]), curve([[56, 60], [220, 90], [470, 40], [900, 120]]), curve([[40, 160], [-60, 215], [-110, 205]]), curve([[260, -92], [285, -330], [240, -600], [300, -900]])]
const TOWN = [-330, -262]

// the point of an outline that lies farthest from its border: a province can be so curved that the middle of its frame is at the edge or outside
export function inside(o, kx = 1) {
  const xs = o.map(q => q[0]), ys = o.map(q => q[1]), w = Math.min(...xs), s = Math.min(...ys), W = Math.max(...xs) - w, H = Math.max(...ys) - s, N = 40; let best = [w + W / 2, s + H / 2], far = -1
  for (let i = 1; i < N; i++) for (let j = 1; j < N; j++) {
    const x = w + W * i / N, y = s + H * j / N; let odd = false, near = Infinity
    for (let k = 0, m = o.length - 1; k < o.length; m = k++) {
      const [ax, ay] = o[m], [bx, by] = o[k]; if (ay > y !== by > y && x < (bx - ax) * (y - ay) / (by - ay) + ax) odd = !odd
      const dx = (bx - ax) * kx, dy = by - ay, px = (x - ax) * kx, py = y - ay, u = Math.max(0, Math.min(1, (px * dx + py * dy) / (dx * dx + dy * dy || 1))); near = Math.min(near, Math.hypot(px - u * dx, py - u * dy))
    }
    if (odd && near > far) { far = near; best = [x, y] }
  }
  return best
}
export async function buildRegion({scene, rnd, noiseMap, leafCard, flat, water, small, matte, rest, province, onMissing}) {
  const pts = (c, n) => c.getSpacedPoints(n), river = pts(RIVER, 220), high = pts(HIGHWAY, 240), lanes = LANES.map(c => pts(c, 110)), streets = []
  for (let k = -3; k <= 3; k++) { streets.push([[TOWN[0] - 118, TOWN[1] + k * 26], [TOWN[0] + 118, TOWN[1] + k * 26]], [[TOWN[0] + k * 36, TOWN[1] - 88], [TOWN[0] + k * 36, TOWN[1] + 88]]) }
  const near = (list, x, z) => { let d = 1e9; for (const p of list) d = Math.min(d, (p.x - x) ** 2 + (p.z - z) ** 2); return Math.sqrt(d) }
  const roadD = (x, z) => Math.min(near(high, x, z), ...lanes.map(l => near(l, x, z)))
  const house = [], town = [], trees = [], inTown = (x, z, m = 0) => Math.abs(x - TOWN[0]) < 122 + m && Math.abs(z - TOWN[1]) < 92 + m
  const tree = (x, z, s) => { if (Math.abs(x) < 38 && Math.abs(z) < 28 || near(river, x, z) < 13 || near(high, x, z) < 8 || Math.max(Math.abs(x), Math.abs(z)) > 620 + 270 * ((x * 12.9898 + z * 78.233) % 1 + 1) % 1) return; trees.push([x, z, s]) }

  // villages strung along the roads
  const string = (line, from, to, step, off) => { for (let k = from; k < to; k++) { const p = line[k], q = line[Math.min(k + 1, line.length - 1)], a = Math.atan2(q.z - p.z, q.x - p.x); for (const s of [-1, 1]) for (let r = 0; r < 2; r++) { if (rnd() < .22 + r * .25) continue; const d = off + r * 15 + rnd() * 5, x = p.x - Math.sin(a) * d * s + (rnd() - .5) * step, z = p.z + Math.cos(a) * d * s + (rnd() - .5) * step; if (near(river, x, z) < 22 || roadD(x, z) < off - 3 || Math.abs(x) < 46 && Math.abs(z) < 36 || house.some(h => Math.hypot(h[0] - x, h[1] - z) < 10)) continue; house.push([x, z, -a + (s < 0 ? Math.PI : 0) + (rnd() - .5) * .3]); for (let t = 0; t < 2; t++) tree(x + (rnd() - .5) * 20, z + (rnd() - .5) * 20, .8 + rnd() * .7) } } }
  string(high, 100, 119, 5, 14); string(high, 142, 160, 5, 14); string(high, 196, 210, 5, 14); string(high, 18, 34, 5, 14); string(lanes[0], 24, 44, 5, 10); string(lanes[0], 62, 80, 5, 10); string(lanes[1], 34, 58, 5, 10); string(lanes[2], 40, 64, 5, 10); string(lanes[3], 38, 62, 5, 10); string(lanes[5], 30, 56, 5, 10)
  for (let i = -3; i < 3; i++) for (let j = -3; j < 3; j++) for (const [r, s] of [[0, 1], [1, -1]]) for (let k = 0; k < 6; k++) { const core = 1 - Math.hypot(i + .5, j + .5) / 4.2, x = TOWN[0] + i * 36 + 5.8 + k * 5, z = TOWN[1] + j * 26 + (r ? 26 - 7.5 : 7.5); if (rnd() < .08) continue; const tall = core > .5 && rnd() < .07; town.push([x, z, 4.7, tall ? 26 + rnd() * 26 : 3.4 * (1 + Math.floor(1 + rnd() * 3 * core + rnd())), tall ? 9 : 8 + rnd() * 2]) }

  for (let k = 0; k < (small ? 60 : 110); k++) { const x = (rnd() - .5) * 1700, z = (rnd() - .5) * 1700, n = 5 + rnd() * 16; if (inTown(x, z, 30) || Math.hypot(x, z) < 75 || roadD(x, z) < 26) continue; for (let t = 0; t < n; t++) tree(x + (rnd() + rnd() - 1) * 24, z + (rnd() + rnd() - 1) * 17, .9 + rnd() * .9) }

  await rest()
  // painted ground
  const c = document.createElement('canvas'), W = c.width = c.height = small ? 1536 : 2048, g = c.getContext('2d'), px = v => (v / SIZE + .5) * W, u = W / SIZE
  g.fillStyle = '#82914d'; g.fillRect(0, 0, W, W)
  const tone = ['#7f9447', '#6f8d42', '#8f9f55', '#a3a765', '#64813c', '#b0aa70', '#88994e', '#97a55b'], NX = 84, NZ = 112, J = []
  for (let i = 0; i <= NX; i++) for (let j = 0; j <= NZ; j++) { const x = (i / NX - .5) * SIZE, z = (j / NZ - .5) * SIZE; J.push([px(x + Math.sin(z * .011 + 2) * 16 + (rnd() - .5) * 7), px(z + Math.sin(x * .009) * 18 + (rnd() - .5) * 5)]) }
  for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) { const q = [i * (NZ + 1) + j, (i + 1) * (NZ + 1) + j, (i + 1) * (NZ + 1) + j + 1, i * (NZ + 1) + j + 1].map(k => J[k]), r = rnd(); g.fillStyle = r < .014 ? '#6f8790' : r < .05 ? '#5c7038' : tone[Math.floor(rnd() * 8)]; g.beginPath(); q.forEach((p, k) => k ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fill(); g.strokeStyle = 'rgba(104,108,60,.5)'; g.lineWidth = 1.2; g.stroke(); if (rnd() < .5) { const [a, b] = [q[0], q[2]], x = ((a[0] + b[0]) / 2 / W - .5) * SIZE, z = (a[1] / W - .5) * SIZE; if (!inTown(x, z, 10) && roadD(x, z) > 7) tree(x, z, .8 + rnd() * .8) } }
  const line = (l, w, col) => { g.strokeStyle = col; g.lineWidth = w * u; g.lineJoin = g.lineCap = 'round'; g.beginPath(); l.forEach((p, k) => k ? g.lineTo(px(p.x), px(p.z)) : g.moveTo(px(p.x), px(p.z))); g.stroke() }
  line(river, 46, '#6c8344'); line(river, 31, '#8d8558'); line(high, 17, '#a08e66'); lanes.forEach(l => line(l, 9, '#a08e66'))
  g.fillStyle = '#a9a593'; g.fillRect(px(TOWN[0] - 122), px(TOWN[1] - 92), 244 * u, 184 * u); const blob = (x, z, r, a, col = '30,34,16') => { const e = g.createRadialGradient(px(x), px(z), 0, px(x), px(z), r * u); e.addColorStop(0, `rgba(${col},${a})`); e.addColorStop(1, `rgba(${col},0)`); g.fillStyle = e; g.fillRect(px(x - r), px(z - r), 2 * r * u, 2 * r * u) }
  house.forEach(([x, z]) => { blob(x, z, 13, .95, '172,150,112') }); house.forEach(([x, z]) => blob(x + 2.4, z - 2, 6.5, .6)); town.forEach(([x, z, , h]) => blob(x + 2 + h * .12, z - 2 - h * .12, 6 + h * .22, .28)); trees.forEach(([x, z, s]) => blob(x + 1.3 * s, z - 1.1 * s, 3.6 * s, .5))
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8
  const detail = (m, far) => { m.onBeforeCompile = s => { s.uniforms.nz = {value: noiseMap}; if (far) s.uniforms.far = {value: far}; s.vertexShader = 'varying vec2 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position.xz;'); s.fragmentShader = 'uniform sampler2D nz;varying vec2 vW;\n' + (far ? 'uniform sampler2D far;\n' : '') + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n' + (far ? 'float edge=max(abs(vW.x),abs(vW.y))+(texture2D(nz,vW*.0021).r-.5)*420.;diffuseColor.rgb=mix(diffuseColor.rgb,diffuse*texture2D(far,vec2(vW.x+7000.,7000.-vW.y)*(22./14000.)).rgb,smoothstep(560.,800.,edge));\n' : '') + 'float q=texture2D(nz,vW*.055).r*.6+texture2D(nz,vW*.31).r*.4;diffuseColor.rgb*=.62+.62*q;') }; return m }
  const c2 = document.createElement('canvas'); c2.width = c2.height = 512; c2.getContext('2d').drawImage(c, W * .62, W * .55, W * .36, W * .36, 0, 0, 512, 512); const m2 = new THREE.CanvasTexture(c2); m2.colorSpace = THREE.SRGBColorSpace; m2.wrapS = m2.wrapT = THREE.MirroredRepeatWrapping; m2.repeat.set(22, 22); m2.anisotropy = 8
  const plain = new THREE.Mesh(new THREE.PlaneGeometry(SIZE, SIZE).rotateX(-Math.PI / 2), detail(matte({map, roughness: 1, envMapIntensity: .55}), m2)); plain.position.y = Y0; plain.receiveShadow = true
  const outer = new THREE.Mesh(new THREE.PlaneGeometry(14000, 14000).rotateX(-Math.PI / 2), detail(matte({map: m2, roughness: 1, envMapIntensity: .55}))); outer.position.y = Y0 - 1.6; scene.add(plain, outer)

  await rest()
  // roads and river as ribbons. A line that reaches the edge of the detailed landscape goes on to the horizon with a slow bend
  const onward = l => { const run = (p, q) => { const a0 = Math.atan2(p.z - q.z, p.x - q.x), out = []; let {x, z} = p; for (let k = 1; k <= 70; k++) { const a = a0 + .32 * Math.sin(k * .21 + p.x * .01) * Math.min(1, k / 6); x += Math.cos(a) * 60; z += Math.sin(a) * 60; out.push(new THREE.Vector3(x, 0, z)) } return out }, edge = p => Math.max(Math.abs(p.x), Math.abs(p.z)) > 880, n = l.length; return [...(edge(l[0]) ? run(l[0], l[2]).reverse() : []), ...l, ...(edge(l[n - 1]) ? run(l[n - 1], l[n - 3]) : [])] }
  function ribbon(line, w, y, len) { const p = [], t = [], ix = []; let run = 0; line.forEach((q, k) => { const a = line[Math.max(0, k - 1)], b = line[Math.min(line.length - 1, k + 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz); if (k) run += Math.hypot(q.x - a.x, q.z - a.z); p.push(q.x + dz / l * w / 2, y, q.z - dx / l * w / 2, q.x - dz / l * w / 2, y, q.z + dx / l * w / 2); t.push(0, run / len, 1, run / len); if (k) { const o = k * 2; ix.push(o - 2, o - 1, o, o, o - 1, o + 1) } }); const e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); e.setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)); e.setIndex(ix); e.computeVertexNormals(); if (e.attributes.normal.getY(0) < 0) { ix.reverse(); e.setIndex(ix); e.computeVertexNormals() } return e }
  const asphalt = (marks) => { const k = document.createElement('canvas'); k.width = 128; k.height = 256; const q = k.getContext('2d'); q.fillStyle = '#5b5c5e'; q.fillRect(0, 0, 128, 256); for (let i = 0; i < 2600; i++) { q.fillStyle = rnd() < .5 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.07)'; q.fillRect(rnd() * 128, rnd() * 256, 2, 2) } if (marks) { q.fillStyle = '#e4e2da'; q.fillRect(7, 0, 3, 256); q.fillRect(118, 0, 3, 256); q.fillStyle = '#dfb94a'; q.fillRect(62, 0, 4, 128) } const x = new THREE.CanvasTexture(k); x.colorSpace = THREE.SRGBColorSpace; x.wrapT = THREE.RepeatWrapping; x.anisotropy = 8; return matte({map: x, roughness: .92, envMapIntensity: .6, side: THREE.DoubleSide}) }
  const add = (geo, m, shade = false) => { const o = new THREE.Mesh(geo, m); o.receiveShadow = true; o.castShadow = shade; scene.add(o); return o }
  add(ribbon(onward(high), 9, Y0 + .16, 12), asphalt(true)); const lane = asphalt(false); add(mergeGeometries([...lanes.map(l => ribbon(onward(l), 4.6, Y0 + .12, 10)), ...streets.map(([a, b]) => ribbon([new THREE.Vector3(a[0], 0, a[1]), new THREE.Vector3(b[0], 0, b[1])], 7, Y0 + .1, 10))]), lane)
  const wm = water.clone(); wm.color.set(0x5d6b5c); wm.transparent = false; wm.normalMap = null; wm.roughness = .13; add(ribbon(onward(river), 24, Y0 + .07, 30), wm)
  const cross = high.reduce((a, p) => near(river, p.x, p.z) < near(river, a.x, a.z) ? p : a), ci = high.indexOf(cross), deck = high.slice(ci - 3, ci + 4), rail = matte({color: 0xd3d0c6, roughness: .8}); deck.slice(1).forEach((p, k) => { const a = deck[k], l = a.distanceTo(p); for (const s of [-1, 1]) { const o = add(new THREE.BoxGeometry(l + .2, .9, .25), rail); o.position.set((a.x + p.x) / 2 - (p.z - a.z) / l * 4.8 * s, Y0 + .55, (a.z + p.z) / 2 + (p.x - a.x) / l * 4.8 * s); o.rotation.y = -Math.atan2(p.z - a.z, p.x - a.x) } })

  await rest()
  // instanced buildings
  const D = new THREE.Object3D(), col = new THREE.Color()
  const many = (geo, m, list, put) => { const o = new THREE.InstancedMesh(geo, m, list.length); list.forEach((q, i) => { D.rotation.set(0, 0, 0); D.scale.set(1, 1, 1); const k = put(q); D.updateMatrix(); o.setMatrixAt(i, D.matrix); if (k) o.setColorAt(i, k) }); o.frustumCulled = false; scene.add(o); return o }
  const windows = (across, floors) => { const k = document.createElement('canvas'); k.width = 128; k.height = 256; const q = k.getContext('2d'); q.fillStyle = '#fff'; q.fillRect(0, 0, 128, 256); const fw = 128 / across, fh = 256 / floors; for (let j = 0; j < floors; j++) { q.fillStyle = 'rgba(90,84,76,.35)'; q.fillRect(0, (j + 1) * fh - fh * .06, 128, fh * .06); for (let i = 0; i < across; i++) { const door = floors === 1 && i === 1; q.fillStyle = door ? '#6b4a33' : '#4e5b66'; q.fillRect((i + .24) * fw, (j + (door ? .25 : .27)) * fh, fw * .52, fh * (door ? .7 : .4)); if (!door) { q.fillStyle = 'rgba(205,222,235,.5)'; q.fillRect((i + .24) * fw, (j + .27) * fh, fw * .2, fh * .4) } } } const x = new THREE.CanvasTexture(k); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 4; return x }
  const wallOf = (a, f) => matte({map: windows(a, f), roughness: .85, envMapIntensity: .8}), roofM = matte({roughness: .65, side: THREE.DoubleSide, envMapIntensity: .8}), wall = ['#e8dfca', '#d9cbb0', '#c9d3cf', '#e6d3bf', '#b99c78', '#f0ece1', '#c7b795'], roof = ['#a4553b', '#8d4a38', '#9aa0a0', '#4f6b86', '#5d7d62', '#b5b3aa', '#94694b', '#7c3f33']
  const gable = new THREE.BufferGeometry(); { const v = [[-.5, 0, -.5], [.5, 0, -.5], [.5, 0, .5], [-.5, 0, .5], [-.5, 1, 0], [.5, 1, 0]], f = [[3, 2, 5], [3, 5, 4], [1, 0, 4], [1, 4, 5], [0, 3, 4], [2, 1, 5]]; gable.setAttribute('position', new THREE.Float32BufferAttribute(f.flat().flatMap(i => v[i]), 3)); gable.computeVertexNormals() }
  const hs = house.map(h => [...h, 6 + rnd() * 3.5, 5 + rnd() * 2, rnd() < .22 ? 5.2 : 2.9, 1.5 + rnd()]), unit = new THREE.BoxGeometry(1, 1, 1).translate(0, .5, 0)
  for (const two of [false, true]) many(unit, wallOf(3, two ? 2 : 1), hs.filter(q => q[5] > 4 === two), ([x, z, r, w, d, h]) => { D.position.set(x, Y0, z); D.rotation.y = r; D.scale.set(w, h, d); return col.set(wall[Math.floor(rnd() * 7)]) }); many(gable, roofM, hs, ([x, z, r, w, d, h, k]) => { D.position.set(x, Y0 + h - .1, z); D.rotation.y = r; D.scale.set(w + 1.5, k, d + 1.7); return col.set(roof[Math.floor(rnd() * 8)]) })
  for (const [lo, hi, a, f] of [[0, 8, 2, 2], [8, 20, 2, 4], [20, 99, 4, 14]]) many(unit, wallOf(a, f), town.filter(q => q[3] >= lo && q[3] < hi), ([x, z, w, h, d]) => { D.position.set(x, Y0, z); D.scale.set(w, h, d); return col.set(wall[Math.floor(rnd() * 7)]) }); many(unit, roofM, town, ([x, z, w, h, d]) => { D.position.set(x, Y0 + h, z); D.scale.set(w * .98, .35, d * .98); return col.set(['#b8b4aa', '#a7a59d', '#9c6a52', '#8f9a9e'][Math.floor(rnd() * 4)]) })

  // a temple near the road
  const tx = -98, tz = -108, gold = new THREE.MeshStandardMaterial({color: 0xd9a441, metalness: .75, roughness: .32}), white = matte({color: 0xf2eee4, roughness: .7}), tile = matte({color: 0xb5512f, roughness: .5, side: THREE.DoubleSide}), T = (geo, m, x, y, z) => { const o = add(geo, m); o.position.set(tx + x, Y0 + y, tz + z); return o }
  T(new THREE.BoxGeometry(30, .7, 34), white, 0, .35, 0); T(new THREE.BoxGeometry(9, 6, 18), white, -4, 3.6, 0); for (const [w, h, d, y] of [[15, 3.4, 21, 5], [12.4, 4, 17.5, 7], [9, 4.4, 13, 9]]) { const o = T(gable, tile, -4, y, 0); o.scale.set(d, h, w); o.rotation.y = Math.PI / 2; const e = T(new THREE.BoxGeometry(.35, .35, d), gold, -4, y + h, 0); e.castShadow = false }
  T(new THREE.LatheGeometry([[4.6, 0], [4.6, 1.2], [3.8, 1.4], [3.8, 2.4], [3.1, 2.6], [3.2, 3.6], [2.6, 5.2], [1.3, 6.6], [1.1, 7.2], [.75, 8], [.32, 11.5], [0, 14.5]].map(q => new THREE.Vector2(...q)), 28), gold, 8, .7, 0); for (let k = 0; k < 14; k++) tree(tx + (rnd() - .5) * 62, tz - 22 - rnd() * 14, 1.1 + rnd() * .5)

  await rest()
  // trees
  const P = [], N = [], U2 = [], C = [], I = [], v = (x, y, z) => new THREE.Vector3(x, y, z)
  for (let k = 0; k < 15; k++) { const n = v(rnd() - .5, rnd() * .9 - .3, rnd() - .5).normalize(), p = v(n.x * 1.25, 2.6 + n.y * 1.25, n.z * 1.25), a = v(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), b = v().crossVectors(a, n).normalize(); a.crossVectors(b, v(rnd() - .5, rnd() - .5, rnd() - .5)).normalize(); const o = P.length / 3, up = n.clone().add(v(0, .5, 0)).normalize(), t = .55 + .5 * (n.y + .4); for (const [s, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(p.x + (a.x * s + b.x * q) * 1.15, p.y + (a.y * s + b.y * q) * 1.15, p.z + (a.z * s + b.z * q) * 1.15); N.push(up.x, up.y, up.z); U2.push((s + 1) / 2, (q + 1) / 2); C.push(t, t, t) } I.push(o, o + 1, o + 2, o, o + 2, o + 3) }
  const tg = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', P, 3], ['normal', N, 3], ['uv', U2, 2], ['color', C, 3]]) tg.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); tg.setIndex(I)
  const forest = trees.filter((_, i) => !small || i % 2 === 0); many(tg, flat(matte({map: leafCard, vertexColors: true, alphaTest: .4, side: THREE.DoubleSide, roughness: .8, envMapIntensity: .5})), forest, ([x, z, s]) => { D.position.set(x, Y0, z); D.rotation.y = rnd() * 6.3; D.scale.set(s * 1.05, s * (.95 + rnd() * .35), s * 1.05); return col.setHSL(.235 + rnd() * .05, .42 + rnd() * .14, .17 + rnd() * .1) })
  many(new THREE.CylinderGeometry(.13, .2, 1.7, 5).translate(0, .85, 0), matte({color: 0x6b5844}), forest.filter(q => Math.hypot(q[0], q[1]) < 260), ([x, z, s]) => { D.position.set(x, Y0, z); D.scale.setScalar(s) })

  // power line and traffic
  const poles = high.filter((_, k) => k % 4 === 0).map((p, k, a) => { const q = a[Math.min(k + 1, a.length - 1)], r = a[Math.max(k - 1, 0)], t = Math.atan2(q.z - r.z, q.x - r.x); return {x: p.x - Math.sin(t) * 7.5, z: p.z + Math.cos(t) * 7.5, t} }), wires = []
  many(mergeGeometries([new THREE.CylinderGeometry(.14, .2, 9, 6).translate(0, 4.5, 0), new THREE.BoxGeometry(.16, .16, 2.4).translate(0, 8.3, 0)]), matte({color: 0xaaa69c}), poles, p => { D.position.set(p.x, Y0, p.z); D.rotation.y = -p.t })
  poles.slice(1).forEach((p, k) => { const o = poles[k]; for (const s of [-1.1, 0, 1.1]) for (let i = 0; i < 6; i++) for (const f of [i / 6, (i + 1) / 6]) wires.push(o.x + (p.x - o.x) * f - Math.sin(o.t) * s, Y0 + 8.4 - 1.2 * 4 * f * (1 - f), o.z + (p.z - o.z) * f + Math.cos(o.t) * s) })
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wires, 3)); scene.add(new THREE.LineSegments(wg, new THREE.LineBasicMaterial({color: 0x4a4c4e, transparent: true, opacity: .55})))
  const carG = mergeGeometries([new THREE.BoxGeometry(4.3, .75, 1.8).translate(0, .75, 0), new THREE.BoxGeometry(2.2, .65, 1.6).translate(-.2, 1.42, 0)]), cars = Array.from({length: small ? 26 : 46}, (_, k) => ({t: rnd(), v: (.9 + rnd() * .5) * (k % 2 ? 1 : -1), l: k < 34 ? HIGHWAY : LANES[k % 4], len: k < 34 ? 1850 : 1000, truck: rnd() < .22}))
  const fleet = many(carG, matte({roughness: .35, metalness: .3}), cars, () => col.set(['#e9e9e7', '#c8ccd0', '#33383d', '#a23b32', '#3b5f86', '#d9c27a'][Math.floor(rnd() * 6)])), a = new THREE.Vector3(), b = new THREE.Vector3()
  function drive(dt) { cars.forEach((q, i) => { q.t = (q.t + q.v * 16 * dt / q.len + 1) % 1; q.l.getPointAt(q.t, a); q.l.getTangentAt(q.t, b); const s = Math.sign(q.v), w = q.l === HIGHWAY ? 2.1 : 1.1; D.position.set(a.x + b.z * w * s, Y0 + .16, a.z - b.x * w * s); D.rotation.set(0, -Math.atan2(b.z * s, b.x * s), 0); D.scale.set(q.truck ? 1.6 : 1, q.truck ? 1.7 : 1, q.truck ? 1.2 : 1); D.updateMatrix(); fleet.setMatrixAt(i, D.matrix) }); fleet.instanceMatrix.needsUpdate = true }

  await rest()
  // ---------- province map ----------
  const SHEET = 1426; let K, DEG, LON, LAT, kx, span, path; const mc = document.createElement('canvas'); mc.width = mc.height = 1024; const M = mc.width, mg = mc.getContext('2d'), cx = l => ((l - LON) * kx / span + .5) * M, cy = l => ((LAT - l) / span + .5) * M
  const mt = new THREE.CanvasTexture(mc); mt.colorSpace = THREE.SRGBColorSpace; mt.anisotropy = 4; mt.generateMipmaps = false; mt.minFilter = THREE.LinearFilter
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(SHEET, SHEET).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({map: mt, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false})); sheet.renderOrder = 6; sheet.position.y = 1; sheet.visible = false; scene.add(sheet)
  const tiny = document.createElement('canvas'), tg2 = tiny.getContext('2d')
  let shown = '', cur = null, pick = null; const at = {x: 0, z: 0} // the farm stands at 0, 0; `at` is where the middle of the province's frame then lies
  // every province fills the same sheet, so the scale differs between provinces
  function use(p) {
    K = p; shown = ''; cur = pick = null; const o = K.map.outline, xs = o.map(q => q[0]), ys = o.map(q => q[1]), [w, e, s, n] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]
    LON = (w + e) / 2; LAT = (s + n) / 2; kx = Math.cos(LAT * Math.PI / 180); span = 1.3 * Math.max((e - w) * kx, n - s); DEG = SHEET / span
    const [fl, ft] = inside(o, kx); at.x = (LON - fl) * kx * DEG; at.z = (ft - LAT) * DEG; sheet.position.set(at.x, 1, at.z)
    path = new Path2D(); o.forEach(([l, t], k) => k ? path.lineTo(cx(l), cy(t)) : path.moveTo(cx(l), cy(t))); path.closePath()
    mg.clearRect(0, 0, M, M); mg.save(); mg.shadowColor = 'rgba(10,25,40,.55)'; mg.shadowBlur = 26; mg.shadowOffsetY = 8; mg.fillStyle = '#fff'; mg.fill(path); mg.restore(); mt.needsUpdate = true
  }
  use(province)
  // period: 0..23 for one 5-day period, 24 for the whole season. Returns true when the picture changed.
  function paint(ds, yi, period) {
    const key = [ds, yi, period, pick].join(); if (shown === key) return false
    const w = mapRain(K.slug, ds, K.years[yi], onMissing); if (!w) return false
    onMissing(false); shown = key; const G = cur = {...K.map.datasets[ds]}, n = G.nx * G.ny; G.v = w.subarray(period * n, period * n + n); const scale = SCALE[period === 24 ? 'season' : 'week']
    mg.save(); mg.clip(path)
    tiny.width = G.nx; tiny.height = G.ny; const im = tg2.createImageData(G.nx, G.ny); for (let k = 0; k < n; k++) { im.data.set(ramp(G.v[k], scale), k * 4); im.data[k * 4 + 3] = 255 } tg2.putImageData(im, 0, 0)
    const x0 = cx(G.west), y0 = cy(G.north), w1 = cx(G.west + G.nx * G.dx) - x0, h1 = cy(G.north - G.ny * G.dy) - y0; mg.imageSmoothingEnabled = false; mg.drawImage(tiny, x0, y0, w1, h1)
    mg.beginPath(); for (let i = 1; i < G.nx; i++) { mg.moveTo(x0 + w1 * i / G.nx, y0); mg.lineTo(x0 + w1 * i / G.nx, y0 + h1) } for (let j = 1; j < G.ny; j++) { mg.moveTo(x0, y0 + h1 * j / G.ny); mg.lineTo(x0 + w1, y0 + h1 * j / G.ny) } mg.strokeStyle = 'rgba(255,255,255,.35)'; mg.lineWidth = ds === 'power' ? 2 : 1; mg.stroke()
    const p = pick && index(...pick); if (p) { mg.strokeStyle = '#111'; mg.lineWidth = 4; mg.strokeRect(cx(G.west + p[0] * G.dx), cy(G.north - p[1] * G.dy), G.dx * kx / span * M, G.dy / span * M) }
    mg.restore(); mg.strokeStyle = '#fff'; mg.lineWidth = 4; mg.lineJoin = 'round'; mg.stroke(path); mt.needsUpdate = true; return true
  }
  const index = (l, t) => { if (!cur) return null; const i = Math.floor((l - cur.west) / cur.dx), j = Math.floor((cur.north - t) / cur.dy); return i < 0 || j < 0 || i >= cur.nx || j >= cur.ny ? null : [i, j] }
  // the picked place stays when the year, period or dataset changes
  function choose(x, z) { const l = LON + (x - at.x) / DEG / kx, t = LAT - (z - at.z) / DEG; pick = mg.isPointInPath(path, cx(l), cy(t)) ? [l, t] : null }
  const picked = () => { const p = pick && index(...pick); return p ? cur.v[p[1] * cur.nx + p[0]] : null }
  return {at, plain, outer, drive, use, paint, choose, picked, show(k) { sheet.visible = k > .01; sheet.material.opacity = k * .94 }}
}
