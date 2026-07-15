"""Build the dependency-free browser viewer used by the manuscript project."""

from __future__ import annotations

from pathlib import Path

from .viewer_model import build_viewer_model


VIEWER_TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fourfold Vision — Quadray tetrahedron viewer</title>
  <style>
    :root { color-scheme: light; font-family: system-ui, sans-serif; }
    body { margin: 0; background: #f7f9fb; color: #1f2933; }
    main { max-width: 1120px; margin: 0 auto; padding: 1.4rem; }
    .controls { display: flex; gap: .9rem; align-items: center; flex-wrap: wrap; margin: 1rem 0; }
    .controls label, button { background: #e6eef5; border: 1px solid #9fb3c8; border-radius: .35rem; padding: .35rem .55rem; }
    button { cursor: pointer; color: #1f2933; }
    button:hover, button:focus-visible { outline: 3px solid #56b4e9; outline-offset: 2px; }
    .layout { display: grid; grid-template-columns: minmax(0, 1fr) 270px; gap: 1rem; align-items: start; }
    canvas { display: block; width: 100%; height: 620px; border: 1px solid #9fb3c8; background: white; }
    aside { background: white; border: 1px solid #9fb3c8; border-radius: .4rem; padding: .9rem; }
    aside h2 { font-size: 1rem; margin-top: 0; }
    #status { font-weight: 650; }
    #face-state { list-style: none; padding: 0; margin: .5rem 0; }
    #face-state li { margin: .35rem 0; padding: .3rem; border-left: .45rem solid; background: #f7f9fb; }
    #face-state li.latent { opacity: .62; }
    pre { white-space: pre-wrap; font-size: .78rem; background: #f7f9fb; padding: .55rem; }
    #atlas { margin-top: 1rem; display: none; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .6rem; }
    #atlas.visible { display: grid; }
    .atlas-card { text-align: left; background: white; min-height: 100px; }
    .atlas-card strong { display: block; margin-bottom: .25rem; }
    .atlas-card small { display: block; line-height: 1.35; }
    .legend { display: flex; gap: .8rem; flex-wrap: wrap; margin: .8rem 0; font-size: .9rem; }
    .swatch { display: inline-block; width: .8rem; height: .8rem; border: 1px solid #1f2933; margin-right: .25rem; vertical-align: -.05rem; }
    @media (max-width: 800px) { .layout { grid-template-columns: 1fr; } canvas { height: 500px; } #atlas { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  </style>
</head>
<body>
<main>
  <h1>Fourfold Vision</h1>
  <p>A Quadray tetrahedron viewer: rotate the camera to expose partial faces while the atlas preserves the four-face totality.</p>
  <div class="controls" aria-label="Camera controls">
    <label>azimuth <input id="azimuth" type="range" min="-180" max="180" value="35" aria-label="camera azimuth"></label>
    <label>elevation <input id="elevation" type="range" min="-89" max="89" value="22" aria-label="camera elevation"></label>
    <label><input id="show-axes" type="checkbox" checked> show Quadray axes</label>
    <label><input id="show-atlas" type="checkbox"> show atlas frames</label>
    <button id="reset" type="button">reset camera</button>
    <button id="preset-face-on" type="button">face-on · 1</button>
    <button id="preset-edge" type="button">edge-oriented · 2</button>
    <button id="preset-vertex" type="button">vertex-oriented · 3</button>
    <span id="status" aria-live="polite"></span>
  </div>
  <div class="layout">
  <canvas id="canvas" width="900" height="620" aria-label="Interactive Quadray tetrahedron"></canvas>
    <aside>
      <h2>Observation state</h2>
      <p>Projection: <strong>orthographic</strong> (publication default; visible faces are classified from the convex model).</p>
      <p><strong>Valid exterior cardinality: 1, 2, or 3.</strong> A fourth face is atlas-only coverage.</p>
      <ul id="face-state"></ul>
      <p id="atlas-summary"></p>
      <h2>Face coordinates</h2>
      <pre id="coordinates"></pre>
    </aside>
  </div>
  <noscript><p>JavaScript is disabled. The static figure sequence in the manuscript shows the one-, two-, and three-face cases and the atlas-level four-face union.</p></noscript>
  <div class="legend" aria-label="face color legend">
    <span><i class="swatch" style="background:#0072B2"></i>face 1</span>
    <span><i class="swatch" style="background:#E69F00"></i>face 2</span>
    <span><i class="swatch" style="background:#009E73"></i>face 3</span>
    <span><i class="swatch" style="background:#CC79A7"></i>face 4</span>
  </div>
  <div id="atlas" aria-label="deterministic atlas frames"></div>
  <p><strong>Formal guardrail:</strong> a single exterior frame exposes exactly 1, 2, or 3 faces; 4 is never a frame-level visibility result. The complete atlas is a derived integration of several views, not literal simultaneous human visibility of all four faces.</p>
</main>
<script>
const vertices = [[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]];
const quadrayCoordinates = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]];
const faces = [[1,2,3],[0,2,3],[0,1,3],[0,1,2]];
const colors = ['#0072B2','#E69F00','#009E73','#CC79A7'];
const atlasCameras = [[3,2,4],[-3,-2,4],[3,-3,-4],[-3,3,-4]];
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const azimuth = document.getElementById('azimuth');
const elevation = document.getElementById('elevation');
const showAxes = document.getElementById('show-axes');
const showAtlas = document.getElementById('show-atlas');
const status = document.getElementById('status');
const faceState = document.getElementById('face-state');
const coordinates = document.getElementById('coordinates');
const atlasSummary = document.getElementById('atlas-summary');
const atlas = document.getElementById('atlas');
function dot(a,b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
function cross(a,b) { return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; }
function scale(a,s) { return a.map(v=>v*s); }
function norm(a) { return Math.sqrt(dot(a,a)); }
function unit(a) { return scale(a,1/norm(a)); }
function sub(a,b) { return a.map((v,i)=>v-b[i]); }
function add(a,b) { return a.map((v,i)=>v+b[i]); }
function mean(points) { return points.reduce((total,p)=>add(total,scale(p,1/points.length)),[0,0,0]); }
function rotate(point, az, el) {
  const ca=Math.cos(az), sa=Math.sin(az), ce=Math.cos(el), se=Math.sin(el);
  const x=point[0]*ca-point[1]*sa, y=point[0]*sa+point[1]*ca;
  return [x, y*ce-point[2]*se, y*se+point[2]*ce];
}
function baseFaceNormal(face, index) {
  const a=vertices[face[0]], b=vertices[face[1]], c=vertices[face[2]];
  let normal=cross(sub(b,a),sub(c,a));
  const centroid=mean(face.map(i=>vertices[i]));
  if (dot(normal,sub(vertices[index],centroid))>0) normal=scale(normal,-1);
  return unit(normal);
}
const baseNormals = faces.map((face,index)=>baseFaceNormal(face,index));
function anglesForCamera(camera) {
  return [Math.atan2(camera[1],camera[0]), Math.atan2(camera[2],Math.hypot(camera[0],camera[1]))];
}
function visibleForAngles(az,el) {
  return baseNormals.map(normal=>rotate(normal,az,el)[2]>0.000001 ? 1 : 0).map((value,index)=>value?index:-1).filter(index=>index>=0);
}
function projectedPoints(az,el) {
  return vertices.map(vertex=>{ const v=rotate(vertex,az,el); return [canvas.width/2+v[0]*120,canvas.height/2-v[1]*120,v[2]]; });
}
function drawAxes(rotated, projected) {
  if (!showAxes.checked) return;
  const origin=[canvas.width/2,canvas.height/2];
  const axisColors=['#D55E00','#009E73','#0072B2','#E69F00'];
  ctx.save(); ctx.lineWidth=2; ctx.setLineDash([5,4]);
  projected.forEach((point,index)=>{
    ctx.beginPath(); ctx.moveTo(origin[0],origin[1]); ctx.lineTo(point[0],point[1]);
    ctx.strokeStyle=axisColors[index]; ctx.stroke();
    ctx.setLineDash([]); ctx.fillStyle=axisColors[index]; ctx.font='bold 13px monospace';
    ctx.fillText(['A','B','C','D'][index], point[0]+8, point[1]+14); ctx.setLineDash([5,4]);
  }); ctx.restore();
}
function draw() {
  const az=Number(azimuth.value)*Math.PI/180, el=Number(elevation.value)*Math.PI/180;
  const rotated=vertices.map(v=>rotate(v,az,el));
  const projected=projectedPoints(az,el);
  const visible=visibleForAngles(az,el);
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle='#1f2933'; ctx.font='16px system-ui'; ctx.fillText('Quadray basis: q₁…q₄',24,32);
  drawAxes(rotated,projected);
  const order=faces.map((face,index)=>({index,z:mean(face.map(i=>rotated[i]))[2]})).sort((a,b)=>a.z-b.z);
  order.forEach(({index})=>{
    const face=faces[index]; ctx.beginPath(); ctx.moveTo(projected[face[0]][0],projected[face[0]][1]);
    face.slice(1).forEach(vertex=>ctx.lineTo(projected[vertex][0],projected[vertex][1])); ctx.closePath();
    ctx.fillStyle=visible.includes(index)?colors[index]+'99':'#d9e2ecaa'; ctx.fill(); ctx.strokeStyle='#1f2933'; ctx.stroke();
    const center=mean(face.map(vertex=>projected[vertex])); ctx.fillStyle='#1f2933'; ctx.font='13px system-ui'; ctx.fillText('face '+(index+1),center[0]-20,center[1]);
  });
  projected.forEach((point,index)=>{ ctx.beginPath(); ctx.arc(point[0],point[1],6,0,2*Math.PI); ctx.fillStyle='#1f2933'; ctx.fill(); ctx.font='13px monospace'; ctx.fillText('q'+(index+1),point[0]+8,point[1]-8); });
  const latent=[0,1,2,3].filter(index=>!visible.includes(index));
  const cardinality = visible.length;
  const cardinalityLabel = cardinality===1?'one face (face-on)':cardinality===2?'two faces (edge-oriented)':cardinality===3?'three faces (vertex-oriented)':'outside preset domain';
  status.textContent=`visible cardinality: ${cardinality} (${cardinalityLabel}) · visible faces: ${visible.map(i=>i+1).join(', ')||'none'} · latent faces: ${latent.map(i=>i+1).join(', ')} · observability: ${Math.round(visible.length/4*100)}%`;
  faceState.innerHTML=[0,1,2,3].map(index=>`<li class="${visible.includes(index)?'visible':'latent'}" style="border-color:${colors[index]}"><strong>face ${index+1}</strong>: ${visible.includes(index)?'visible':'latent'}</li>`).join('');
  coordinates.textContent=quadrayCoordinates.map((q,index)=>`q${index+1} = (${q.join(', ')})  →  (${vertices[index].map(value=>value.toFixed(1)).join(', ')})`).join('\n');
  const atlasFaces=new Set(); atlasCameras.forEach(camera=>{ const [cameraAz,cameraEl]=anglesForCamera(camera); visibleForAngles(cameraAz,cameraEl).forEach(index=>atlasFaces.add(index)); });
  atlasSummary.textContent=`Atlas coverage: ${atlasFaces.size}/4 faces · ${atlasCameras.length} deterministic frames · no frame is labeled complete.`;
  atlas.classList.toggle('visible',showAtlas.checked);
  renderAtlasCards();
}
function renderAtlasCards() {
  atlas.innerHTML=atlasCameras.map((camera,index)=>{ const [az,el]=anglesForCamera(camera); const visible=visibleForAngles(az,el); const latent=[0,1,2,3].filter(face=>!visible.includes(face)); return `<button class="atlas-card" type="button" data-az="${az*180/Math.PI}" data-el="${el*180/Math.PI}" aria-label="load atlas frame ${index+1}"><strong>Frame ${index+1}</strong><small>visible: ${visible.map(face=>face+1).join(', ')}</small><small>latent: ${latent.map(face=>face+1).join(', ')}</small></button>`; }).join('');
  atlas.querySelectorAll('button').forEach(button=>button.addEventListener('click',()=>{ azimuth.value=Number(button.dataset.az); elevation.value=Number(button.dataset.el); draw(); }));
}
azimuth.addEventListener('input',draw); elevation.addEventListener('input',draw); showAxes.addEventListener('change',draw); showAtlas.addEventListener('change',draw);
document.getElementById('reset').addEventListener('click',()=>{azimuth.value=35;elevation.value=22;draw();});
const presets = {
  'preset-face-on': [135,-80],
  'preset-edge': [0,89],
  'preset-vertex': [45,-80]
};
Object.entries(presets).forEach(([id,[presetAz,presetEl]])=>document.getElementById(id).addEventListener('click',()=>{azimuth.value=presetAz;elevation.value=presetEl;draw();}));
draw();
</script>
</body>
</html>
'''


def build_viewer(output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(VIEWER_TEMPLATE, encoding="utf-8")
    build_viewer_model(output.parent / "fourfold_viewer_model.js")
    return output
