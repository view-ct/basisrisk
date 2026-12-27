// What the farm (scene.js) and the field of no country (field/scene.js) share: chance, noise, painted textures, plants that sway, broad trees.
// Everything is generated in code. The order of the lines matters: each use of rnd() changes the next ones, and with them the look of the farm.
import * as THREE from 'three'

let seed = 11
export const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
export const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) }
export const GRID = new Float32Array(65536).map(() => rnd()), hash = (x, y) => GRID[(x & 255) + ((y & 255) << 8)]
export const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = smooth(0, 1, x - i), b = smooth(0, 1, y - j); return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b) }
export const fbm = (x, y, o = 5) => { let s = 0, a = .5; for (let k = 0; k < o; k++) { s += a * noise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= .5 } return s }

// ---------- painted textures ----------
export function canvas(w, h, draw, {repeat, srgb = true} = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h)
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat) } return t
}
export const pixels = (g, w, h, f) => { const d = g.createImageData(w, h); for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) { const c = f(x, y); d.data[i] = c[0]; d.data[i + 1] = c[1]; d.data[i + 2] = c[2]; d.data[i + 3] = 255 } g.putImageData(d, 0, 0) }
export const mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)]
export function skyTexture(cover, zenith, horizon, lit, shade) {
  const t = canvas(768, 384, (g, w, h) => pixels(g, w, h, (x, y) => {
    const el = (.5 - y / h) * Math.PI, az = (x / w - .5) * 2 * Math.PI, up = Math.sin(el)
    let c = mix3(horizon, zenith, Math.pow(clamp(up), .5)); if (up <= .015) return mix3(horizon, [122, 130, 92], smooth(0, -.25, up))
    const r = 1.5 / (up + .12), px = Math.cos(el) * Math.cos(az) * r + 40, py = Math.cos(el) * Math.sin(az) * r + 40
    const n = fbm(px, py), d = smooth(cover, cover + .24, n) * smooth(.03, .34, up), light = clamp((n - fbm(px + .22, py - .18, 4)) * 3.2 + .62)
    return mix3(c, mix3(shade, lit, light), d * .94)
  }))
  t.mapping = THREE.EquirectangularReflectionMapping; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t
}
export const tileNoise = (s, f, lo, hi) => canvas(256, 256, (g, w, h) => pixels(g, w, h, (x, y) => {
  const a = x / w, b = y / h, q = (i, j) => fbm((a + i) * f, (b + j) * f, 5), n = mix(mix(q(1, 1), q(0, 1), a), mix(q(1, 0), q(0, 0), a), b); const v = mix(lo, hi, clamp((n - .25) * 2)); return [v, v, v]
}), {repeat: s, srgb: false})
export const leafCard = canvas(256, 256, g => { for (let k = 0; k < 210; k++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 104, l = 150 + rnd() * 105; g.save(); g.translate(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); g.rotate(rnd() * 6.28); g.fillStyle = `rgb(${l * .9},${l},${l * .72})`; g.beginPath(); g.ellipse(0, 0, 15 + rnd() * 6, 5 + rnd() * 3, 0, 0, 7); g.fill(); g.restore() } })
export const planks = (tone, n) => canvas(256, 256, (g, w, h) => { for (let k = 0; k < n; k++) { const l = .72 + rnd() * .42; g.fillStyle = `rgb(${tone.map(v => Math.min(255, v * l)).join()})`; g.fillRect(k * w / n, 0, w / n, h); for (let q = 0; q < 26; q++) { g.fillStyle = `rgba(40,24,12,${rnd() * .17})`; g.fillRect((k + rnd()) * w / n, rnd() * h, 1 + rnd() * 1.4, 30 + rnd() * 150) } g.fillStyle = 'rgba(22,13,7,.75)'; g.fillRect(k * w / n, 0, 2.5, h) } })

// ---------- plants ----------
export function blades(count, segs, width, spread) {
  const p = [], c = [], ix = []
  for (let k = 0; k < count; k++) {
    const a = k * 2.399 + rnd(), s = Math.sin(a), q = Math.cos(a), l = spread * (.45 + .75 * rnd()), r = .055 * rnd(), h = .78 + .22 * rnd(), o = p.length / 3
    for (let m = 0; m <= segs; m++) { const y = m / segs, w = width * (1 - y ** 1.6), f = r + l * y * y; for (const e of m === segs ? [0] : [-1, 1]) { p.push(q * f - s * w * e, y * h, s * f + q * w * e); c.push(q, s) } }
    for (let m = 0; m < segs; m++) { const b = o + m * 2; if (m === segs - 1) ix.push(b, b + 1, b + 2); else ix.push(b, b + 1, b + 2, b + 1, b + 3, b + 2) }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(p.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('dir', new THREE.Float32BufferAttribute(c, 2)); g.setIndex(ix); return g
}
export const flat = m => { const f = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { f.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);') }; return m }
export function plantMaterial(un) {
  const m = new THREE.MeshLambertMaterial({side: THREE.DoubleSide})
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, un)
    s.vertexShader = 'uniform float uTime,uGrow,uRipe,uDry,uLost;attribute vec2 dir;attribute float aLost,aRnd;varying vec3 vPlant;\n' + s.vertexShader
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=normalize(vec3(dir.x*.55,1.,dir.y*.55));')
      .replace('#include <begin_vertex>', `float y=position.y,lost=aLost*uLost,late=clamp(uRipe*1.35-aRnd*.35,0.,1.);
        float H=mix(.4,1.02,uGrow)*(.86+.28*aRnd),lean=.55+.35*uGrow+late*.75+lost*1.1;
        vec3 transformed=vec3(position.x*lean,y*H*(1.-.55*lost)-late*.13*y*y,position.z*lean);
        vec2 w=instanceMatrix[3].xz;float g=sin(uTime*1.3+w.x*.22+w.y*.13)*.6+sin(uTime*2.3+w.x*.5-w.y*.4)*.28;
        transformed.x+=g*.13*y*y*(1.-lost*.8);transformed.z+=g*.05*y*y;
        vec3 young=vec3(.23,.42,.055),full=vec3(.105,.255,.035),ripe=vec3(.62,.405,.095),dry=vec3(.36,.31,.09),dead=vec3(.23,.135,.062);
        vec3 k=mix(young,full,uGrow*.85);k=mix(k,dry,uDry*(.35+.4*aRnd));k=mix(k,ripe,late*smoothstep(-.2,.75,y));k=mix(k,dead*(.75+.6*aRnd),lost);
        vPlant=k*mix(.26,1.12,smoothstep(0.,.85,y))*(.82+.36*aRnd);`)
    s.fragmentShader = 'varying vec3 vPlant;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=vPlant;')
  }
  return flat(m)
}
export function plants(geo, mat, list) {
  const o = new THREE.InstancedMesh(geo, mat, list.length), d = new THREE.Object3D(), lost = new Float32Array(list.length), r = new Float32Array(list.length)
  list.forEach((q, i) => { d.position.set(q.x, q.y, q.z); d.rotation.set(0, rnd() * 6.283, 0); d.scale.set(q.s, q.s * (q.h ?? 1), q.s); d.updateMatrix(); o.setMatrixAt(i, d.matrix); r[i] = rnd() })
  geo.setAttribute('aLost', new THREE.InstancedBufferAttribute(lost, 1)); geo.setAttribute('aRnd', new THREE.InstancedBufferAttribute(r, 1)); o.receiveShadow = true; o.frustumCulled = false; o.userData.list = list; return o
}


export const matte = ({roughness, metalness, envMapIntensity, ...o} = {}) => new THREE.MeshLambertMaterial(o)

/** Broad trees from many small leaf cards, lit as rounded crowns. `mesh` makes a mesh that casts shadows. Leaves and wood are collected first and drawn as one mesh each. */
export function crowns(mesh) {
  const cards = () => ({p: [], n: [], c: [], u: [], i: []}), leafs = cards(), wood = [], cc = new THREE.Color()
  function card(b, c, out, size, color, tilt) {
    const x = tilt ?? V(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), y = V().crossVectors(x, out).normalize(); if (!tilt) x.crossVectors(y, V(rnd() - .5, rnd() - .5, rnd() - .5)).normalize(); const o = b.p.length / 3
    for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { b.p.push(c.x + (x.x * s + y.x * t) * size, c.y + (x.y * s + y.y * t) * size, c.z + (x.z * s + y.z * t) * size); b.n.push(out.x, out.y, out.z); b.c.push(color.r, color.g, color.b); b.u.push((s + 1) / 2, (t + 1) / 2) } b.i.push(o, o + 1, o + 2, o, o + 2, o + 3)
  }
  const cards2mesh = (b, map) => { const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', b.p, 3], ['normal', b.n, 3], ['color', b.c, 3], ['uv', b.u, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); g.setIndex(b.i); const o = mesh(g, flat(matte({map, vertexColors: true, alphaTest: .42, side: THREE.DoubleSide}))); o.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map, alphaTest: .42, side: THREE.DoubleSide}); return o }
  function limb(a, b, r, s, n = 6) { const d = V().subVectors(b, a), g = new THREE.CylinderGeometry(s, r, d.length(), n, 3, true), q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize()); wood.push(g.applyQuaternion(q).translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)) }
  function tree(x, z, s, dense, base = .3, hue = 0) {
    const top = V(x + (rnd() - .5) * .8 * s, base + 2.1 * s, z + (rnd() - .5) * .8 * s); limb(V(x, base - .3, z), top, .2 * s, .13 * s, 7)
    for (let k = 0; k < (dense > 60 ? 7 : 3); k++) {
      const a = k * 2.4 + rnd(), r = (k ? 1.05 + rnd() * .5 : 0) * s, c = V(top.x + Math.cos(a) * r, top.y + (.7 + rnd() * 1.1) * s, top.z + Math.sin(a) * r), rad = (.95 + rnd() * .4) * s; limb(top, c, .1 * s, .035 * s, 5)
      for (let q = 0; q < dense; q++) { const n = V(rnd() - .5, rnd() - .42, rnd() - .5).normalize(), e = Math.cbrt(.35 + .65 * rnd()), t = c.clone().addScaledVector(n, rad * e).setY(c.y + n.y * rad * e * .72), up = clamp((t.y - top.y) / (2.4 * s)); card(leafs, t, n.clone().add(V(0, .35, 0)).normalize(), (dense > 60 ? .3 : .62) * s, cc.setHSL(.225 + hue + rnd() * .035, .44 + rnd() * .14, (.12 + .2 * up) * (.85 + rnd() * .35))) }
    }
  }
  return [cards, leafs, wood, cards2mesh, limb, tree]
}
