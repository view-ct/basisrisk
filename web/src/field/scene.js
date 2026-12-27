// One field of a grain crop that belongs to no country, seen from a low hill. Illustrative: which part of the field turns brown is random, its size is the loss of the made-up example.
import * as THREE from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {blades, clamp, crowns, fbm, leafCard, matte, mix, planks, plantMaterial, plants, rnd, skyTexture, smooth, tileNoise, V} from '../engine.js'

const HX = 21, Z0 = -19, Z1 = 9, TRACK = 24.5   // the field: x from -HX to HX, z from Z0 to Z1; the dirt track runs beside it
const track = z => TRACK + 1.6 * Math.sin(z * .06) + Math.max(0, -z - 20) * .12
function height(x, z) {
  const far = smooth(26, 120, Math.hypot(x * .8, z + 5)), hills = 34 * fbm(x * .011 + 3.1, z * .011 + 7.7, 3) - 9, near = .5 * fbm(x * .05 + 1, z * .05, 3) - .2, field = smooth(0, 5, Math.max(Math.abs(x) - HX, Z0 - z, z - Z1))
  return near * field + hills * far * smooth(10, 90, 12 - z) + 2.6 * smooth(12, 27, z)
}

/** Builds the scene on a canvas. year({rain, loss}) sets what the next year brings: rain from 0 (driest) to 1, loss from 0 to 1. */
export async function createField(el, {still}) {
  const rest = () => new Promise(r => setTimeout(r, 0)), small = innerWidth < 700
  const R = new THREE.WebGLRenderer({canvas: el, antialias: true, powerPreference: 'high-performance'}); let ratio = Math.min(devicePixelRatio, 1.5); R.setPixelRatio(ratio)
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 1, .5, 900), cc = new THREE.Color(), mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o }

  // sky, light, haze
  const skyU = {a: {value: skyTexture(.5, [58, 114, 182], [208, 223, 233], [255, 254, 250], [180, 191, 206])}, b: {value: skyTexture(.25, [112, 124, 134], [180, 185, 184], [206, 209, 210], [104, 111, 119])}, k: {value: 0}}; await rest()
  const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 20), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D a,b;uniform float k;varying vec3 d;void main(){vec3 n=normalize(d);vec2 q=vec2(atan(n.z,n.x)*.15915494+.5,asin(clamp(n.y,-1.,1.))*.31830989+.5);gl_FragColor=vec4(mix(texture2D(a,q).rgb,texture2D(b,q).rgb,k)*1.25,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'})); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky)
  const fogs = [[208, 223, 233], [180, 185, 184]].map(c => new THREE.Color().setRGB(...c.map(v => v / 255), THREE.SRGBColorSpace).multiplyScalar(1.25)); scene.fog = new THREE.Fog(0, 60, 420)
  const sun = new THREE.DirectionalLight(0xfff0d6, 3.6); sun.position.set(-34, 34, 22); sun.castShadow = true; sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); Object.assign(sun.shadow.camera, {left: -42, right: 42, top: 34, bottom: -34, near: 5, far: 120}); sun.shadow.bias = -.0004; sun.shadow.normalBias = .07; const hemi = new THREE.HemisphereLight(0xcfe2f5, 0x8a8456, 1.4); scene.add(sun, hemi)

  // the land as one surface, with small steps near the field and wide ones on the hills
  const n = small ? 150 : 210, land = new THREE.PlaneGeometry(2, 2, n, n).rotateX(-Math.PI / 2), p = land.attributes.position, col = new Float32Array(p.count * 3), wide = t => Math.sign(t) * (34 * Math.abs(t) + 330 * Math.abs(t) ** 4)
  const soilC = new THREE.Color(0x7a5c3e), grass = new THREE.Color(0x74803a), dirt = new THREE.Color(0xa98a62), other = [0x8f8f45, 0x66783a, 0xa89a58, 0x7c8a48].map(c => new THREE.Color(c))
  for (let i = 0; i < p.count; i++) {
    const x = wide(p.getX(i)), z = wide(p.getZ(i)) - 6, inside = Math.min(HX - Math.abs(x), z - Z0, Z1 - z), d = Math.abs(x - track(z)); p.setXYZ(i, x, height(x, z), z)
    cc.copy(grass).lerp(other[Math.floor(fbm(x * .02 + 40, z * .03 + 9, 2) * 9) % 4], smooth(30, 60, Math.hypot(x, z)) * .75).lerp(dirt, .85 * smooth(1.5, .7, d) - .45 * smooth(.45, .1, d) * smooth(.2, .8, d + .2)).lerp(soilC, smooth(-.4, .3, inside)).multiplyScalar(.75 + .5 * fbm(x * .9, z * .9, 3)); col.set([cc.r, cc.g, cc.b], i * 3)
  }
  land.setAttribute('color', new THREE.BufferAttribute(col, 3)); land.computeVertexNormals(); const landM = matte({vertexColors: true, map: tileNoise([70, 70], 7, 165, 255)}), ground = mesh(land, landM); ground.castShadow = false; scene.add(ground); await rest()

  // the crop in rows, and grass around the field
  const time = {value: 0}, un = {uTime: time, uGrow: {value: 0}, uRipe: {value: 0}, uDry: {value: 0}, uLost: {value: 0}}, gun = {uTime: time, uGrow: {value: .1}, uRipe: {value: 0}, uDry: {value: .3}, uLost: {value: 0}}, list = [], tufts = [], step = small ? .42 : .32
  for (let x = -HX + .4; x < HX; x += .66) for (let z = Z0 + .3; z < Z1; z += step) { const a = x + (rnd() - .5) * .1; list.push({x: a, z: z + (rnd() - .5) * .16, y: height(a, z) - .02, s: .95 + rnd() * .2, h: .95 + .2 * fbm(x * .2, z * .2, 2)}) }
  const crop = plants(blades(small ? 6 : 8, 2, .026, .24), plantMaterial(un), list); scene.add(crop)
  for (let k = 0; k < 14000 && tufts.length < (small ? 2200 : 4800); k++) { const x = (rnd() - .5) * 78, z = mix(-30, 25, rnd()); if (Math.max(Math.abs(x) - HX, Z0 - z, z - Z1) < .4 || Math.abs(x - track(z)) < 1.4) continue; tufts.push({x, z, y: height(x, z) - .03, s: .35 + rnd() * .5}) }
  scene.add(plants(blades(7, 2, .02, .5), plantMaterial(gun), tufts))
  // plants that are lost together stand together: neighbours share the same noise
  const order = list.map((q, i) => [fbm(q.x * .09 + 5, q.z * .09 + 2, 3) + rnd() * .04, i]).sort((a, b) => a[0] - b[0]).map(q => q[1]); await rest()

  // a few broad trees, hedges and trees far away
  const [, leafs, wood, cards2mesh, , tree] = crowns(mesh)
  for (const [x, z, s] of [[-27, -20, 1.7], [-34, -9, 1.5], [36, -30, 1.8], [-14, -36, 1.6], [5, -44, 1.7]]) tree(x, z, s, small ? 80 : 130, height(x, z) - .7 * s)
  for (let k = 0, done = 0; k < 400 && done < (small ? 30 : 55); k++) { const x = (rnd() - .5) * 260, z = -62 - rnd() * 130; if (fbm(x * .03 + 8, z * .05, 2) < .47 || Math.abs(x - track(z)) < 5) continue; const s = 1.2 + rnd() * .8; tree(x, z, s, 16, height(x, z) - .9 * s); done++ }
  const bark = planks([128, 116, 100], 7); scene.add(cards2mesh(leafs, leafCard), mesh(mergeGeometries(wood), matte({map: bark}))); await rest()

  // a plain small shed, and the rain gauge
  const wall = matte({map: planks([150, 142, 128], 12)}), roof = matte({color: 0x6d7478}), dark = matte({color: 0x2a2724}), post = matte({map: planks([140, 126, 104], 2)}), shed = new THREE.Group(), box = (w, h, d, m, x, y, z) => { const o = mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z); shed.add(o); return o }
  box(3.6, 2.2, 2.6, wall, 0, 1.1, 0); box(4.1, .1, 3.2, roof, 0, 2.45, 0).rotation.x = .13; box(1, 1.75, .06, dark, -.7, .9, 1.31); box(.7, .6, .06, dark, .95, 1.35, 1.31); shed.position.set(19, height(19, -24.5), -24.5); shed.rotation.y = -.35; scene.add(shed)
  const gauge = new THREE.Group(), steel = matte({color: 0xaeb3b3, side: THREE.DoubleSide}), fill = mesh(new THREE.CylinderGeometry(.3, .3, 1, 20).translate(0, .5, 0), matte({color: 0x2f78b7}), 0, 1.02, 0)
  gauge.add(mesh(new THREE.BoxGeometry(.16, 1, .16), post, 0, .5, 0), mesh(new THREE.CylinderGeometry(.36, .36, 1.5, 26, 1, true), new THREE.MeshLambertMaterial({color: 0xffffff, transparent: true, opacity: .28, side: THREE.DoubleSide, depthWrite: false}), 0, 1.77, 0), mesh(new THREE.CylinderGeometry(.47, .38, .24, 26, 1, true), steel, 0, 2.6, 0), mesh(new THREE.CylinderGeometry(.4, .4, .07, 26), steel, 0, 1, 0), fill)
  const gx = innerWidth < innerHeight ? 5.2 : 11.6; gauge.position.set(gx, height(gx, 11.5), 11.5); scene.add(gauge); await rest()

  // rain, moved on the graphics chip
  const RN = small ? 1500 : 3200, rp = new Float32Array(RN * 6), re = new Float32Array(RN * 2); for (let k = 0; k < RN; k++) { const x = (rnd() - .5) * 80, y = rnd() * 30, z = mix(-40, 26, rnd()); rp.set([x, y, z, x, y, z], k * 6); re[k * 2 + 1] = 1 }
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rg.setAttribute('e', new THREE.BufferAttribute(re, 1))
  const rain = new THREE.LineSegments(rg, new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: time}, vertexShader: 'uniform float t;attribute float e;varying float a;void main(){vec3 p=position;p.y=mod(p.y-t*(17.+mod(position.x*7.,5.)),30.)+e*.7;p.x+=e*.07;a=e;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(.86,.91,.95,.36*(1.-a*.7));}'})); rain.frustumCulled = false; scene.add(rain)

  // ---------- driven by the story ----------
  const now = {rain: .5, loss: 0, part: 0}, look = {wet: .5, fall: 0, grow: 0, ripe: 0, lost: 0}; let alive = true, last = performance.now(), slow = 0
  function apply(e) {
    const g = {wet: now.rain, fall: smooth(0, .06, now.part) * smooth(.45, .34, now.part) * now.rain, grow: smooth(.05, .5, now.part), ripe: smooth(.5, .75, now.part), lost: smooth(.4, .68, now.part)}; for (const k in look) look[k] += (g[k] - look[k]) * e
    skyU.k.value = clamp(look.fall * 1.1); scene.fog.color.copy(fogs[0]).lerp(fogs[1], skyU.k.value); sun.intensity = 3.7 - 2.2 * skyU.k.value; hemi.intensity = 1.35 + .6 * skyU.k.value; rain.visible = look.fall > .03; rg.setDrawRange(0, Math.floor(RN * clamp(look.fall)) * 2)
    un.uGrow.value = look.grow; un.uRipe.value = look.ripe; un.uLost.value = look.lost; un.uDry.value = .8 * (1 - clamp(look.wet / .35)); gun.uDry.value = .15 + .7 * (1 - clamp(look.wet / .5)); landM.color.setScalar(1.15 - .3 * look.wet); fill.scale.y = .02 + 1.4 * now.rain * smooth(.02, .4, now.part)
  }
  const aim = V(0, 1.8, -14), eye = V()
  function draw() { const tall = innerWidth < innerHeight; eye.set(tall ? 3 : 4, tall ? 9.5 : 7.6, tall ? 33 : 30); if (!still) eye.x += 1.6 * Math.sin(time.value * .09); cam.position.copy(eye); cam.lookAt(aim); sky.position.copy(eye); R.render(scene, cam) }
  function size() { const w = el.clientWidth, h = el.clientHeight; cam.aspect = w / h; cam.fov = w < h ? 50 : 34; cam.setViewOffset(w, h, 0, h * (w < h ? .23 : .13), w, h); R.setSize(w, h, false); if (still) draw() }
  addEventListener('resize', size); size(); apply(1); rain.visible = true; await R.compileAsync(scene, cam)
  function frame(t) {
    if (!alive) return; const real = Math.min(.5, (t - last) / 1000); last = t; time.value += Math.min(.05, real); apply(1 - Math.exp(-real * 7)); draw()
    if (real < .4) { slow = real > .025 ? slow + 1 : Math.max(0, slow - 1); if (slow > 12 && ratio > .7) { ratio = Math.max(.7, ratio * .87); R.setPixelRatio(ratio); size(); slow = 0 } }
    requestAnimationFrame(frame)
  }
  if (still) { apply(1); draw() } else requestAnimationFrame(t => { last = t; frame(t) })
  let marked = -1
  return {
    /** part = how far the year has gone, from 0 to 1 */
    year(rain, loss, part) { now.rain = rain; now.part = part; if (loss !== marked) { marked = loss; const a = crop.geometry.attributes.aLost, k = Math.round(loss * order.length); order.forEach((i, r) => { a.array[i] = r < k ? 1 : 0 }); a.needsUpdate = true } if (still) { apply(1); draw() } },
    dispose() { alive = false; removeEventListener('resize', size); R.dispose() }, info: () => ({triangles: R.info.render.triangles, calls: R.info.render.calls}),
  }
}
