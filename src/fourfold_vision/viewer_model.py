"""The dependency-free JavaScript semantic surface used by the viewer."""

from __future__ import annotations

from pathlib import Path


VIEWER_MODEL_JS = r'''"use strict";
const vertices = [[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]];
const faces = [[1,2,3],[0,2,3],[0,1,3],[0,1,2]];
const presets = {
  "face-on": [135, -80],
  "edge-oriented": [0, 89],
  "vertex-oriented": [45, -80]
};
function dot(a,b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
function cross(a,b) { return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; }
function scale(a,s) { return a.map(v=>v*s); }
function norm(a) { return Math.sqrt(dot(a,a)); }
function unit(a) { return scale(a,1/norm(a)); }
function sub(a,b) { return a.map((v,i)=>v-b[i]); }
function mean(points) { return points.reduce((total,p)=>[total[0]+p[0],total[1]+p[1],total[2]+p[2]],[0,0,0]).map(v=>v/points.length); }
function rotate(point, az, el) {
  const ca=Math.cos(az), sa=Math.sin(az), ce=Math.cos(el), se=Math.sin(el);
  const x=point[0]*ca-point[1]*sa, y=point[0]*sa+point[1]*ca;
  return [x, y*ce-point[2]*se, y*se+point[2]*ce];
}
function baseFaceNormal(face, index) {
  let normal=cross(sub(vertices[face[1]],vertices[face[0]]),sub(vertices[face[2]],vertices[face[0]]));
  const centroid=mean(face.map(i=>vertices[i]));
  if (dot(normal,sub(vertices[index],centroid))>0) normal=scale(normal,-1);
  return unit(normal);
}
const baseNormals = faces.map((face,index)=>baseFaceNormal(face,index));
function visibleForAngles(azimuthDegrees, elevationDegrees) {
  const az=azimuthDegrees*Math.PI/180, el=elevationDegrees*Math.PI/180;
  return baseNormals.map(normal=>rotate(normal,az,el)[2]>0.000001 ? 1 : 0)
    .map((value,index)=>value?index:-1).filter(index=>index>=0);
}
function presetVisible(name) { return visibleForAngles(...presets[name]); }
function atlasCoverage() {
  const union = new Set();
  [[3,2,4],[-3,-2,4],[3,-3,-4],[-3,3,-4]].forEach(camera => {
    const az=Math.atan2(camera[1],camera[0])*180/Math.PI;
    const el=Math.atan2(camera[2],Math.hypot(camera[0],camera[1]))*180/Math.PI;
    visibleForAngles(az,el).forEach(face=>union.add(face));
  });
  return [...union].sort((a,b)=>a-b);
}
const contract = {
  projection: "orthographic",
  validExteriorCardinalities: [1,2,3],
  presetCardinalities: {"face-on":1,"edge-oriented":2,"vertex-oriented":3},
  atlasCoverageCardinality: 4
};
if (typeof module !== "undefined") module.exports = {vertices, faces, presets, visibleForAngles, presetVisible, atlasCoverage, contract};
'''


def build_viewer_model(output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(VIEWER_MODEL_JS, encoding="utf-8")
    return output
