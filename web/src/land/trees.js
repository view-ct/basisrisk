// Trees for the land. A few trees with thousands of leaves are built once, photographed from all sides on the graphics chip, and every tree of the land is one picture that turns to the eye:
// far finer than a tree of large cards, and two triangles instead of eighty. The sun of the land never moves, so its light is in the pictures.
import * as THREE from 'three'
import {canvas, clamp, mix, rnd, smooth, V} from '../engine.js'

export const SIDES = 12, UPS = [.26, .8], KINDS = 4   // directions around a tree, heights of the eye (radians), kinds: broad, tall, wide, bush
const leaves = () => canvas(256, 256, g => { for (let k = 0; k < 150; k++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 112, l = 165 + rnd() * 90; g.save(); g.translate(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); g.rotate(rnd() * 6.28); g.fillStyle = `rgb(${l * .96},${l},${l * .8})`; g.beginPath(); g.ellipse(0, 0, 12 + rnd() * 6, 5 + rnd() * 3, 0, 0, 7); g.fill(); g.restore() } })
// Clumps of a crown: where, how large. A tree stands about 5 high on the ground at 0
function clumps(kind) {
  const c = []
  if (kind === 1) for (let k = 0; k < 9; k++) { const t = k / 8, a = k * 2.4; c.push([Math.cos(a) * .32 * (1 - t), 1.4 + 3.5 * t, Math.sin(a) * .32 * (1 - t), mix(.8, .34, t), 1.1]) }
  else if (kind === 3) for (let k = 0; k < 7; k++) { const a = k * 2.4, r = k ? .38 + .2 * rnd() : 0; c.push([Math.cos(a) * r, k ? .3 + .35 * rnd() : .75, Math.sin(a) * r, k ? .3 + .2 * rnd() : .55, .9]) }
  else { const wide = kind === 2 ? 1.65 : 1.2, high = kind === 2 ? .72 : 1; for (let k = 0; k < 15; k++) { const y = 1 - 2 * (k + .5) / 15, r = Math.sqrt(1 - y * y), a = k * 2.4 + rnd() * .5; c.push([Math.cos(a) * r * wide, 3.05 + y * 1.25 * high + rnd() * .3, Math.sin(a) * r * wide, .62 + .38 * rnd(), .8]) } c.push([0, 3.1, 0, 1.2, .9]) }
  return c
}
function build(kind, sun) {
  const p = [], n = [], u = [], c = [], ix = [], col = new THREE.Color(), x = V(), y = V(), q = V(), out = V(), parts = clumps(kind), mid = V(), hue = [.235, .215, .25, .225][kind], total = parts.reduce((s, k) => s + k[3] ** 2, 0)
  parts.forEach(k => mid.add(q.set(k[0], k[1], k[2]))); mid.divideScalar(parts.length); const R = kind === 1 ? 1.5 : kind === 3 ? 1.1 : 2.2
  for (const [a, b, d, r, flat] of parts) { const tone = rnd() * .03 - .015
    for (let i = 0, m = Math.round((kind === 3 ? 1300 : 3600) * r * r / total); i < m; i++) {
      out.set(rnd() - .5, rnd() - .45, rnd() - .5).normalize(); const e = Math.cbrt(.4 + .6 * rnd()) * (rnd() < .06 ? 1.18 : 1); q.set(a + out.x * r * e, b + out.y * r * e * flat, d + out.z * r * e)
      x.set(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); y.crossVectors(x, out).normalize(); x.crossVectors(y, V(rnd() - .5, rnd() - .5, rnd() - .5)).normalize()
      // light and shade within the crown: towards the sun and at the outside bright, inside and below dark
      const w = V().subVectors(q, mid), lit = smooth(-1.1, 1, w.dot(sun) / R), own = smooth(-1, .9, out.dot(sun)), deep = smooth(.45, 1, e), s = (.3 + .7 * lit) * (.42 + .58 * own) * (.5 + .5 * deep)
      col.setHSL(hue + tone - .03 * lit * own + rnd() * .02, .5 + .1 * lit, (.085 + .34 * s) * (.88 + .24 * rnd())); const o = p.length / 3, size = (kind === 3 ? .11 : .17) * (.8 + .5 * rnd()); w.normalize().multiplyScalar(.5).addScaledVector(out, .7).normalize()
      for (const [f, g] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { p.push(q.x + (x.x * f + y.x * g) * size, q.y + (x.y * f + y.y * g) * size, q.z + (x.z * f + y.z * g) * size); n.push(w.x, w.y, w.z); c.push(col.r, col.g, col.b); u.push((f + 1) / 2, (g + 1) / 2) } ix.push(o, o + 1, o + 2, o, o + 2, o + 3)
    } }
  const g = new THREE.BufferGeometry(); for (const [k, a, z] of [['position', p, 3], ['normal', n, 3], ['color', c, 3], ['uv', u, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, z)); g.setIndex(ix)
  const tree = new THREE.Group(), wood = new THREE.MeshLambertMaterial({color: 0x5b4a3a}), limb = (a, b, r, s) => { const d = V().subVectors(b, a), m = new THREE.Mesh(new THREE.CylinderGeometry(s, r, d.length(), 7), wood); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.position.addVectors(a, b).multiplyScalar(.5); tree.add(m) }
  if (kind !== 3) { const top = V(.08, kind === 1 ? 1.6 : 2.1, .05); limb(V(0, -.2, 0), top, .16, .1); for (const k of parts.slice(0, 9)) limb(top, V(k[0], k[1], k[2]), .07, .02) }
  return [g, tree]
}
/** Paints one cell of a sheet of photographs. three.js smooths the whole sheet and makes its smaller copies anew after every painting; here that is put off, and done once by `develop`. */
export function snap(R, t, scene, cam) { const {samples} = t; R.setRenderTarget(t); R.clear(); t.samples = 0; t.texture.generateMipmaps = false; R.render(scene, cam); t.samples = samples; t.texture.generateMipmaps = true }
/** Finishes the sheet, all cells together: an empty picture that wipes nothing. */
export function develop(R, t, cam) { const {autoClear} = R; R.autoClear = false; t.scissorTest = false; t.viewport.set(0, 0, t.width, t.height); R.setRenderTarget(t); R.render(new THREE.Scene(), cam); R.setRenderTarget(null); R.autoClear = autoClear }
/** Photographs the kinds of tree. Returns the picture and what one tree covers in it. */
export async function photograph(R, sun, cell, rest) {
  const map = leaves(), leafM = new THREE.MeshLambertMaterial({map, vertexColors: true, alphaTest: .4, side: THREE.DoubleSide}), scene = new THREE.Scene(), W = 3.1, low = -.35, H = 6.2, cam = new THREE.OrthographicCamera(-W, W, H / 2, -H / 2, .1, 60)
  const own = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);').replace('#include <opaque_fragment>', 'outgoingLight=sqrt(outgoingLight*.5);\n#include <opaque_fragment>') }; return m }; own(leafM)
  const light = new THREE.DirectionalLight(0xffe3b4, 4.4); light.position.copy(sun).multiplyScalar(10); scene.add(light, new THREE.HemisphereLight(0xbcd2ea, 0x55602f, 1.7))
  const t = new THREE.WebGLRenderTarget(SIDES * cell, KINDS * UPS.length * cell, {samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 4}); t.scissorTest = true
  const was = R.getClearAlpha(), tone = R.toneMapping, auto = R.shadowMap.needsUpdate; R.toneMapping = THREE.NoToneMapping; R.setClearAlpha(0); R.shadowMap.needsUpdate = false
  for (let k = 0; k < KINDS; k++) {
    const [g, wood] = build(k, sun), m = new THREE.Mesh(g, leafM); wood.children.forEach(w => own(w.material)); scene.add(m, wood); const scale = k === 3 ? .42 : 1; cam.left = -W * scale; cam.right = W * scale; cam.top = H / 2 * scale; cam.bottom = -H / 2 * scale; cam.updateProjectionMatrix()
    UPS.forEach((up, v) => { for (let s = 0; s < SIDES; s++) { const a = s / SIDES * Math.PI * 2, y = low * scale + H / 2 * scale; cam.position.set(Math.cos(a) * Math.cos(up) * 25, y + Math.sin(up) * 25, Math.sin(a) * Math.cos(up) * 25); cam.lookAt(0, y, 0)
      t.viewport.set(s * cell, (k * UPS.length + v) * cell, cell, cell); t.scissor.copy(t.viewport); snap(R, t, scene, cam) } })
    scene.remove(m, wood); g.dispose(); wood.children.forEach(w => w.geometry.dispose()); await rest((k + 1) / (KINDS + .5))
  }
  develop(R, t, cam); R.toneMapping = tone; R.setClearAlpha(was); R.shadowMap.needsUpdate = auto; map.dispose(); leafM.dispose()
  return {map: t.texture, W, H, low, drop: () => t.dispose()}
}
/** A wood of such pictures: list holds [x, z, size, kind, tone]. tint is the light of the moment, seen against that of the photographs. */
export function wood(photo, list, height, tint) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3])
  const at = new Float32Array(list.length * 4), kind = new Float32Array(list.length * 2); list.forEach(([x, z, s, k, t], i) => { at.set([x, height(x, z), z, s], i * 4); kind.set([k, t], i * 2) })
  g.setAttribute('at', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('kind', new THREE.InstancedBufferAttribute(kind, 2)); g.instanceCount = list.length
  const m = new THREE.MeshLambertMaterial({alphaToCoverage: true, side: THREE.DoubleSide}); m.onBeforeCompile = s => {
    Object.assign(s.uniforms, {trees: {value: photo.map}, tint}); s.vertexShader = 'attribute vec4 at;attribute vec2 kind;varying vec2 a1,a2;varying float two,tone;\n' + s.vertexShader.replace('#include <project_vertex>', `
      float sc=at.w*(kind.x>2.5?.42:1.);vec3 mid=at.xyz+vec3(0.,${(photo.low + photo.H / 2).toFixed(3)}*sc,0.),eye=normalize(cameraPosition-mid),rt=normalize(vec3(eye.z,0.,-eye.x)),up=cross(eye,rt);
      float turn=atan(eye.z,eye.x)*${(SIDES / Math.PI / 2).toFixed(6)};turn=turn<0.?turn+${SIDES}.:turn;float s0=floor(turn);two=smoothstep(.3,.7,turn-s0);float v=kind.x*2.+step(.62,asin(eye.y));
      vec2 uv0=(position.xy*.496+.5);a1=(vec2(mod(s0,${SIDES}.),v)+uv0)/vec2(${SIDES}.,${KINDS * UPS.length}.);a2=(vec2(mod(s0+1.,${SIDES}.),v)+uv0)/vec2(${SIDES}.,${KINDS * UPS.length}.);tone=kind.y;
      vec4 mvPosition=viewMatrix*vec4(mid+(rt*position.x*${photo.W}+up*position.y*${(photo.H / 2).toFixed(3)})*sc,1.);gl_Position=projectionMatrix*mvPosition;`)
    s.fragmentShader = 'uniform sampler2D trees;uniform vec3 tint;varying vec2 a1,a2;varying float two,tone;\n' + s.fragmentShader.replace('#include <map_fragment>', 'vec4 q=mix(texture2D(trees,a1),texture2D(trees,a2),two);if(q.a<.12)discard;q.rgb/=q.a;diffuseColor.a=smoothstep(.2,.7,q.a);')
      .replace('#include <opaque_fragment>', 'outgoingLight=q.rgb*q.rgb*2.*tint*vec3(1.+tone*.9,1.+tone*.35,1.);\n#include <opaque_fragment>') }
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; return o
}
