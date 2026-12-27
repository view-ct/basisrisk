// The farm scene, the same for every province. Illustrative landscape: which plots turn brown is random, the share of brown area follows the real provincial loss.
// Everything is generated in code (textures, plants, people, animals); no outside models or images.
import * as THREE from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {blades, canvas, clamp, crowns, fbm, flat, hash, leafCard, matte, mix, mix3, pixels, planks, plantMaterial, plants, rnd, skyTexture, smooth, tileNoise, V} from './engine.js'
import {buildRegion} from './region.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

const fanCard = canvas(256, 256, g => { g.translate(128, 176); for (let k = 0; k < 34; k++) { const a = (k / 33 - .5) * 4.3, l = 108 + rnd() * 14, s = 165 + rnd() * 85; g.save(); g.rotate(a); g.fillStyle = `rgb(${s * .9},${s},${s * .7})`; g.beginPath(); g.moveTo(-3, 0); g.lineTo(-8.5, -l * .58); g.lineTo(0, -l); g.lineTo(8.5, -l * .58); g.lineTo(3, 0); g.fill(); g.restore() } g.fillStyle = '#8c8a55'; g.fillRect(-3.5, 0, 7, 80) })
const tinMap = canvas(512, 256, (g, w, h) => pixels(g, w, h, (x, y) => { const rust = smooth(.42, .66, fbm(x / 60, y / 90)), rib = .78 + .22 * Math.sin(x / w * Math.PI * 2 * 26), sheet = (x % 128 < 2 || Math.abs(y - 128) < 1.5) ? .7 : 1; return mix3([176, 178, 174], [136, 78, 48], rust * .85).map(v => v * rib * sheet) }))
const tinBump = canvas(512, 8, (g, w, h) => pixels(g, w, h, x => { const v = 128 + 120 * Math.sin(x / w * Math.PI * 2 * 26); return [v, v, v] }), {srgb: false})
const straw = canvas(256, 64, (g, w, h) => pixels(g, w, h, (x, y) => { const l = .8 + .2 * Math.sin(x * .8) * (y % 9 < 2 ? .4 : 1) - .12 * hash(x, y); return [214 * l, 184 * l, 124 * l] }))

// ---------- smooth bodies: joined capsules turned into one skin ----------
function body(parts, step, k = .08) {
  const lo = V(1e9, 1e9, 1e9), hi = V(-1e9, -1e9, -1e9)
  for (const p of parts) for (const [q, r] of [[p.a, p.r], [p.b, p.s]]) { lo.min(V(q[0] - r, q[1] - r, q[2] - r)); hi.max(V(q[0] + r, q[1] + r, q[2] + r)) }
  lo.subScalar(step * 2 + k * .3); hi.addScalar(step * 2 + k * .3); const n = [0, 1, 2].map(i => Math.ceil((hi.getComponent(i) - lo.getComponent(i)) / step) + 1)
  const one = (p, x, y, z) => { const bx = p.b[0] - p.a[0], by = p.b[1] - p.a[1], bz = p.b[2] - p.a[2], ax = x - p.a[0], ay = y - p.a[1], az = z - p.a[2], t = clamp((ax * bx + ay * by + az * bz) / (bx * bx + by * by + bz * bz + 1e-9)); return Math.hypot(ax - bx * t, ay - by * t, az - bz * t) - p.r - (p.s - p.r) * t }
  const f = (x, y, z) => { let d = 1e9; for (const p of parts) { const e = one(p, x, y, z), kk = p.k ?? k, h = Math.max(kk - Math.abs(d - e), 0) / kk; d = Math.min(d, e) - h * h * kk * .25 } return d }
  const [X, Y, Z] = n, id = (i, j, l) => i + X * (j + Y * l), F = new Float32Array(X * Y * Z), at = new Int32Array(X * Y * Z).fill(-1), pos = [], nor = [], col = [], idx = []
  F.fill(1e3) // each part only touches the grid points around it
  for (const p of parts) { const kk = p.k ?? k, m = Math.max(p.r, p.s) + kk + step * 2, A = [0, 1, 2].map(q => Math.max(0, Math.floor((Math.min(p.a[q], p.b[q]) - m - lo.getComponent(q)) / step))), B = [0, 1, 2].map(q => Math.min(n[q] - 1, Math.ceil((Math.max(p.a[q], p.b[q]) + m - lo.getComponent(q)) / step)))
    for (let l = A[2]; l <= B[2]; l++) for (let j = A[1]; j <= B[1]; j++) for (let i = A[0]; i <= B[0]; i++) { const w = id(i, j, l), d = F[w], e = one(p, lo.x + i * step, lo.y + j * step, lo.z + l * step), h = Math.max(kk - Math.abs(d - e), 0) / kk; F[w] = Math.min(d, e) - h * h * kk * .25 } }
  const C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = []; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) E.push([a, a | b])
  for (let l = 0; l < Z - 1; l++) for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) {
    let c = 0, s = [0, 0, 0]; for (const [a, b] of E) { const A = C[a], B = C[b], p = F[id(i + A[0], j + A[1], l + A[2])], q = F[id(i + B[0], j + B[1], l + B[2])]; if (p < 0 !== q < 0) { const t = p / (p - q); for (let m = 0; m < 3; m++) s[m] += A[m] + (B[m] - A[m]) * t; c++ } }
    if (!c) continue; at[id(i, j, l)] = pos.length / 3; const x = lo.x + (i + s[0] / c) * step, y = lo.y + (j + s[1] / c) * step, z = lo.z + (l + s[2] / c) * step, e = step * .6; pos.push(x, y, z)
    const g = V(f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)).normalize(); nor.push(g.x, g.y, g.z)
    let best = parts[0], d = 1e9; for (const p of parts) { const v = one(p, x, y, z); if (v < d) { d = v; best = p } } const cc = new THREE.Color(best.c), tone = .86 + .28 * fbm(x * 9 + 5, y * 9 + z * 7, 3); col.push(cc.r * tone, cc.g * tone, cc.b * tone)
  }
  const quad = (a, b, c, d, flip) => flip ? idx.push(a, c, b, a, d, c) : idx.push(a, b, c, a, c, d)
  for (let l = 1; l < Z - 1; l++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) {
    const p = F[id(i, j, l)] < 0; if (p !== F[id(i + 1, j, l)] < 0) quad(at[id(i, j - 1, l - 1)], at[id(i, j, l - 1)], at[id(i, j, l)], at[id(i, j - 1, l)], !p)
    if (p !== F[id(i, j + 1, l)] < 0) quad(at[id(i - 1, j, l - 1)], at[id(i - 1, j, l)], at[id(i, j, l)], at[id(i, j, l - 1)], !p)
    if (p !== F[id(i, j, l + 1)] < 0) quad(at[id(i - 1, j - 1, l)], at[id(i, j - 1, l)], at[id(i, j, l)], at[id(i - 1, j, l)], !p)
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); return g
}
const P = (a, b, r, s, c, k) => ({a, b, r, s, c, k})
const pair = (a, b, r, s, c, k) => [P(a, b, r, s, c, k), P([-a[0], a[1], a[2]], [-b[0], b[1], b[2]], r, s, c, k)]
const pairZ = (a, b, r, s, c, k) => [P(a, b, r, s, c, k), P([a[0], a[1], -a[2]], [b[0], b[1], -b[2]], r, s, c, k)]

// ---------- field layout: gently curved plots ----------
const U = [-30, -23.5, -17, -10.5, -4, 3, 9.5, 16.5, 23, 30], W = [-21, -15.5, -9, -3.2, 2.6, 8.4, 14.8, 21]
const uv = (x, z) => { const u = x - .9 * Math.sin(z * .13 + 1); return [u, z - .9 * Math.sin(u * .12)] }
const xz = (u, v) => { const z = v + .9 * Math.sin(u * .12); return [u + .9 * Math.sin(z * .13 + 1), z] }
const cell = (a, x) => { let i = 0; while (i < a.length - 2 && x > a[i + 1]) i++; return i }
const isVillage = (i, j) => i >= 3 && i <= 5 && (j === 1 || j === 2), isMeadow = (i, j) => (i === 4 || i === 5) && j === 3
const plots = []; for (let i = 0; i < 9; i++) for (let j = 0; j < 7; j++) if (!isVillage(i, j) && !isMeadow(i, j)) plots.push({i, j, area: (U[i + 1] - U[i]) * (W[j + 1] - W[j]), o: rnd()})
const order = [...plots].sort((a, b) => a.o - b.o), totalArea = plots.reduce((s, p) => s + p.area, 0)
const pond = xz(-.6, -.4)
function ground(x, z) { // height, bank share, dirt share
  const [u, v] = uv(x, z), i = cell(U, u), j = cell(W, v), out = Math.max(U[0] - u, u - U[9], W[0] - v, v - W[7]), n = fbm(x * .9 + 50, z * .9 + 50, 3) - .45
  if (out > 0) { const h = .3 * Math.exp(-((out / .5) ** 2)) - .5 * smooth(0, 5, out); return [h + n * .1, 1, 0] }
  const vil = isVillage(i, j), mea = isMeadow(i, j), box = vil ? [U[3], U[6], W[1], W[3]] : mea ? [U[4], U[6], W[3], W[4]] : [U[i], U[i + 1], W[j], W[j + 1]], d = Math.min(u - box[0], box[1] - u, v - box[2], box[3] - v)
  if (vil) return [.3 + n * .09, 1 - smooth(.3, 1.6, d), smooth(.3, 1.6, d + n)]
  if (mea) { const r = Math.hypot((x - pond[0]) / 1.35, z - pond[1]); return [mix(.3, .2, smooth(0, .8, d)) + n * .12 - 1 * smooth(2.1, 1.1, r) + .1 * Math.exp(-(((r - 2.3) / .35) ** 2)), 1, smooth(2.7, 2, r) + smooth(.6, .75, fbm(x * .7, z * .7, 3)) * .8] }
  const b = Math.exp(-((d / .33) ** 2)); return [-.12 + n * .07 + b * (.42 + n * .2), smooth(.15, .7, b), 0]
}

// lets the page breathe between heavy steps
export async function createScene(el, K, {onStep, onPick, onEnd, onView, onCell, onMissing, onLoad, tags}) {
  // building pauses between its steps, so that the page can answer clicks and show how far it is
  let steps = 0; const rest = () => { onLoad?.(Math.min(.94, ++steps / 14)); return new Promise(r => setTimeout(r, 0)) }
  const small = innerWidth < 700, still = matchMedia('(prefers-reduced-motion: reduce)').matches
  const R = new THREE.WebGLRenderer({canvas: el, antialias: true, powerPreference: 'high-performance'}); let ratio = Math.min(devicePixelRatio, small ? 1.75 : 1.5); R.setPixelRatio(ratio)
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .92
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, 1, .3, 600), ctl = new OrbitControls(cam, el)
  Object.assign(ctl, {enableDamping: true, minDistance: 11, maxDistance: 2700, maxPolarAngle: 1.47, autoRotate: !still, autoRotateSpeed: .22, screenSpacePanning: false, zoomSpeed: 1.6}); ctl.addEventListener('start', () => { ctl.autoRotate = false; fly = null }); el.addEventListener('wheel', () => { ctl.autoRotate = false; fly = null }, {passive: true})

  // sky and light
  const fair = skyTexture(.5, [52, 108, 178], [204, 221, 234], [255, 254, 250], [176, 188, 204]), grey = skyTexture(.27, [112, 124, 134], [178, 182, 180], [206, 209, 210], [98, 106, 114])
  const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(fair).texture
  const skyU = {a: {value: fair}, b: {value: grey}, k: {value: 0}}
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D a,b;uniform float k;varying vec3 d;void main(){vec3 n=normalize(d);vec2 q=vec2(atan(n.z,n.x)*.15915494+.5,asin(clamp(n.y,-1.,1.))*.31830989+.5);gl_FragColor=vec4(mix(texture2D(a,q).rgb,texture2D(b,q).rgb,k)*1.25,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'})); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky)
  const fogs = [new THREE.Color().setRGB(204 / 255, 221 / 255, 234 / 255, THREE.SRGBColorSpace).multiplyScalar(1.25), new THREE.Color().setRGB(178 / 255, 182 / 255, 180 / 255, THREE.SRGBColorSpace).multiplyScalar(1.25)]; scene.fog = new THREE.Fog(0, 45, 260)
  const sun = new THREE.DirectionalLight(0xfff0d6, 3.6); sun.position.set(-34, 36, 30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, {left: -34, right: 34, top: 30, bottom: -30, near: 5, far: 110}); sun.shadow.bias = -.0004; sun.shadow.normalBias = .07; sun.shadow.radius = 3; scene.add(sun)

  const hemi = new THREE.HemisphereLight(0xcfe2f5, 0x8a8456, 1); scene.add(hemi); await rest()
  const M = matte, G = o => new THREE.MeshStandardMaterial(o)
  const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o }

  // farm ground as one surface
  const GX = small ? 200 : 266, GZ = small ? 150 : 200, tg = new THREE.PlaneGeometry(76, 56, GX, GZ).rotateX(-Math.PI / 2), tp = tg.attributes.position, tc = new Float32Array(tp.count * 4)
  const mud = new THREE.Color(0x7d6243), bank = new THREE.Color(0x76793c), dirt = new THREE.Color(0xad8a5f), cc = new THREE.Color()
  for (let i = 0; i < tp.count; i++) { const x = tp.getX(i), z = tp.getZ(i), [h, b, d] = ground(x, z), n = .8 + .4 * fbm(x * 1.7, z * 1.7, 3); tp.setY(i, h); cc.copy(mud).lerp(bank, b * (.55 + .45 * smooth(.3, .6, fbm(x * .8 + 9, z * .8, 3)))).lerp(dirt, clamp(d)); const edge = Math.min(38 - Math.abs(x), 28 - Math.abs(z)); tc.set([cc.r * n, cc.g * n, cc.b * n, smooth(0, 3.5, edge)], i * 4) }
  tg.setAttribute('color', new THREE.BufferAttribute(tc, 4)); tg.computeVertexNormals()
  const soilMat = M({vertexColors: true, transparent: true, map: tileNoise([22, 16], 7, 150, 255), bumpMap: tileNoise([26, 19], 8, 0, 255), bumpScale: 2.2}), soil = mesh(tg, soilMat); soil.castShadow = false; soil.userData.k = 'field'; scene.add(soil)

  await rest()
  // water: one sheet, seen only where the ground is lower
  const wg = new THREE.PlaneGeometry(59.4, 41.4, 40, 30).rotateX(-Math.PI / 2), wp = wg.attributes.position; for (let i = 0; i < wp.count; i++) { const [x, z] = xz(wp.getX(i), wp.getZ(i)); wp.setX(i, x); wp.setZ(i, z) } wg.computeVertexNormals()
  const rip = canvas(256, 256, (g, w, h) => pixels(g, w, h, (x, y) => { const f = (a, b) => [[3, 1, 1], [-2, 5, .8], [5, 4, .6], [-7, 3, .5], [4, -9, .4], [11, 6, .3], [-9, -10, .25], [14, -5, .2]].reduce((t, [m, q, h], i) => t + h * Math.sin((a * m + b * q) / w * 6.283 + i * 1.9), 0), d = f(x + 1, y) - f(x - 1, y), e = f(x, y + 1) - f(x, y - 1); return [128 - d * 90, 128 - e * 90, 255] }), {repeat: [13, 9], srgb: false})
  const waterMat = new THREE.MeshStandardMaterial({color: 0x4f4a37, roughness: .07, metalness: .1, transparent: true, opacity: .84, normalMap: rip, normalScale: new THREE.Vector2(.035, .035), envMapIntensity: 1.25}), water = mesh(wg, waterMat); water.castShadow = false; water.renderOrder = 1; scene.add(water)

  // rice, and grass on the banks
  const time = {value: 0}, un = {uTime: time, uGrow: {value: 0}, uRipe: {value: 0}, uDry: {value: 0}, uLost: {value: 0}}, gun = {uTime: time, uGrow: {value: .12}, uRipe: {value: 0}, uDry: {value: .25}, uLost: {value: 0}}
  const hills = [], GAP = small ? .5 : .4, byCell = new Map(plots.map((p, i) => [p.i * 10 + p.j, i])), people = [[8.6, 4.9], [6.1, 5.4]]
  for (let u = U[0]; u < U[9]; u += GAP) for (let v = W[0]; v < W[7]; v += GAP) {
    const a = u + (rnd() - .5) * .13, b = v + (rnd() - .5) * .13, i = cell(U, a), j = cell(W, b), p = byCell.get(i * 10 + j); if (p === undefined || Math.min(a - U[i], U[i + 1] - a, b - W[j], W[j + 1] - b) < .5) continue
    const [x, z] = xz(a, b); if (people.some(q => Math.hypot(q[0] - x, q[1] - z) < .42)) continue; hills.push({x, z, y: -.13, s: .92 + rnd() * .25, p, h: .92 + .16 * fbm(x * .3, z * .3, 2)})
  }
  const rice = plants(blades(small ? 6 : 8, 2, .024, .3), plantMaterial(un), hills); scene.add(rice)
  const tuftList = []; for (let k = 0; k < (small ? 9000 : 17000) && tuftList.length < (small ? 2600 : 5600); k++) { const x = (rnd() - .5) * 70, z = (rnd() - .5) * 50, [h, b, d] = ground(x, z); if (b < .6 || d > .3 || h < -.35) continue; tuftList.push({x, z, y: h - .03, s: .42 + rnd() * .5}) }
  scene.add(plants(blades(7, 2, .02, .5), plantMaterial(gun), tuftList))

  await rest()
  // trees from many small leaf cards, lit as rounded crowns
  const [cards, leafs, wood, cards2mesh, limb, tree] = crowns(mesh), fans = cards()
  function palm(x, z, h) {
    const base = ground(x, z)[0], b = V((rnd() - .5) * .7, 0, (rnd() - .5) * .7); let a = V(x, base - .2, z); for (let k = 1; k <= 5; k++) { const c = V(x + b.x * (k / 5) ** 2, base + h * k / 5, z + b.z * (k / 5) ** 2); limb(a, c, .24 - k * .018, .235 - k * .02, 9); a = c }
    for (let k = 0; k < 34; k++) { const t = k / 33, el = mix(1.35, -1.05, t), az = k * 2.399, d = V(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)), size = .74, c = a.clone().addScaledVector(d, .95), side = V(-Math.sin(az), 0, Math.cos(az)), o = fans.p.length / 3, col = t > .84 ? cc.setHSL(.1, .4, .26) : cc.setHSL(.23 + rnd() * .03, .42, .17 + .13 * (1 - t)), nn = d.clone().multiplyScalar(.5).add(V(0, .8, 0)).normalize()
      for (const [s, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { fans.p.push(c.x + side.x * s * size + d.x * q * size, c.y + d.y * q * size - (q > 0 ? .12 : 0), c.z + side.z * s * size + d.z * q * size); fans.n.push(nn.x, nn.y, nn.z); fans.c.push(col.r, col.g, col.b); fans.u.push((s + 1) / 2, (q + 1) / 2) } fans.i.push(o, o + 1, o + 2, o, o + 2, o + 3) }
  }
  [[-9.4, -13.6, 1.5], [6.8, -14.2, 1.7], [-1.6, -15, 1.35], [-9.6, -5.6, 1.15, .02], [9, -5, 1.1, -.015]].forEach(([x, z, s, h]) => tree(x, z, s, small ? 90 : 150, .3, h ?? 0))
  ;[[-13.6, 2.4, 8.6], [-17.2, -3.2, 9.6], [17.1, -9.4, 9], [16.2, -3.6, 7.6], [-3.6, 15.3, 8.4], [-24.2, 8.8, 9], [23.4, 3, 8.8], [10.2, -16, 9.8]].forEach(a => palm(...a))
  scene.add(cards2mesh(leafs, leafCard), cards2mesh(fans, fanCard)); const barkMap = planks([134, 116, 94], 7); scene.add(mesh(mergeGeometries(wood), M({map: barkMap, bumpMap: barkMap, bumpScale: 3})))

  await rest()
  // wooden stilt houses
  const wallMap = planks([150, 106, 68], 13), postMap = planks([120, 88, 60], 3), wallM = M({map: wallMap, bumpMap: wallMap, bumpScale: 3}), postM = M({map: postMap, bumpMap: postMap, bumpScale: 2}), tinM = G({map: tinMap, bumpMap: tinBump, bumpScale: 5, roughness: .5, metalness: .45, side: THREE.DoubleSide}), darkM = M({color: 0x1d1712}), clay = G({color: 0x8a4a2c, roughness: .55}), houses = new THREE.Group()
  function house(x, z, r, s = 1) {
    const g = new THREE.Group(), box = (w, h, d, m, a, b, c) => { const o = mesh(new THREE.BoxGeometry(w, h, d), m, a, b, c); g.add(o); return o }
    for (const a of [-2, 0, 2]) for (const b of [-1.5, 0, 1.5]) box(.17, 1.75, .17, postM, a, .8, b)
    box(4.5, .1, 4.4, postM, 0, 1.7, .5); for (const b of [-1.5, 0, 1.5, 2.6]) box(4.5, .14, .12, postM, 0, 1.58, b)
    box(4.2, 1.9, .09, wallM, 0, 2.7, -1.6); box(.09, 1.9, 3, wallM, -2.1, 2.7, -.1); box(.09, 1.9, 3, wallM, 2.1, 2.7, -.1); box(1.5, 1.9, .09, wallM, -1.35, 2.7, 1.4); box(1.5, 1.9, .09, wallM, 1.35, 2.7, 1.4); box(1.2, .35, .09, wallM, 0, 3.47, 1.4); box(1.2, 1.6, .05, darkM, 0, 2.5, 1.2)
    for (const a of [-1.35, 1.35]) { box(.72, .72, .05, darkM, a, 2.85, 1.43); for (const e of [-1, 1]) { const w = box(.38, .76, .04, postM, a + e * .54, 2.85, 1.52); w.rotation.y = -e * .55 } }
    for (const a of [-2.15, 2.15]) box(.07, .75, .07, postM, a, 2.1, 2.62); box(.07, .75, .07, postM, .75, 2.1, 2.62); box(1.45, .05, .05, postM, 1.45, 2.42, 2.62); box(1.45, .05, .05, postM, 1.45, 2.1, 2.62); box(1.3, .05, .05, postM, -1.5, 2.42, 2.62); box(1.3, .05, .05, postM, -1.5, 2.1, 2.62)
    const slope = (w, d, y, z0, a) => { const o = mesh(new THREE.BoxGeometry(w, .035, d), tinM, 0, y, z0); o.rotation.x = a; g.add(o) }; slope(5.2, 2.5, 4.3, 1.02, .62); slope(5.2, 2.5, 4.3, -1.06, -.62); slope(5, 1.6, 3.36, 2.55, .24); box(5.25, .07, .2, tinM, 0, 5.02, -.02)
    for (const a of [-2.08, 2.08]) { const t = new THREE.Shape([new THREE.Vector2(-1.85, 0), new THREE.Vector2(0, 1.32), new THREE.Vector2(1.85, 0)]), o = mesh(new THREE.ShapeGeometry(t), M({map: wallMap, side: THREE.DoubleSide, roughness: .9}), a, 3.62, -.05); o.rotation.y = Math.PI / 2; g.add(o) }
    for (const a of [-2.1, 2.1]) { const p = box(.08, 1.4, .08, postM, a, 2.55, 2.66); p.scale.y = 1.15 }
    for (const a of [-.55, .35]) { const o = box(.07, 2.25, .1, postM, a - .1, .85, 3.35); o.rotation.x = -.66 } for (let k = 0; k < 6; k++) box(.9, .05, .2, postM, -.2, .16 + k * .29, 4 - k * .228)
    const jar = mesh(new THREE.LatheGeometry([[0, 0], [.24, 0], [.42, .3], [.45, .55], [.33, .85], [.25, .92], [.29, 1]].map(q => new THREE.Vector2(...q)), 22), clay); for (const [a, b, c] of [[2.75, 1.5, 1], [2.85, .55, .85]]) { const j = jar.clone(); j.position.set(a, 0, b); j.scale.setScalar(c); g.add(j) }
    for (let k = 0; k < 16; k++) { const o = mesh(new THREE.CylinderGeometry(.05, .06, 1.3, 6).rotateZ(Math.PI / 2), postM, -1.1 + rnd() * .1, .08 + Math.floor(k / 5) * .1, -.6 + (k % 5) * .13); g.add(o) }
    g.position.set(x, .28, z); g.rotation.y = r; g.scale.setScalar(s); houses.add(g)
  }
  house(-5.6, -9.6, .42); house(1.4, -10.4, -.05, .96); house(6.6, -8.6, -.45, .9)
  houses.updateMatrixWorld(true); const by = new Map(); houses.traverse(o => { if (o.isMesh) { const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); g.applyMatrix4(o.matrixWorld); by.has(o.material) ? by.get(o.material).push(g) : by.set(o.material, [g]) } }); houses.clear(); for (const [m, l] of by) { const o = mesh(mergeGeometries(l), m); o.userData.k = 'house'; houses.add(o) } scene.add(houses)

  // rain gauge on the village edge
  const gauge = new THREE.Group(), gx = -3.6, gz = -3.9, gy = ground(gx, gz)[0], steel = G({color: 0xb9bdbd, metalness: .7, roughness: .35}), fill = mesh(new THREE.CylinderGeometry(.155, .155, 1, 20).translate(0, .5, 0), M({color: 0x2f78b7, roughness: .15}), 0, 1.02, 0)
  gauge.add(mesh(new THREE.BoxGeometry(.1, 1, .1), postM, 0, .5, 0), mesh(new THREE.CylinderGeometry(.19, .19, .95, 26, 1, true), new THREE.MeshStandardMaterial({color: 0xffffff, transparent: true, opacity: .25, roughness: .05, side: THREE.DoubleSide}), 0, 1.5, 0), mesh(new THREE.CylinderGeometry(.24, .2, .16, 26, 1, true), new THREE.MeshStandardMaterial({color: 0xb9bdbd, metalness: .7, roughness: .35, side: THREE.DoubleSide}), 0, 2.04, 0), mesh(new THREE.CylinderGeometry(.22, .22, .05, 26), steel, 0, 1, 0), fill)
  gauge.scale.setScalar(1.15); gauge.position.set(gx, gy, gz); gauge.traverse(o => { o.userData.k = 'gauge' }); scene.add(gauge)

  await rest()
  // farmers
  const skinM = M({vertexColors: true, roughness: .78, envMapIntensity: .7}), hatM = M({map: straw, bumpMap: straw, bumpScale: 1.5, side: THREE.DoubleSide}), SK = 0x8d5a3c
  const hat = () => mesh(new THREE.LatheGeometry([[.3, 0], [.27, .03], [.13, .105], [.1, .17], [.02, .19]].map(q => new THREE.Vector2(...q)), 28), hatM)
  function farmer({shirt, legs, scarf, bend, hands, tool}) {
    const g = new THREE.Group(), hip = bend ? .82 : .9, C = bend ? [0, 1.03, .4] : [0, 1.31, .01], H = bend ? [0, 1.03, .68] : [0, 1.6, .045], hz = bend ? -.12 : 0
    const low = body([...pair([.1, .03, bend ? .02 : 0], [.1, .05, .15], .05, .042, 0x2a2622, .03), ...pair([.1, .08, 0], [.1, .47, bend ? .06 : .03], .055, .072, legs, .04), ...pair([.1, .47, bend ? .06 : .03], [.085, hip, hz], .075, .1, legs, .06), P([-.06, hip, hz], [.06, hip, hz], .115, .115, legs, .06)], .026)
    const el = hands.map((h, i) => { const s = i ? 1 : -1, sh = [s * .175, C[1] + (bend ? -.01 : .08), C[2] + (bend ? .05 : 0)]; return [sh, [mix(sh[0], h[0], .48) + s * .07, mix(sh[1], h[1], .5), mix(sh[2], h[2], .45) - .05], h] })
    const top = body([P([0, hip + .03, hz], C, .118, .138, shirt, .07), P([-.1, C[1] + .03, C[2]], [.1, C[1] + .03, C[2]], .1, .1, shirt, .06), P([-.055, hip + .05, hz + .01], [.055, hip + .05, hz + .01], .127, .127, scarf, .01), ...el.flatMap(([a, b, c]) => [P(a, b, .06, .05, shirt, .05), P(b, [mix(b[0], c[0], .85), mix(b[1], c[1], .85), mix(b[2], c[2], .85)], .05, .038, shirt, .02), P([mix(b[0], c[0], .85), mix(b[1], c[1], .85), mix(b[2], c[2], .85)], c, .032, .036, SK, .02)]), P([mix(C[0], H[0], .4), mix(C[1], H[1], .45), mix(C[2], H[2], .45)], H, .055, .05, SK, .04), P(H, [H[0], H[1] + (bend ? -.05 : -.03), H[2] + (bend ? .05 : .02)], .096, .08, SK, .03), P([H[0], H[1] - .04, H[2] + .09], [H[0], H[1] - .055, H[2] + .1], .02, .016, SK, .02), P([H[0], mix(C[1], H[1], .42), mix(C[2], H[2], .45)], [H[0], mix(C[1], H[1], .55), mix(C[2], H[2], .55)], .078, .072, scarf, .02)], .024)
    const up = new THREE.Group(), h = hat(); h.position.set(H[0], H[1] + (bend ? .03 : .04), H[2] - (bend ? .02 : .01)); h.rotation.x = bend ? .75 : .1; const t = mesh(top, skinM); t.position.set(0, -hip, -hz); h.position.y -= hip; h.position.z -= hz; up.add(t, h); up.position.set(0, hip, hz); g.add(mesh(low, skinM), up)
    if (tool) { const o = mesh(new THREE.CylinderGeometry(.017, .02, 1.5, 7), postM, hands[1][0], .76, hands[1][2] + .02); o.rotation.x = .06; const b = mesh(new THREE.BoxGeometry(.17, .012, .22), steel, hands[1][0], .06, hands[1][2] + .08); b.rotation.x = .5; g.add(o, b) } g.userData.up = up; return g
  }
  const workers = [farmer({shirt: 0x31507a, legs: 0x2c3036, scarf: 0xa5372f, bend: true, hands: [[-.12, .3, .62], [.14, .34, .66]]}), farmer({shirt: 0x9a3d35, legs: 0x33404a, scarf: 0xd6c9a4, bend: true, hands: [[-.14, .33, .6], [.1, .29, .68]]}), farmer({shirt: 0x5f7787, legs: 0x3b3327, scarf: 0xb0452f, hands: [[-.27, .88, .05], [.32, 1.06, .2]], tool: true})]
  workers[0].position.set(people[0][0], -.12, people[0][1]); workers[0].rotation.y = .7; workers[1].position.set(people[1][0], -.12, people[1][1]); workers[1].rotation.y = -.5; workers[2].position.set(8.2, ground(8.2, .9)[0], .9); workers[2].rotation.y = -.95; workers.forEach(w => { w.scale.setScalar(1.06); scene.add(w) })

  await rest()
  // water buffalo and egrets
  const HIDE = 0x4b4540, LIGHT = 0x7b6f63, HORN = 0x37322d
  const hideM = M({vertexColors: true, roughness: .72, envMapIntensity: .8, bumpMap: null})
  const trunkGeo = body([P([-.72, 1.02, 0], [.45, 1, 0], .44, .43, HIDE, .2), P([-.2, .86, 0], [.25, .86, 0], .4, .38, HIDE, .2), P([-.95, 1.12, 0], [-.7, 1.16, 0], .3, .32, HIDE, .2), P([.45, 1.24, 0], [.72, 1.16, 0], .29, .28, HIDE, .2), P([.65, 1.08, 0], [1.12, 1.06, 0], .3, .21, HIDE, .16), P([.95, .9, 0], [1.05, .93, 0], .12, .1, LIGHT, .1),
    ...pairZ([.5, .95, .2], [.55, .5, .2], .19, .095, HIDE, .12), ...pairZ([.55, .5, .2], [.52, .14, .2], .085, .064, LIGHT, .05), ...pairZ([.52, .12, .2], [.55, .05, .2], .082, .09, 0x25211e, .02), ...pairZ([-.82, 1, .2], [-.72, .58, .23], .27, .13, HIDE, .14), ...pairZ([-.72, .58, .23], [-.9, .42, .22], .115, .08, HIDE, .07), ...pairZ([-.9, .42, .22], [-.84, .13, .21], .078, .064, LIGHT, .05), ...pairZ([-.84, .12, .21], [-.8, .05, .21], .082, .09, 0x25211e, .02)], .048)
  const hornPts = [[.02, .16, .1], [-.04, .22, .3], [-.18, .24, .5], [-.38, .27, .62], [-.6, .34, .62], [-.76, .42, .52]], headGeo = body([P([0, 0, 0], [.2, -.06, 0], .2, .17, HIDE, .12), P([.2, -.06, 0], [.56, -.24, 0], .16, .105, HIDE, .1), P([.56, -.24, 0], [.63, -.28, 0], .115, .1, 0x2b2623, .05), ...pairZ([.02, .06, .17], [-.08, .02, .4], .05, .06, HIDE, .04), ...pairZ([.22, .03, .125], [.23, .03, .13], .03, .03, 0x100d0b, .01), ...hornPts.slice(1).flatMap((q, i) => pairZ(hornPts[i], q, .062 - i * .009, .053 - i * .009, HORN, .015))], .03)
  const buffalo = (x, z, r, s, low) => { const g = new THREE.Group(), h = mesh(headGeo, hideM); h.position.set(1.18, low ? .9 : 1.12, 0); h.rotation.z = low ? -.75 : -.12; const curve = new THREE.CatmullRomCurve3([V(0, 0, 0), V(-.12, -.18, 0), V(-.15, -.5, .02), V(-.12, -.72, .02)]), tail = new THREE.Group(); tail.add(mesh(new THREE.TubeGeometry(curve, 12, .024, 6), M({color: 0x3f3934})), mesh(new THREE.SphereGeometry(.05, 8, 6).scale(1, 2.2, 1), M({color: 0x1c1815}), -.12, -.78, .02)); tail.position.set(-1.2, 1.24, 0); g.add(mesh(trunkGeo, hideM), h, tail); g.position.set(x, ground(x, z)[0] - .03, z); g.rotation.y = r; g.scale.setScalar(s); g.userData = {h, tail, base: h.rotation.z, o: rnd() * 6}; scene.add(g); return g }
  const herd = [buffalo(6, .2, -.55, 1.12, false), buffalo(3.4, 1.5, 2.75, 1.02, true), buffalo(4.7, -1.75, .5, .62, true)]
  const egretGeo = body([P([-.16, .36, 0], [.06, .42, 0], .055, .075, 0xf4f3ee, .05), P([.06, .44, 0], [.13, .56, 0], .035, .022, 0xf4f3ee, .03), P([.13, .56, 0], [.09, .68, 0], .022, .02, 0xf4f3ee, .02), P([.09, .68, 0], [.13, .71, 0], .03, .028, 0xf4f3ee, .02), P([.15, .71, 0], [.24, .69, 0], .012, .006, 0xd9a02c, .01), ...pairZ([-.02, .36, .03], [0, .02, .03], .011, .009, 0x2b2a24, .01)], .014, .03)
  for (const [x, z, r] of [[2.2, -1.9, 2.2], [1.9, 2.2, -.4], [-8, 3.1, 1], [12.4, 2.9, 3]]) { const o = mesh(egretGeo, skinM, x, ground(x, z)[0] - .01, z); o.rotation.y = r; scene.add(o) }

  await rest()
  // rain, moved on the graphics chip
  const RN = small ? 1600 : 3600, rp = new Float32Array(RN * 6), re = new Float32Array(RN * 2); for (let k = 0; k < RN; k++) { const x = (rnd() - .5) * 70, y = rnd() * 30, z = (rnd() - .5) * 60; rp.set([x, y, z, x, y, z], k * 6); re[k * 2 + 1] = 1 }
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rg.setAttribute('e', new THREE.BufferAttribute(re, 1)); const rainM = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: time}, vertexShader: 'uniform float t;attribute float e;varying float a;void main(){vec3 p=position;p.y=mod(p.y-t*(17.+mod(position.x*7.,5.)),30.)+e*.62;p.x+=e*.07;a=e;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(.86,.91,.95,.34*(1.-a*.7));}'}), rain = new THREE.LineSegments(rg, rainM); rain.frustumCulled = false; scene.add(rain)

  const region = await buildRegion({scene, rnd, noiseMap: tileNoise([1, 1], 6, 0, 255), leafCard, flat, water: waterMat, small, matte, rest, province: K, onMissing})

  // ---------- driven by the data ----------
  const S = {yi: K.years.indexOf(2019), ds: 'chirps', t: 9, play: false, started: false, season: false}, look = {wet: .5, now: .2, grow: .5, ripe: 0, lost: 0}; let fly = null, step = -1, ended = false, level = '', clip = 0, away = 0, outer = '', hold = false
  const rainAt = k => K.datasets[S.ds].rain[S.yi][k]
  function markLost() { let left = K.loss[S.yi] / 100 * totalArea; const dead = new Set(); for (const p of order) if (left > p.area / 2) { dead.add(plots.indexOf(p)); left -= p.area } const a = rice.geometry.attributes.aLost; hills.forEach((h, i) => { a.array[i] = dead.has(h.p) ? 1 : 0 }); a.needsUpdate = true }
  function target() { const k = Math.min(23, Math.floor(S.t)); let w = 55; for (let q = 0; q <= k; q++) w = w * .72 + rainAt(q); return {wet: Math.min(1.4, w / 190), now: clamp(rainAt(k) / 100), grow: clamp(S.t / 15), ripe: smooth(16.5, 23, S.t), lost: smooth(11, 20, S.t)} } // simple running store, for the picture only
  function apply(e) {
    const g = target(); for (const k in look) look[k] += (g[k] - look[k]) * e; const n = look.now
    skyU.k.value = n; scene.fog.color.copy(fogs[0]).lerp(fogs[1], n); const D = cam.position.distanceTo(ctl.target), f = Math.max(1, D / 45), zoom = clamp((D - 60) / 200); scene.fog.near = (110 - 60 * n) * f; scene.fog.far = (1500 - 900 * n * (1 - zoom)) * Math.max(1, D / 260); sun.intensity = 3.7 - 2.7 * n * (1 - .6 * zoom); scene.environmentIntensity = .5 + .3 * n; hemi.intensity = 1.35 + .75 * n; rain.visible = n > .02 && D < 110; rg.setDrawRange(0, Math.floor(RN * n) * 2)
    un.uGrow.value = look.grow; un.uRipe.value = look.ripe; un.uLost.value = look.lost; un.uDry.value = 1 - clamp(look.wet / .4); gun.uDry.value = .15 + .75 * (1 - clamp(look.wet / .5)); soilMat.color.setScalar(1.18 - .5 * clamp(look.wet)); region.plain.material.color.set(0xfff0c8).lerp(cc.set(0xe4efcc), clamp(look.wet)); region.outer.material.color.copy(region.plain.material.color)
    water.position.y = -.24 + .24 * clamp(look.wet) + Math.max(0, look.wet - .95) * .4; fill.scale.y = .02 + n * .85
  }
  const at = {field: V(-.5, 1.1, 5.6), gauge: V(gx, gy + 2.6, gz), house: V(1.2, 5.6, -10), here: V(0, 4, 0)}, v3 = V()
  const from = V(23, 4.6, 27), to = V(12.5, 5.2, 16.5), aim = V(2.6, .9, -1.2), views = {farm: [to, aim], area: [V(120, 150, 230), V(-50, 0, -50)], map: innerWidth < innerHeight ? [V(0, 2300, 840), V(0, 0, -430)] : [V(0, 1580, 860), V(0, 0, 40)]}
  function size() { const w = innerWidth, h = innerHeight; cam.aspect = w / h; cam.fov = w < h ? 52 : 36; R.setSize(w, h, false); if (S.started) w > 900 ? cam.setViewOffset(w, h, 165, 55, w, h) : cam.setViewOffset(w, h, 0, h * .2, w, h); else cam.setViewOffset(w, h, 0, w < h ? h * .12 : 0, w, h); cam.updateProjectionMatrix() }
  addEventListener('resize', size); size(); cam.position.copy(from); ctl.target.copy(aim); markLost(); apply(1)
  const redraw = () => { if (region.paint(S.ds, S.yi, S.season ? 24 : Math.min(23, Math.floor(S.t)))) onCell(region.picked()) }
  const ray = new THREE.Raycaster(); let down = null; el.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY] }); el.addEventListener('pointerup', e => { if (!S.started || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), cam); if (level === 'map') { const p = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), 0), V()); if (p) { region.choose(p.x, p.z); redraw() } return } const h = level === 'farm' && ray.intersectObjects([gauge, houses, soil], true)[0]; if (h) onPick(h.object.userData.k) })
  let last = performance.now(), slow = 0, alive = true
  // zooming in comes back to the farm instead of ending in empty grass or in another province, zooming out goes to the middle of the province: the look-at point slides there with the distance
  const mid = views.map[1].clone(), eye = views.map[0].clone(), aimMap = () => { const o = V(region.at.x, 0, region.at.z), d = V().addVectors(mid, o).sub(views.map[1]); views.map[1].add(d); views.map[0].copy(eye).add(o); return d }; aimMap()
  const free = d => smooth(26, 900, d), keep = d => 1 - smooth(200, 1500, d), slide = (t, to, k) => t.clone().sub(to).multiplyScalar(k).add(to), home = (t, d0, d1) => d1 < d0 ? free(d0) > 0 ? slide(t, aim, free(d1) / free(d0)) : t.clone() : keep(d0) > 0 ? slide(t, views.map[1], keep(d1) / keep(d0)) : t.clone(); let lastD = 0
  function frame(now) {
    if (!alive) return; if (hold) { last = now; return requestAnimationFrame(frame) } const real = Math.min(.5, (now - last) / 1000), dt = Math.min(.05, real); last = now; if (!still) time.value += dt
    if (S.play) { S.t = Math.min(24, S.t + real * 1.4); if (S.t >= 24) S.play = false }
    const k = Math.min(23, Math.floor(S.t)); if (k !== step) { step = k; onStep(k) } const end = S.t >= 24; if (end !== ended) { ended = end; onEnd(end) }
    if (fly) { fly.k = Math.min(1, fly.k + dt / (still ? .01 : fly.s)); const e = smooth(0, 1, fly.k), r = fly.d0 * (fly.d1 / fly.d0) ** e; ctl.target.lerpVectors(fly.t0, fly.t1, fly.d1 > fly.d0 ? 1 - (1 - e) ** 3 : e ** 3); v3.copy(fly.a).lerp(fly.b, e).normalize(); cam.position.copy(ctl.target).addScaledVector(v3, r); if (fly.k >= 1) fly = null }
    if (away && !fly && now > away) return requestAnimationFrame(frame)
    const D = cam.position.distanceTo(ctl.target); if (D > 2670 && !fly && !away) go('region'); if (!fly && !away && lastD && Math.abs(D - lastD) > 1e-3) { v3.copy(home(ctl.target, lastD, D)).sub(ctl.target); ctl.target.add(v3); cam.position.add(v3) } lastD = D; ctl.minPolarAngle = fly ? 0 : mix(1.02, 0, smooth(24, 220, D)); ctl.maxPolarAngle = fly ? 1.5 : mix(1.47, .72, smooth(120, 1300, D)); ctl.target.y = Math.min(ctl.target.y, 2); const reach = Math.hypot(ctl.target.x, ctl.target.z), lim = mix(26, 1000, smooth(40, 300, D)); if (reach > lim) { ctl.target.x *= lim / reach; ctl.target.z *= lim / reach } ctl.update(); if (D < 75) cam.position.y = Math.max(cam.position.y, ground(cam.position.x, cam.position.z)[0] + 1.3)
    if (Math.abs(D - clip) > clip * .06) { clip = D; cam.near = Math.max(.25, D * .02); cam.far = Math.max(5000, D * 7); cam.updateProjectionMatrix() } sky.position.copy(cam.position); sky.scale.setScalar(Math.max(1, cam.near / 100))
    const m = smooth(420, 900, D); if (m > 0) redraw(); region.show(m); rice.visible = D < 700; region.drive(still ? 0 : dt); const lv = D > 620 ? 'map' : D > 75 ? 'area' : 'farm'; if (lv !== level) { level = lv; if (!away) onView(lv) }
    apply(1 - Math.exp(-real * (still ? 60 : 3)))
    const w = time.value; workers[0].userData.up.rotation.x = .07 * Math.sin(w * 1.1); workers[1].userData.up.rotation.x = .08 * Math.sin(w * .9 + 2); workers[2].userData.up.rotation.y = .12 * Math.sin(w * .35)
    for (const b of herd) { const {h, tail, base, o} = b.userData; h.rotation.z = base + .07 * Math.sin(w * .7 + o); h.rotation.y = .12 * Math.sin(w * .43 + o * 2); tail.rotation.x = .35 * Math.sin(w * 1.7 + o) } rip.offset.set(w * .012, w * .008)
    const ms = real * 1000; if (ms < 400) { slow = ms > 25 ? slow + 1 : Math.max(0, slow - 1); if (slow > 12 && ratio > .7) { ratio = Math.max(.7, ratio * .87); R.setPixelRatio(ratio); size(); slow = 0 } }
    R.render(scene, cam)
    for (const q in at) { const e = tags[q]; if (!e) continue; v3.copy(at[q]).project(cam); e.style.transform = `translate(${(v3.x + 1) / 2 * innerWidth}px,${(1 - v3.y) / 2 * innerHeight}px) translate(-50%,-100%)`; e.style.visibility = v3.z < 1 && (q === 'here' ? level === 'area' : level === 'farm') ? '' : 'hidden' }
    requestAnimationFrame(frame)
  }
  apply(1); rain.visible = true; region.show(.5); await R.compileAsync(scene, cam); region.show(0); last = performance.now(); frame(last)
  // 'region' and 'country': the camera goes to the map view and the drawing stops there, because the flat map (country.tsx) covers it
  function go(name, s = 2.6) { const out = name === 'region' || name === 'country'; if (out) { outer = name; if (away) return onView(name); away = performance.now() + 900; onView(name); name = 'map'; s = .8 } else if (away) { away = 0; level = ''; last = performance.now() } const [p, t] = views[name], a = V().subVectors(cam.position, ctl.target), b = V().subVectors(p, t); ctl.autoRotate = false; fly = {k: 0, s, t0: ctl.target.clone(), t1: t, d0: a.length(), d1: b.length(), a: a.normalize(), b: b.normalize()} }
  function zoom(f) { if (away) { if (f < 1) go(outer === 'country' ? 'region' : 'map'); else if (outer === 'region') go('country'); return } const a = V().subVectors(cam.position, ctl.target), d = a.length(); if (d * f > 2650) return go('region'); const n = clamp(d * f, 12, 2650), dir = a.clone().normalize(), far = smooth(120, 1300, n), up = dir.clone(); up.y = Math.max(dir.y, mix(.12, .78, far)); fly = {k: 0, s: .7, t0: ctl.target.clone(), t1: home(ctl.target, d, n), d0: d, d1: n, a: dir, b: up.normalize()}; ctl.autoRotate = false }
  return {
    // nothing is drawn or played while something covers the scene
    go, zoom, hold(on) { hold = on }, set({province, ...o}) { const p = province && province !== K, y = p || o.yi !== undefined && o.yi !== S.yi; if (p) { K = province; region.use(K); const d = aimMap(); if (level === 'map' && !away && !fly) { ctl.target.add(d); cam.position.add(d) } onCell(null) } Object.assign(S, o); if (y) markLost() }, start() { S.started = true; size(); go('farm', 3.2); S.t = 0; S.play = true; step = -1 },
    dispose() { alive = false; removeEventListener('resize', size); ctl.dispose(); R.dispose() }, debug: {S, R, scene, cam, ctl, look, apply}
  }
}
