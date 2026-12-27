// The land of the example on the test page: a river valley of many fields that belongs to no country, and twelve fields on a hillside. Everything is made in code. Built into dist/land.js, which bench.html loads when the example is opened.
import * as THREE from 'three'
import {blades, canvas, crowns, fbm, leafCard, matte, mix, plantMaterial, rnd, skyTexture, smooth, tileNoise, V} from '../engine.js'
import {grain as grainField} from './grain.js'
import {photograph, wood} from './trees.js'
// the field of ripe grain that is seen from close by, and the way of the eye over it
const NEAR = [[168, -6], [282, 4], [276, 104], [164, 98]], WAY = [[246, 82], [238, 75]]
const inNear = (x, z) => NEAR.every(([a, b], i) => { const [c, d] = NEAR[(i + 1) % 4]; return (c - a) * (z - b) - (d - b) * (x - a) > 0 })

const SUN = V(-.72, .36, -.6).normalize(), HAZE = [193, 203, 208], GLOW = [255, 214, 158]   // low sun, ahead and to the left; the haze is bluish away from it and warm towards it
const css = c => c.map(v => (v / 255).toFixed(3)).join()
// Haze for every built-in material here, with shadows of clouds that cross the land. Fog's two numbers carry other things: fogNear is the time, fogFar the thickness of the haze
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor;varying float vFogDepth;uniform float fogNear;uniform float fogFar;
float hz(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hz(i),hz(i+vec2(1,0)),f.x),mix(hz(i+vec2(0,1)),hz(i+vec2(1,1)),f.x),f.y);}
#endif`
THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG
{vec3 toEye=normalize(vViewPosition),at=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;
vec2 q=at.xz*.0052+vec2(fogNear*.021,fogNear*.008);gl_FragColor.rgb*=mix(1.,.68,smoothstep(.5,.72,nz(q)*.68+nz(q*2.7)*.32));
float sunny=pow(max(dot(-toEye,directionalLights[0].direction),0.),5.),f=1.-exp(-pow(vFogDepth*fogFar,1.35));f*=mix(1.,.72,smoothstep(20.,160.,at.y));
gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(fogColor,vec3(${css(GLOW)}),sunny*.85),f);}
#endif`

// ---------- the shape of the land ----------
const river = z => 74 * Math.sin(z * .0074 + .7) + 24 * Math.sin(z * .021 + 2), riverD = (x, z) => Math.abs(x - river(z)) / Math.hypot(1, .55 * Math.cos(z * .0074 + .7) + .5 * Math.cos(z * .021 + 2))
// Where the building stands after each step, from times measured on a desktop computer
const M0 = .08, M1 = .13, M2 = .2, M3 = .29, M4 = .32, M5 = .35, M6 = .4, M7 = .62, M8 = .82
const GX = 215, GZ = -60, COLS = 6, FW = 13.4, GAP = 1.8, X0 = GX - (COLS * (FW + GAP) - GAP) / 2
function rolling(x, z) {
  const d = riverD(x, z), r = Math.hypot(x, z + 100)
  return smooth(16, 270, d) * Math.max(0, 84 * fbm(x * .0046 + 3, z * .0046 + 8, 3) - 20) + 1.2 * fbm(x * .03, z * .03, 2) + smooth(520, 1700, r) * 330 * fbm(x * .0016 + 9.3, z * .0016 + 4.1, 4) - 3.4 * (1 - smooth(5, 21, d))
}
const G0 = 17
/** Builds the land on a canvas. What `on` holds may be changed later: on.place(k, x, y) is called for each of the twelve fields with where its middle stands on the screen, in parts of the canvas. */
export async function create(el, on = {}) {
  // Tells the page how far the building is, as a share of its usual time, and lets the browser breathe
  const part = v => { on.part = v; on.progress?.(v) }
  const {pose} = on
  const rest = v => { if (v) part(v); return new Promise(r => setTimeout(r, 0)) }, small = Math.min(innerWidth, innerHeight) < 600, tall = innerWidth < 1.7 * (innerHeight - 190), FD = tall ? 34 : 17, DEEP = 2 * FD + GAP
  const fieldAt = k => [X0 + (k % COLS) * (FW + GAP), GZ - DEEP / 2 + (k < COLS ? 0 : FD + GAP)]   // left and far edge; the first six years lie behind, the last six in front
  const height = (x, z) => { const q = Math.max(Math.abs(x - GX) - 48, Math.abs(z - GZ) - DEEP / 2 - 3); return q > 70 ? rolling(x, z) : mix(rolling(x, z), G0 + (GZ - z) * .2 + .8 * fbm(x * .03, z * .03, 2), 1 - smooth(0, 70, q)) }
  const R = new THREE.WebGLRenderer({canvas: el, antialias: true, powerPreference: 'high-performance'}); const FINE = Math.min(devicePixelRatio, 1.5); let ratio = pose ? FINE : Math.min(FINE, Math.sqrt(7e5 / Math.max(1, el.clientWidth * el.clientHeight))); R.setPixelRatio(ratio)
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.3
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 1, 4200), cc = new THREE.Color(), dummy = new THREE.Object3D()
  const mesh = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o }
  scene.fog = new THREE.Fog(new THREE.Color().setRGB(...HAZE.map(v => v / 255), THREE.SRGBColorSpace), 0, 1 / 780)
  const sun = new THREE.DirectionalLight(0xffdca8, 4.6), mid = V(110, 0, -90); sun.position.copy(mid).addScaledVector(SUN, 600); sun.target.position.copy(mid); sun.castShadow = true; sun.shadow.mapSize.setScalar(small ? 2048 : 4096); Object.assign(sun.shadow.camera, {left: -330, right: 330, top: 210, bottom: -210, near: 50, far: 1200}); sun.shadow.bias = -.0006; sun.shadow.normalBias = .35
  scene.add(sun, sun.target, new THREE.HemisphereLight(0xb9cfe8, 0x6e6a40, 1.35))

  // sky: painted clouds over a warm horizon; written in screen colours, so that it meets the haze
  const skyMap = skyTexture(.46, [84, 128, 178], HAZE, [255, 246, 230], [168, 172, 188]); skyMap.colorSpace = THREE.NoColorSpace; await rest(M0)
  const glow = `vec3 warm(vec3 c,vec3 n){float s=max(dot(n,vec3(${SUN.toArray().map(v => v.toFixed(4))})),0.);c=mix(c,vec3(${css(GLOW)}),pow(s,5.)*.85*(1.-smoothstep(.0,.75,n.y)));return c+vec3(1.,.86,.6)*(pow(s,60.)*.35+pow(s,900.)*.8);}`
  const sky = new THREE.Mesh(new THREE.SphereGeometry(2000, 32, 20), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: {a: {value: skyMap}, tint: {value: V(1, 1, 1)}}, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform sampler2D a;uniform vec3 tint;varying vec3 d;${glow}void main(){vec3 n=normalize(d);gl_FragColor=vec4(warm(texture2D(a,vec2(atan(n.z,n.x)*.15915494+.5,asin(clamp(n.y,0.02,1.))*.31830989+.5)).rgb,n)*tint,1.);}`})); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky)

  // ---------- the patchwork, drawn once as a picture from above ----------
  const HALF = 720, OX = 60, OZ = -130, bushes = [], woods = []
  const inGame = (x, z, m) => Math.abs(x - GX) < 48 + m && Math.abs(z - GZ) < DEEP / 2 + m
  // the same fields in a second picture: which way the rows of each run (red, green) and where there are any (blue)
  const ways = document.createElement('canvas'); ways.width = ways.height = 2048; const wd = ways.getContext('2d'); { const u = 2048 / (2 * HALF); wd.setTransform(u, 0, 0, u, (HALF - OX) * u, (HALF - OZ) * u) }
  const ground = canvas(small ? 2048 : 4096, small ? 2048 : 4096, (g, w) => {
    const u = w / (2 * HALF); g.setTransform(u, 0, 0, u, (HALF - OX) * u, (HALF - OZ) * u)
    const fields = [], len = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), on = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)]
    const split = ([a, b, c, d]) => {   // cut across the longer side, a little askew, until a field is small enough
      const l = (len(a, b) + len(c, d)) / 2, m = (len(b, c) + len(d, a)) / 2; if (l * m < 2600 + 9000 * rnd() ** 2) return fields.push([a, b, c, d]); const t = .34 + .32 * rnd(), s = t + (rnd() - .5) * .16
      if (l > m * (.8 + .5 * rnd())) { const p = on(a, b, t), q = on(d, c, s); split([a, p, q, d]); split([p, b, c, q]) } else { const p = on(b, c, t), q = on(a, d, s); split([a, b, p, q]); split([q, p, c, d]) }
    }
    split([[-1100, -700], [900, -1150], [1250, 700], [-800, 1050]])
    const pattern = (n, f) => { const c = document.createElement('canvas'); c.width = n; c.height = 4; f(c.getContext('2d')); return g.createPattern(c, 'repeat') }
    const rows = pattern(16, q => { q.fillStyle = '#1d1604'; q.fillRect(0, 0, 7, 4) }), lanes = pattern(64, q => { q.fillStyle = '#3a2a14'; q.fillRect(0, 0, 2, 4); q.fillRect(6, 0, 2, 4) })
    const area = f => { g.beginPath(); f.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath() }
    const tones = ['#5d7430', '#6c7f34', '#4b6429', '#84893f', '#c19a45', '#b58a3a', '#cdab5c', '#a88a4a', '#76593a', '#665038', '#9d9354', '#556b33']
    for (const f of fields) {
      const cx = (f[0][0] + f[2][0]) / 2, cz = (f[0][1] + f[2][1]) / 2, k = Math.floor(rnd() * tones.length), a = Math.atan2(f[1][1] - f[0][1], f[1][0] - f[0][0]) + (rnd() < .4 ? Math.PI / 2 : 0), kind = rnd(), wood = kind < .08 && riverD(cx, cz) > 50 && Math.hypot(cx - GX, cz - GZ) > 130, orchard = !wood && kind < .15
      if (!wood) { wd.beginPath(); f.forEach((p, i) => i ? wd.lineTo(...p) : wd.moveTo(...p)); wd.closePath(); wd.fillStyle = `rgb(${Math.round(127.5 + 127.5 * Math.cos(a))},${Math.round(127.5 + 127.5 * Math.sin(a))},${orchard ? 60 : 255})`; wd.fill() }
      area(f); g.fillStyle = wood ? '#3c4a22' : orchard ? '#6f7c3a' : tones[k]; g.fill()
      if (!wood) { g.save(); g.clip(); for (const [p, s, o] of [[rows, .11 + .05 * rnd(), k > 7 ? .2 : .13], [lanes, .3, .3]]) { p.setTransform(new DOMMatrix().rotate(a * 57.3 + 90).scale(s)); g.globalAlpha = o; g.fillStyle = p; g.fill() } g.restore() }
      const inside = (s, t) => { const p = on(f[0], f[1], s), q = on(f[3], f[2], s); return on(p, q, t) }, near = Math.hypot(cx - 110, cz + 110) < 640
      if (wood && near) for (let i = 0; i < 90; i++) woods.push([...inside(.04 + .92 * rnd(), .04 + .92 * rnd()), 1.5 + rnd() * 1.1])
      if (orchard && near) { const nx = Math.round(len(f[0], f[1]) / 7.5), nz = Math.round(len(f[1], f[2]) / 7.5); for (let i = 1; i < nx; i++) for (let j = 1; j < nz; j++) woods.push([...inside(i / nx, j / nz), .72 + rnd() * .16]) }
    }
    g.lineJoin = 'round'
    for (const f of fields) for (let e = 0; e < 4; e++) {
      const a = f[e], b = f[(e + 1) % 4], l = len(a, b), h = rnd(); wd.strokeStyle = '#7f7f00'; wd.lineWidth = 3.4; wd.beginPath(); wd.moveTo(...a); wd.lineTo(...b); wd.stroke(); g.beginPath(); g.moveTo(...a); g.lineTo(...b)
      g.strokeStyle = '#66713a'; g.lineWidth = 2.4; g.stroke(); if (h > .8) { g.strokeStyle = '#a58c66'; g.lineWidth = 1.6; g.stroke() }
      if (h < .42 && Math.hypot((a[0] + b[0]) / 2 - 110, (a[1] + b[1]) / 2 + 110) < 560) for (let s = 1; s < l; s += 2.7) { const p = on(a, b, s / l), j = () => (rnd() - .5) * 1.3; bushes.push([p[0] + j(), p[1] + j(), .75 + rnd() * .55]); if (rnd() < .06) woods.push([p[0] + j(), p[1] + j(), 1.3 + rnd() * 1.1]) }
    }
    for (const [f, l] of [[river, 40], [z => river(z) + 52 + 9 * Math.sin(z * .017), 7]]) { wd.lineWidth = l; wd.beginPath(); for (let z = -900; z <= 900; z += 6) wd.lineTo(f(z), z); wd.stroke() }
    const along = (f, a, b) => { g.beginPath(); for (let z = a; z <= b; z += 6) g.lineTo(f(z), z) }
    along(river, -900, 900); for (const [c, l] of [['#5a6a31', 40], ['#4d5c2c', 27], ['#8d7f5b', 21]]) { g.strokeStyle = c; g.lineWidth = l; g.stroke() }
    along(z => river(z) + 52 + 9 * Math.sin(z * .017), -900, 900); g.strokeStyle = '#6d7539'; g.lineWidth = 7; g.stroke(); g.strokeStyle = '#b39c78'; g.lineWidth = 3.4; g.stroke()   // the track beside the river
    // the hillside with the twelve fields
    g.fillStyle = '#6a7838'; g.beginPath(); g.roundRect(GX - 54, GZ - DEEP / 2 - 8, 108, DEEP + 16, 7); g.fill(); g.strokeStyle = '#a58c66'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(GX - 300, GZ + DEEP / 2 + 30); g.quadraticCurveTo(GX - 90, GZ + DEEP / 2 + 3, GX, GZ + DEEP / 2 + 5); g.lineTo(GX + 330, GZ + DEEP / 2 + 26); g.stroke()
    g.fillStyle = '#c49a42'; area(NEAR); g.fill(); g.strokeStyle = '#66713a'; g.lineWidth = 2.4; g.stroke(); wd.fillStyle = 'rgb(208,28,255)'; wd.beginPath(); NEAR.forEach((p, i) => i ? wd.lineTo(...p) : wd.moveTo(...p)); wd.closePath(); wd.fill()
    wd.fillStyle = '#7f7f00'; wd.fillRect(GX - 54, GZ - DEEP / 2 - 8, 108, DEEP + 16); wd.beginPath(); wd.moveTo(GX - 300, GZ + DEEP / 2 + 30); wd.quadraticCurveTo(GX - 90, GZ + DEEP / 2 + 3, GX, GZ + DEEP / 2 + 5); wd.lineTo(GX + 330, GZ + DEEP / 2 + 26); wd.stroke()
    for (let k = 0; k < 12; k++) { const [x, z] = fieldAt(k); g.fillStyle = '#5a4a2b'; g.fillRect(x, z, FW, FD) }
  }); ground.wrapS = ground.wrapT = THREE.MirroredRepeatWrapping; await rest(M1)

  // ---------- the surface ----------
  const n = small ? 180 : 250, land = new THREE.PlaneGeometry(2, 2, n, n).rotateX(-Math.PI / 2), p = land.attributes.position, uv = land.attributes.uv, wide = t => Math.sign(t) * (460 * Math.abs(t) + 2100 * Math.abs(t) ** 5)
  for (let i = 0; i < p.count; i++) { const x = wide(p.getX(i)) + 110, z = wide(p.getZ(i)) - 100; p.setXYZ(i, x, height(x, z), z); uv.setXY(i, (x - OX) / (2 * HALF) + .5, .5 - (z - OZ) / (2 * HALF)); if (i % 9000 === 0) await rest() }
  land.computeVertexNormals()
  const landM = matte({map: ground}), grain = tileNoise([1, 1], 7, 96, 255); landM.onBeforeCompile = s => {
    s.uniforms.grain = {value: grain}; const way = new THREE.CanvasTexture(ways); way.minFilter = way.magFilter = THREE.NearestFilter; way.generateMipmaps = false; s.uniforms.way = {value: way}; s.vertexShader = 'varying vec3 vAt;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt=position;')
    // close by the ground is grainy, far away the fields are uneven; steep far slopes turn to dark woods
    s.fragmentShader = 'uniform sampler2D grain,way;varying vec3 vAt;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nfloat g1=texture2D(grain,vAt.xz*.11).r,g2=texture2D(grain,vAt.zx*.013).r,g3=texture2D(grain,vAt.xz*.0031).r;diffuseColor.rgb*=(.62+.5*g1)*(.7+.55*g2);vec3 wy=texture2D(way,vMapUv).rgb;vec2 al=wy.rg*2.-1.;float ac=dot(vAt.xz,vec2(-al.y,al.x)),wob=texture2D(grain,vAt.xz*.31).r-.66,px=length(fwidth(vAt.xz)),fine=wy.b*(1.-smoothstep(.25,.95,px));fine*=step(max(abs(vMapUv.x-.5),abs(vMapUv.y-.5)),.5);float row=sin(ac*3.7+wob*2.2);diffuseColor.rgb*=1.+fine*(.3*row+.55*wob);diffuseColor.rgb+=fine*max(row,0.)*vec3(.028,.024,.004);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.045,.075,.028)*(.6+g1),smoothstep(.0,.1,g3*.45+vAt.y*.0042-.62)*.9);')
  }
  // the graphics chip translates its programs beside the rest of the work
  const ahead = () => { R.compileAsync(scene, cam).catch(() => {}) }
  const surface = mesh(land, landM); scene.add(surface); ahead(); await rest(M2)

  // the river: sky in it, and the sun on its ripples
  const time = {value: 0}, wp = [], wi = []; for (let z = -1400, i = 0; z <= 900; z += 8, i++) { wp.push(river(z) - 17, -1.5, z, river(z) + 17, -1.5, z); if (i) wi.push(2 * i - 2, 2 * i, 2 * i - 1, 2 * i - 1, 2 * i, 2 * i + 1) }
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wp, 3)); wg.setIndex(wi); wg.setAttribute('side', new THREE.Float32BufferAttribute(wp.filter((_, i) => i % 3 === 0).map((_, i) => i % 2 * 2 - 1), 1))
  const water = new THREE.Mesh(wg, new THREE.ShaderMaterial({side: THREE.DoubleSide, uniforms: {t: time, grain: {value: grain}, a: {value: skyMap}, tint: sky.material.uniforms.tint}, vertexShader: 'attribute float side;varying float e;varying vec3 w;void main(){w=position;e=side;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `uniform float t;uniform sampler2D grain,a;uniform vec3 tint;varying float e;varying vec3 w;${glow}
void main(){vec3 v=w-cameraPosition;float d=length(v);v/=d;vec2 r=vec2(texture2D(grain,w.xz*.043+vec2(t*.008,t*.02)).r,texture2D(grain,w.zx*.051+vec2(-t*.017,t*.006)).r)-.66,q=vec2(texture2D(grain,w.xz*.21+vec2(t*.03,0.)).r,texture2D(grain,w.zx*.19+vec2(0.,t*.035)).r)-.66;
vec3 n=normalize(vec3((r*.45+q*.6).x*.17,1.,(r*.45+q*.6).y*.17)),m=reflect(v,n);m.y=abs(m.y);float f=.2+.8*pow(1.-max(dot(-v,n),0.),2.),bank=smoothstep(.5,.98,abs(e)+(r.x+q.y*.5)*.9);
vec3 s=texture2D(a,vec2(atan(m.z,m.x)*.15915494+.5,asin(clamp(m.y,.03,1.))*.31830989+.5)).rgb,c=mix(vec3(.1,.23,.23),warm(s,m)*1.04*tint*tint,f);c=mix(c,vec3(.13,.2,.1),bank*.72);c+=vec3(1.,.84,.56)*pow(max(dot(m,vec3(${SUN.toArray().map(x => x.toFixed(4))})),0.),90.)*.9;
float sunny=pow(max(dot(v,vec3(${SUN.toArray().map(x => x.toFixed(4))})),0.),5.);gl_FragColor=vec4(mix(c,mix(vec3(${css(HAZE)}),vec3(${css(GLOW)}),sunny*.85),1.-exp(-pow(d/780.,1.35))),1.);}`})); scene.add(water)

  // ---------- trees, hedges, sheds ----------
  const first = []   // the trees that make the pictures; the limit cuts only the others
  for (let z = -640; z < 330; z += 3) for (const s of [-1, 1]) { if (fbm(z * .021 + s * 9, 3, 2) > .43) { first.push([river(z) + s * (18 + rnd() * 13), z, .9 + rnd() * 1.4]); if (rnd() < .5) bushes.unshift([river(z) + s * (15.5 + rnd() * 3), z, .8 + rnd() * .8]) } else if (rnd() < .4) bushes.unshift([river(z) + s * (15.5 + rnd() * 5), z, .5 + rnd() * .8]) }
  for (let k = 0; k < 46; k++) { const side = k % 2 ? 1 : -1, x = GX + side * (24 + rnd() * 62), z = GZ - DEEP / 2 - 14 - rnd() * 40; first.push([x, z, 1.1 + rnd() * .9]) }
  const set = (geo, mat, depth, list, shape, hue) => {
    const o = new THREE.InstancedMesh(geo, mat, list.length); list.forEach(([x, z, s], i) => { const [w, h] = shape(); dummy.position.set(x, height(x, z) - .1, z); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.set(s * w, s * h, s * w); dummy.updateMatrix(); o.setMatrixAt(i, dummy.matrix); if (hue) o.setColorAt(i, cc.setRGB(.8 + rnd() * .65, .85 + rnd() * .4, .7 + rnd() * .4)) })
    o.castShadow = o.receiveShadow = true; o.frustumCulled = false; if (depth) o.customDepthMaterial = depth; scene.add(o); return o
  }
  const ok = ([x, z], m) => riverD(x, z) > 15 && !inGame(x, z, m) && !inNear(x, z), trunk = new THREE.CylinderGeometry(.09, .19, 2.6, 5, 1, true).translate(0, 1.2, 0), bark = matte({color: 0x6d5b48}), stand = [...first, ...woods].filter(q => ok(q, 6) && !(Math.abs(q[0] - GX) < 70 && q[1] > GZ && q[1] < GZ + 90)).slice(0, small ? 1300 : 3000)
  // Photographed trees are seen; coarse ones cast the shadows, once, and then go. They are never painted themselves
  const shy = ({map, alphaTest, side}) => new THREE.MeshBasicMaterial({map, alphaTest, side, colorWrite: false, depthWrite: false, fog: false})
  const tint = {value: new THREE.Color(1, 1, 1)}, photo = await photograph(R, SUN, small ? 128 : 224, k => rest(M2 + (M3 - M2) * k)); await rest(M3)
  const low = bushes.filter(q => ok(q, 1)).slice(0, small ? 2200 : 4600), tone = () => rnd() ** 2 * .55 - .12, hidden = []
  scene.add(wood(photo, [...stand.map(([x, z, s], i) => [x, z, s, i % 7 === 3 ? 1 : i % 3 === 0 ? 2 : 0, tone()]), ...low.map(([x, z, s]) => [x, z, s * (1.2 + rnd() * 1.1), 3, tone()])], height, tint))
  { const [, leafs, , cards2mesh, , tree] = crowns(mesh); tree(0, 0, 1, 16, .3, 0); const m = cards2mesh(leafs, leafCard); hidden.push(set(m.geometry, shy(m.material), m.customDepthMaterial, stand, () => [1.15, 1.1]), set(trunk, shy(bark), null, stand, () => [1, 1])) }
  { const [, leafs, , cards2mesh, , tree] = crowns(mesh); tree(0, 0, 1, 6, -1.5, 0); const m = cards2mesh(leafs, leafCard); hidden.push(set(m.geometry, shy(m.material), m.customDepthMaterial, low, () => [.8, .62])) }
  ahead(); await rest(M4)
  const homes = []; for (const [hx, hz] of [[-70, 60], [150, 90], [60, -330], [-190, -150], [330, -210], [120, -160]]) for (let k = 0; k < 3; k++) { const x = hx + k * 13 + rnd() * 5, z = hz + (rnd() - .5) * 22; if (ok([x, z], 14)) homes.push([x, z, .9 + rnd() * .5]) }
  const roof = new THREE.CylinderGeometry(3.1, 3.1, 7.8, 3, 1).rotateX(-Math.PI / 2).scale(1, .55, 1).translate(0, 4.05, 0); set(new THREE.BoxGeometry(4.6, 3.4, 7), matte({color: 0xf0ddb8}), null, homes, () => [1, 1]).geometry.translate(0, 1.5, 0); seedless(homes, roof)
  function seedless(list, geo) { const a = scene.children.at(-1), o = new THREE.InstancedMesh(geo, matte({color: 0xa0664a}), list.length), m = new THREE.Matrix4(); list.forEach((_, i) => { a.getMatrixAt(i, m); o.setMatrixAt(i, m) }); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; scene.add(o) }

  // ---------- the twelve fields ----------
  const un = {uTime: time, uGrow: {value: .92}, uRipe: {value: 0}, uDry: {value: .12}, uLost: {value: 0}}, spots = [], step = small ? .62 : .5
  for (let k = 0; k < 12; k++) { const [x0, z0] = fieldAt(k); for (let x = x0 + .3; x < x0 + FW - .1; x += .62) for (let z = z0 + .3; z < z0 + FD - .1; z += step * FD / 17) spots.push([x + (rnd() - .5) * .1, z + (rnd() - .5) * .2, k]) }
  for (let i = spots.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [spots[i], spots[j]] = [spots[j], spots[i]] }   // in mixed order, so that fewer plants still cover every field
  const cropG = blades(tall ? 6 : 8, 2, tall ? .15 : .034, tall ? .75 : .5), lost = new THREE.InstancedBufferAttribute(new Float32Array(spots.length), 1), any = new THREE.InstancedBufferAttribute(Float32Array.from(spots, () => rnd()), 1); cropG.setAttribute('aLost', lost); cropG.setAttribute('aRnd', any)
  // a good harvest is golden, a lost one grey-brown and thin
  const cropM = plantMaterial(un), made = cropM.onBeforeCompile; cropM.onBeforeCompile = (s, r) => { made(s, r); s.vertexShader = s.vertexShader.replace('ripe=vec3(.62,.405,.095)', 'ripe=vec3(.86,.53,.075)').replace('full=vec3(.105,.255,.035)', 'full=vec3(.17,.36,.055)').replace('dead=vec3(.23,.135,.062)', 'dead=vec3(.23,.18,.125)').replace('vec2 w=instanceMatrix', 'transformed*=1.-step(aRnd,.45)*lost;vec2 w=instanceMatrix') }
  const crop = new THREE.InstancedMesh(cropG, cropM, spots.length); spots.forEach(([x, z], i) => { const s = 1.2 + rnd() * .35; dummy.position.set(x, height(x, z) - .03, z); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.setScalar(s); dummy.updateMatrix(); crop.setMatrixAt(i, dummy.matrix) }); crop.receiveShadow = true; crop.frustumCulled = false; scene.add(crop); ahead(); await rest(M5)

  const ripe = await grainField(R, SUN, small ? 384 : 768, {rest: k => rest(M5 + (M6 - M5) * k), box: [164, -6, 282, 104], inside: inNear, height, path: WAY, tint, time}); ripe.visible = false; scene.add(ripe); await rest(M6)

  // rain over a field: as high as the season was wet, falling on the graphics chip
  const rg = new THREE.BufferGeometry(), rains = new THREE.LineSegments(rg, new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: time, show: {value: 0}}, vertexShader: 'uniform float t;attribute vec3 e;varying float a;void main(){vec3 p=position;float h=e.y;float y=mod(e.z*h-t*9.,h);p.y+=y+e.x*.9;a=(1.-e.x*.8)*smoothstep(h,h*.6,y);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'uniform float show;varying float a;void main(){gl_FragColor=vec4(.88,.94,1.,a*.5*show);}'})); rains.frustumCulled = false; rains.visible = false; scene.add(rains)
  function water12(mm) { const at = [], e = []; mm.forEach((v, k) => { const [x0, z0] = fieldAt(k), h = v / 22; for (let i = 0; i < v * (small ? .7 : 1.1); i++) { const x = x0 + 1 + rnd() * (FW - 2), z = z0 + 1 + rnd() * (FD - 2), y = height(x, z), r = rnd(); at.push(x, y, z, x, y, z); e.push(0, h, r, 1, h, r) } }); rg.setAttribute('position', new THREE.Float32BufferAttribute(at, 3)); rg.setAttribute('e', new THREE.Float32BufferAttribute(e, 3)) }

  // a shower over the valley, for the film: threads of rain in front of the light
  const sg = new THREE.BufferGeometry(), storm = new THREE.LineSegments(sg, new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: time}, vertexShader: 'uniform float t;attribute vec3 e;varying float a;void main(){vec3 p=position;float y=mod(e.y*110.-t*46.,110.);p.y=y+e.x*4.2;p.x+=(p.y)*.1;a=(1.-e.x*.7)*e.z*smoothstep(110.,70.,y);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(1.,.95,.86,a*.34);}'})); storm.frustumCulled = false; storm.visible = false; scene.add(storm)
  { const at = [], e = []; for (let i = 0; i < (small ? 4500 : 9000); i++) { const z = 110 - 260 * rnd(), x = river(z) - 150 + 300 * rnd(), r = rnd(), thin = .35 + .65 * smooth(.3, .6, fbm(x * .012 + 5, z * .012, 2)); at.push(x, 0, z, x, 0, z); e.push(0, r, thin, 1, r, thin) } sg.setAttribute('position', new THREE.Float32BufferAttribute(at, 3)); sg.setAttribute('e', new THREE.Float32BufferAttribute(e, 3)) }

  // ---------- camera: a slow flight of two shots, then a glide to the hillside ----------
  const eye = V(), aim = V(), from = {eye: V(), aim: V(), fov: 40}, now = {eye: V(), aim: V(), fov: 40}
  // The film of the start page: five shots with a clean cut between them, each with its own light. It opens close over the ears (owner's wish)
  const DAY = {ripe: .15, sun: 0xffdca8, power: 4.6, haze: HAZE, tint: [1, 1, 1], bright: 1.3, thick: 1 / 780, storm: 0}
  const shots = [
    {s: 7, near: true, light: {...DAY, ripe: 1, power: 5.2, tint: [1, .93, .84], haze: [214, 200, 178], bright: 1.25}, at: k => { const x = mix(WAY[0][0], WAY[1][0], k), z = mix(WAY[0][1], WAY[1][1], k), y = height(x, z); now.eye.set(x, y + 1.5 + .2 * k, z); now.aim.set(x - 30, y + .2, z - 17); now.fov = 38 } },   // close over the ears
    {s: 7, light: {...DAY}, at: k => { const z = 250 - 80 * k; now.eye.set(river(z - 30) * .55 + 62, 58 - 4 * k, z); now.aim.set(river(z - 260) * .6 - 20, 12, z - 230); now.fov = 40 } },   // along the river
    {s: 7, light: {...DAY, ripe: 1, power: 5.4, tint: [1, .93, .84], haze: [214, 200, 178], bright: 1.3}, at: k => { const z = 70 - 40 * k, x = river(z) + 128 - 14 * k; now.eye.set(x, height(x, z) + 24 + 5 * k, z); now.aim.set(river(z - 240) - 30, 12, z - 230); now.fov = 38 } },   // low over ripe fields
    {s: 7, light: {...DAY, power: 3.3, haze: [168, 180, 190], tint: [.8, .84, .9], bright: 1.12, thick: 1 / 560, storm: 1}, at: k => { const z = 190 - 28 * k; now.eye.set(river(z) + 74, 46, z); now.aim.set(river(z - 220) - 70, 26, z - 210); now.fov = 42 } },   // a shower with the sun behind it
    {s: 8, light: {...DAY, ripe: .7, sun: 0xff9c58, power: 5, haze: [222, 170, 140], tint: [1.06, .84, .74], bright: 1.2}, at: k => { const z = 150 - 34 * k, x = river(z) + 84 - 8 * k; now.eye.set(x, 36 + 12 * k, z); now.aim.set(x - 170, 14, z - 190); now.fov = 42 } }]   // up the river into the last light
  let lit = null
  function light(l) { if (lit === l) return; lit = l; sun.color.set(l.sun); sun.intensity = l.power; tint.value.copy(sun.color).multiplyScalar(l.power / 4.6).multiply(cc.setRGB(1, 1.17, 1.6)).lerp(cc.setRGB(1, 1, 1), .25); R.toneMappingExposure = l.bright; scene.fog.color.setRGB(...l.haze.map(v => v / 255), THREE.SRGBColorSpace); scene.fog.far = l.thick; sky.material.uniforms.tint.value.set(...l.tint); storm.visible = l.storm > 0; if (mode === 'fly') un.uRipe.value = l.ripe }
  // As near as the twelve fields allow: their corners and the tubes over the back row stay inside the picture
  let far = 0, wanted = 90, down = 0   // down: the picture sits lower, because the title stands above the fields
  const steep = tall ? 1.08 : .92, corner = V(), FOV = 36
  function fit() {
    const h = el.clientHeight, room = Math.min(.31, 158 / h), up = Math.min(.8, 2 * 90 / h), c = Math.cos(steep), s = Math.sin(steep), k = 1 / Math.tan(FOV * Math.PI / 360)
    down = room * .8; for (wanted = 34; wanted < 220; wanted += 2) {   // seen from the middle: x to the side, v up the slope of the picture, w away from the eye
      const at = (x, z) => { corner.set(x, height(GX + x, GZ + z) - G0, z); const w = wanted - corner.y * s - z * c; return [x * k / cam.aspect / w, (corner.y * c - z * s) * k / w] }, out = [[-46, -DEEP / 2], [46, -DEEP / 2], [-46, DEEP / 2], [46, DEEP / 2]].map(q => at(...q)), back = at(0, -DEEP / 2 + FD / 2)
      if (out.every(([x, y]) => Math.abs(x) < .97 && y > -.95 + down && y < .97) && back[1] + up < 1 - 2 * room + down) break
    }
  }
  function game() { far = far ? mix(far, wanted, .12) : wanted; now.fov = FOV; now.aim.set(GX, G0, GZ); now.eye.set(GX + 1.5 * Math.sin(time.value * .12), G0 + far * Math.sin(steep), GZ + far * Math.cos(steep)) }
  let mode = 'fly', held = false, slow = 0, paced = false, shot = 0, clock = 0, glide = 1, alive = true, seen = true, last = 0, turn = 0, turning = false, raf = 0, sum = 0, count = 0, arrived = null
  const wideFov = f => cam.aspect > 16 / 9 ? 2 * Math.atan(Math.tan(f * Math.PI / 360) * (16 / 9) / cam.aspect) * 180 / Math.PI : f, spot = V()
  function draw() {
    if (mode === 'fly') { ripe.visible = !!shots[shot].near; light(shots[shot].light); shots[shot].at(clock / shots[shot].s) }
    else { ripe.visible = false; light(DAY); game(); if (glide < 1) { const e = smooth(0, 1, glide), up = Math.sin(Math.PI * e) * 22; now.eye.lerpVectors(from.eye, now.eye, e).y += up; now.aim.lerpVectors(from.aim, now.aim, e); now.fov = mix(from.fov, now.fov, e) } }
    eye.copy(now.eye); aim.copy(now.aim); eye.y = Math.max(eye.y, height(eye.x, eye.z) + 1.5); cam.fov = mode === 'fly' ? wideFov(now.fov) : now.fov; cam.updateProjectionMatrix(); if (mode !== 'fly') cam.projectionMatrix.elements[9] += down * smooth(0, 1, glide); cam.position.copy(eye); cam.lookAt(aim); sky.position.copy(eye); scene.fog.near = time.value
    crop.visible = !ripe.visible && eye.distanceTo(spot.set(GX, G0, GZ)) < 330; rains.visible = rains.material.uniforms.show.value > .01; R.render(scene, cam)
    if (mode === 'game' && on.place) for (let k = 0; k < 12; k++) { const [x, z] = fieldAt(k), zz = z + FD * .5; spot.set(x + FW / 2, height(x + FW / 2, zz) + .8, zz).project(cam); on.place(k, (spot.x + 1) / 2, (1 - spot.y) / 2) }
  }
  function size() { const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; cam.aspect = w / h; R.setSize(w, h, false); fit(); if (paced) sharp() }
  size(); await R.compileAsync(scene, cam); await rest(M7); R.initTexture(ground); await rest((M7 + M8) / 2); draw(); hidden.forEach(o => { scene.remove(o); o.geometry.dispose(); o.material.dispose(); o.dispose() }); draw(); await rest(M8)
  // How many pixels this computer can paint in time, for each shot and for the twelve fields (the last), is found out before anything is shown. The sharpness then changes only at a cut, where nobody sees it
  const budget = Array(shots.length + 1).fill(7e5), here = () => mode === 'fly' ? shot : shots.length
  function sharp() { if (pose) return; const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; const r = Math.min(FINE, Math.max(.42, Math.sqrt(budget[here()] / (w * h)))); if (Math.abs(r - ratio) > .02) R.setPixelRatio(ratio = r) }
  if (!pose) { const gl = R.getContext(), one = new Uint8Array(4), whole = () => { draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one) }, place = on.place; on.place = null; glide = 1
    for (let i = 0; i < budget.length; i++) { mode = i < shots.length ? 'fly' : 'game'; shot = i % shots.length; clock = 3; whole(); await rest(); const t = []; for (let k = 0; k < 3; k++) { const a = performance.now(); whole(); t.push(performance.now() - a) } t.sort((a, b) => a - b)
      const {width, height} = R.domElement; budget[i] = width * height * Math.min(5, Math.max(.2, 13 / Math.max(1, t[0] - 2))); if (i > 1) budget[i] = Math.min(budget[i], budget[1]); await rest(M8 + (1 - M8) * (i + 1) / budget.length) }
    on.place ??= place; mode = 'fly'; shot = clock = 0; lit = null; paced = true; sharp(); draw() }
  function frame(t) {
    raf = 0; if (!alive || !seen || held) return; const real = Math.min(.5, (t - last) / 1000); last = t; const dt = Math.min(.15, real); time.value += dt; clock += dt
    if (mode === 'fly') { if (clock > shots[shot].s) { pace(); shot = (shot + 1) % shots.length; clock = 0; sharp() } } else { if (glide < 1 && (glide = Math.min(1, glide + dt / 4.2)) === 1) arrived?.(); rains.material.uniforms.show.value = smooth(.7, 1, glide) * (1 - .75 * turn) }
    if (turning && turn < 1) turn = Math.min(1, turn + dt / 2); if (mode === 'game') un.uRipe.value = turn; un.uLost.value = smooth(.1, 1, turn); draw()
    if (real < .5) { count++; sum += real; if (mode === 'game' && sum > 4) { pace(); sharp() } }
    raf = requestAnimationFrame(frame)
  }
  // a shot that ran below 50 pictures a second gets fewer pixels the next time; one that crawls is given up
  function pace() { const mean = sum / Math.max(1, count); if (count > 20 && mean > .02) budget[here()] *= .75; if (count && mean > .05 && ++slow > 1) on.tooSlow?.(); sum = count = 0 }
  const sizes = new ResizeObserver(() => { size(); draw() }); sizes.observe(el)
  const watch = new IntersectionObserver(e => { seen = e.at(-1).isIntersecting; if (seen) go() }); watch.observe(el)
  function go() { if (!raf && !pose && !held && alive) raf = requestAnimationFrame(t => { last = t; frame(t) }) }
  return {
    /** Holds the film still, or lets it go on. */
    hold(on) { held = on; if (!on) go() },
    /** Back to the film, from its first shot. */
    film() { mode = 'fly'; shot = clock = 0; lit = null; turning = false; turn = 0; un.uLost.value = 0; rains.material.uniforms.show.value = 0; sum = count = 0; size(); draw(); go() },
    /** Glides to the twelve fields and says when it is there; mm is the rain of each. With atOnce it stands there at once. */
    play(mm, landed, atOnce) { if (mode === 'game') return; water12(mm); arrived = landed; from.eye.copy(now.eye); from.aim.copy(now.aim); from.fov = cam.fov; mode = 'game'; turning = false; turn = 0; sum = count = 0; glide = atOnce ? 1 : 0; if (atOnce) rains.material.uniforms.show.value = 1; size(); draw(); go(); if (atOnce) landed?.() },
    /** The fields turn: gold, or broken where the harvest was bad. bad holds the numbers of the fields, from 0. */
    harvest(bad, atOnce) { spots.forEach(([, , k], i) => { lost.array[i] = bad.includes(k) ? (any.array[i] < .9 ? 1 : 0) : any.array[i] > .985 ? 1 : 0 }); lost.needsUpdate = true; turning = true; if (atOnce) turn = 1 },
    dispose() { alive = false; cancelAnimationFrame(raf); watch.disconnect(); sizes.disconnect(); photo.drop(); ripe.userData.drop(); R.dispose(); R.forceContextLoss() },
    /** For pictures and checks: one picture at a set moment. */
    still(m, k, g = 0, s = 0) { mode = m; shot = s; clock = k; glide = 1; turn = g; lit = null; un.uRipe.value = g; un.uLost.value = g; rains.material.uniforms.show.value = m === 'game' ? 1 - .75 * g : 0; time.value = 5; size(); draw() },
    info: () => ({triangles: R.info.render.triangles, calls: R.info.render.calls, ratio}),
  }
}
globalThis.basisLand = {create}
