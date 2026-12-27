// Grain seen from close by. A few tufts of whole plants, with stalks, leaves, ears and beards, are built once and photographed; the field is thousands of these pictures, the nearest first, swaying in the wind
import * as THREE from 'three'
import {mix, rnd, smooth, V} from '../engine.js'
import {develop, snap} from './trees.js'
const TUFTS = 5, W = .62, H = 1.36   // half the width and the height of a tuft in the picture
function tuft(sun) {
  const p = [], c = [], n = [], ix = [], col = new THREE.Color(), light = sun.clone().setY(.35).normalize()
  // a ribbon along points, as wide as w says, facing the eye
  const strip = (pts, w, hue, sat, lum, nx = 0) => pts.forEach((q, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1, k = w(i / (pts.length - 1)), o = p.length / 3
    for (const s of [-1, 1]) { p.push(q.x - dy / l * k * s, q.y + dx / l * k * s, q.z); const z = V(nx + s * .55, .35, 1).normalize(); n.push(z.x, z.y, z.z); col.setHSL(hue, sat, lum(q.y)); c.push(col.r, col.g, col.b) } if (i) ix.push(o - 2, o, o - 1, o - 1, o, o + 1) })
  const stalks = []; for (let k = 0; k < 24; k++) stalks.push([(rnd() - .5) * 2 * W * .74, (rnd() - .5) * .5]); stalks.sort((a, b) => a[1] - b[1])
  for (const [x0, z0] of stalks) {
    const tall = .84 + rnd() * .2, lean = (rnd() - .5) * .2, nod = (rnd() < .5 ? -1 : 1) * (.05 + rnd() * .13), tone = rnd() * .035 - .012, deep = mix(.4, 1, (z0 + .25) * 2), at = t => V(x0 + lean * t * t * tall, tall * t, z0), shade = y => deep * mix(.06, .5, smooth(.05, .95, y))
    strip([0, .25, .5, .75, 1].map(at), t => mix(.0062, .0036, t), .115 + tone, .55, shade)
    for (let k = 0, m = 2 + (rnd() < .5); k < m; k++) { const t0 = .2 + .24 * k + rnd() * .1, a = at(t0), side = rnd() < .5 ? -1 : 1, l = .22 + rnd() * .2, up = .16 + rnd() * .16   // leaves: up, over and hanging
      strip([0, .2, .4, .6, .8, 1].map(t => V(a.x + side * l * t, a.y + up * Math.sin(t * 2.5) - .12 * t * t, z0 + .01)), t => .0115 * Math.sin(Math.PI * (.12 + .88 * t)) + .0008, .125 + tone, .5, y => shade(y) * 1.05, side * .4) }
    // the ear: grains in pairs along a bent axis, each with a beard
    const top = at(1), dir = V(lean * .8, 1, 0).normalize(), N = 9, q = top.clone()
    for (let k = 0; k < N; k++) { const f = k / N; dir.x += nod * .2; dir.normalize(); q.addScaledVector(dir, .0155); const across = V(-dir.y, dir.x, 0)
      for (const s of [-1, 1, 0]) { const g = q.clone().addScaledVector(across, s * .0098).add(V(0, 0, s ? .004 : .012)), d = dir.clone().addScaledVector(across, s * .42).normalize(), size = .0145 * (1 - .35 * f), lum = () => deep * (s ? .47 : .56) * (.86 + .28 * rnd())
        strip([0, .3, .65, 1].map(t => g.clone().addScaledVector(d, size * 1.7 * t)), t => size * .46 * Math.sin(Math.PI * (.14 + .82 * t)), .105 + tone, .62, lum, s * .8)
        if (s) strip([g.clone().addScaledVector(d, size), g.clone().addScaledVector(d, .06 + rnd() * .03).addScaledVector(dir, .035)], t => .0011 * (1 - .6 * t), .12 + tone, .58, () => deep * .6) } }
  }
  const g = new THREE.BufferGeometry(); for (const [k, a] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, 3)); g.setIndex(ix); g.userData.light = light; return g
}
/** The field of grain. inside(x, z) says where it grows, path the way of the eye: [from, to]. */
export async function grain(R, sun, cell, {rest, box, inside, height, path, tint, time}) {
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-W, W, H, 0, -3, 3), lamp = new THREE.DirectionalLight(0xffe0a8, 2.5), t = new THREE.WebGLRenderTarget(TUFTS * cell, cell, {samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 2})
  lamp.position.set(-.5, .8, .75); scene.add(lamp, new THREE.HemisphereLight(0xfff0d0, 0x8a6a30, 2)); t.scissorTest = true
  const m = new THREE.MeshLambertMaterial({vertexColors: true, side: THREE.DoubleSide}); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal),nonPerturbedNormal=normal;').replace('#include <opaque_fragment>', 'outgoingLight=sqrt(outgoingLight*.5);\n#include <opaque_fragment>') }
  const a0 = R.getClearAlpha(), tone = R.toneMapping; R.toneMapping = THREE.NoToneMapping; R.setClearAlpha(0)
  for (let k = 0; k < TUFTS; k++) { const o = new THREE.Mesh(tuft(sun), m); scene.add(o); t.viewport.set(k * cell, 0, cell, cell); t.scissor.copy(t.viewport); snap(R, t, scene, cam); scene.remove(o); o.geometry.dispose(); await rest((k + 1) / (TUFTS + 1)) }
  develop(R, t, cam); R.toneMapping = tone; R.setClearAlpha(a0); m.dispose()
  // nearest to the way of the eye first, so that what is hidden is never drawn; the farther, the fewer and the wider
  const [A, B] = path, dx = B[0] - A[0], dz = B[1] - A[1], l2 = dx * dx + dz * dz, list = [], from = (x, z) => { const k = Math.min(1, Math.max(0, ((x - A[0]) * dx + (z - A[1]) * dz) / l2)); return Math.hypot(x - A[0] - k * dx, z - A[1] - k * dz) }
  const step = .52; for (let x = box[0]; x < box[2]; x += step) for (let z = box[1]; z < box[3]; z += step) { const X = x + (rnd() - .5) * step, Z = z + (rnd() - .5) * step; if (!inside(X, Z)) continue; const d = from(X, Z), keep = Math.min(1, (7 / Math.max(d, 1)) ** 1.5); if (rnd() < keep) list.push([X, Z, d, Math.min(1.9, 1 / Math.sqrt(Math.max(keep, .25)))]) }
  list.sort((a, b) => a[2] - b[2])
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3])
  g.setAttribute('at', new THREE.InstancedBufferAttribute(Float32Array.from(list.flatMap(([x, z]) => [x, height(x, z) - .02, z, .92 + rnd() * .2])), 4)); g.setAttribute('kind', new THREE.InstancedBufferAttribute(Float32Array.from(list.flatMap(q => [Math.floor(rnd() * TUFTS), rnd() < .5 ? -1 : 1, q[3], rnd() * .999 + (q[2] > 5 ? 2 : 0)])), 4)); g.instanceCount = list.length
  const f = new THREE.MeshLambertMaterial({forceSinglePass: true, alphaToCoverage: true, side: THREE.DoubleSide}); f.onBeforeCompile = s => {
    Object.assign(s.uniforms, {tufts: {value: t.texture}, tint, wind: time, sun: {value: sun}}); s.vertexShader = 'uniform float wind;uniform vec3 sun;attribute vec4 at,kind;varying vec3 uvh;varying float vBack;\n' + s.vertexShader.replace('#include <project_vertex>', `
      float far=step(1.5,kind.w),own=kind.w-2.*far,py=mix(far*.46,1.,position.y);vec3 eye=cameraPosition-at.xyz;vec2 fl=normalize(eye.xz);vec3 rt=vec3(fl.y,0.,-fl.x);float y=py*${H}*at.w,b=y*y;
      float gust=sin(at.x*.16+at.z*.1-wind*1.5)*.5+.5,wv=(gust*gust*.2+sin(wind*2.6+at.x*1.1+at.z*.7+own*3.)*.03)*b;
      vec3 pos=at.xyz+rt*position.x*${W}*kind.z*at.w+vec3(wv,y-wv*.35,wv*.5);uvh=vec3((kind.x+.5+position.x*kind.y*.492)/${TUFTS}.,py,(.55+.75*own)*(.85+.45*gust));
      vec4 mvPosition=viewMatrix*vec4(pos,1.);gl_Position=projectionMatrix*mvPosition;vBack=pow(max(dot(normalize(pos-cameraPosition),normalize(sun)),0.),3.);`)
    s.fragmentShader = 'uniform sampler2D tufts;uniform vec3 tint,sun;varying vec3 uvh;varying float vBack;\n' + s.fragmentShader.replace(/#include <lights_fragment_\w+>/g, '').replace('#include <map_fragment>', 'vec4 q=texture2D(tufts,uvh.xy);if(q.a<.25)discard;q.rgb/=q.a;diffuseColor.a=smoothstep(.3,.75,q.a);')
      .replace('#include <opaque_fragment>', 'float low=smoothstep(.0,.72,uvh.y);outgoingLight=q.rgb*q.rgb*2.*tint*uvh.z*mix(.02,.56,pow(low,2.6))*vec3(1.16,.9,.5)*(1.+vBack*.7*low);\n#include <opaque_fragment>') }
  const o = new THREE.Mesh(g, f); o.frustumCulled = false; o.renderOrder = -1;   // first, so that the land behind it is not painted
  o.userData.count = list.length; o.userData.drop = () => t.dispose(); return o
}
