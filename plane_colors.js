// Pack decoded RGBA regions into a private flight texture for P4.
// Write only the Texture2D pixel buffer to standard output.
'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const buf = fs.readFileSync(0), n=buf.readUInt32LE(), meta=JSON.parse(buf.subarray(4,4+n));
const {size, poses}=meta, sheet=Buffer.alloc(4*size*size);
let cursor=4+n;
const used=new Uint8Array(size*size);
// Fuselage centers for inverted poses and turns, measured from
// the lower left of each trimmed sprite rectangle.
const center={
 parry:[[108,36],[80,38],[45,48],[43,77],[42,98],[90,104],[111,118],[116,70],[119,40],[105,39],[69,50],[58,70],[37,79],[74,78],[93,81],[94,76],[71,41],[65,40],[69,39],[65,43]],
 ex_down:[[75,61],[88,70],[97,93],[100,87],[95,88],[85,83],[84,83],[80,92],[78,86],[77,81],[77,80]],
 ex_up:[[73,38],[80,44],[79,57],[76,81],[73,90],[75,94],[87,100],[100,101],[103,92],[91,82],[81,72]],
 ex:[[74,69],[65,63],[61,83],[71,112],[68,110],[74,128],[75,120],[67,40],[71,38],[68,38]]
};
let stats={normal:0,mini:0,parry:0,ex:0,wing:0,body:0,stripe:0,alpha:0};
for(const f of poses){
 const {name,w,h,bw,bh,ox,oy,flip,x0,y0}=f;
 const pixels=Buffer.alloc(w*h*4),src=buf.subarray(cursor,cursor+4*bw*bh);
 cursor+=src.length;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let sx=ox+((flip&4)?w-1-x:x),sy=oy+((flip&8)?h-1-y:y);
  pixels.writeUInt32LE(src.readUInt32LE((sy*bw+sx)*4),(y*w+x)*4);
 }
 const mini=name.includes('shrink'), parry=name.includes('parry'), ex=name.includes('_ex_');
 const mode=parry?'parry':ex?'ex':mini?'mini':'normal';stats[mode]++;
 const match=name.match(/(parry|ex(?:_up|_down)?)_(\d+)$/);
 const target=match?center[match[1]][Number(match[2])-(match[1]==='ex'?12:1)]:null;
 const labels=new Uint8Array(w*h), keep=new Uint8Array(w*h);
 for(let k=0;k<labels.length;k++){
  const j=4*k,r=pixels[j],g=pixels[j+1],b=pixels[j+2];
  if(pixels[j+3]<=120)continue;
  if(r>90 && g<50 && b<50) labels[k]=3;
  else if(r>105 && g>83 && g>1.95*b && g>.69*r && g<.95*r) labels[k]=2;
  else if(r>92 && Math.max(r,g,b)-Math.min(r,g,b)<26) labels[k]=1;
 }
 const groups=[];
 for(let k=0;k<labels.length;k++){
  let type=labels[k];if(!type)continue;
  const q=[k];labels[k]=0;let sumX=0,sumY=0;
  for(let i=0;i<q.length;i++){
   let v=q[i],x=v%w,y=Math.floor(v/w);sumX+=x;sumY+=y;
   for(let u of [x?v-1:-1,x<w-1?v+1:-1,v-w,v+w])
    if(labels[u]===type){q.push(u);labels[u]=0;}
  }
  const m=q.length;
  if(m>=4) groups.push({type,q,m,x:Math.floor(sumX/m),y:Math.floor(sumY/m)});
 }
 let counts=[0,0,0,0];
 for(const {type,q,m,x,y} of groups){
  let ok=false;
  if(target){
   if(type===1)ok=Math.hypot(x-target[0],y-target[1])<=2;
   if(type===2)ok=m>=270 && Math.hypot(x-target[0],y-target[1])<68;
   if(type===3)ok=m>=19 && Math.hypot(x-target[0],y-target[1])<49;
  }else if(mini){
   if(type===1)ok=m>=80 && x>=29 && x<=45;
   if(type===2)ok=m>=14 && x>=19 && x<46;
   if(type===3)ok=m>=6 && x>=19 && x<=30;
  }else{
   if(type===1)ok=m>=85 && x>=50 && x<=85;
   if(type===2)ok=(m>=66 && x>=43 && x<78 && (y<49 || name.includes('_up_') && y<=56)) ||
     (name.includes('_down_') && x>=78 && x<=87 && y>=58 && m>=43);
   if(type===3)ok=m>=10 && x>=32 && x<=46;
  }
  if(!ok)continue;
  for(let k of q){
   // In mini mode, the face and fuselage can share a white edge.
   if(mini && k%w>=44)continue;
   keep[k]=type;counts[type]++;
  }
 }
 assert(counts[1]>=75,name+' fuselage '+counts);
 if(!target)assert(counts[3]>=10,name+' stripe '+counts);
 if(!target&&!counts[2])throw Error(name+' wing '+counts);
 // Follow yellow highlights out from the wing identified in this pose.
 // Stop at the black ink outline.
 for(let pass=0;pass<4;pass++){
  const prev=keep.slice();
  for(let v=0;v<prev.length;v++){
   if(prev[v])continue;
   const x=v%w,j=4*v,r=pixels[j],g=pixels[j+1],b=pixels[j+2];
   if(pixels[j+3]<60 || r<55 || g<45 || g<1.5*b || g<.67*r || g>1.08*r)continue;
   if((x && prev[v-1]===2)||(x<w-1 && prev[v+1]===2)||prev[v-w]===2||prev[v+w]===2){
    keep[v]=2;counts[2]++;
   }
  }
 }
 stats.body+=counts[1];stats.wing+=counts[2];stats.stripe+=counts[3];
 // Shade the fuselage green and give the wing a lighter shade.
 // Copy alpha and unpainted pixels exactly.
 for(let k=0;k<keep.length;k++){
  let x=k%w,y=Math.floor(k/w),at=(y+y0)*size+x+x0;
  assert(!used[at]);used[at]=1;
  const a=4*k,b=4*at,t=keep[k];
  sheet.writeUInt32LE(pixels.readUInt32LE(a),b);
  if(t){
   const scale=t===1?pixels[a]/240:t===2?pixels[a+1]/209:Math.min(1.05,pixels[a]/184);
   const rgb=t===1?[14,148,62]:t===2?(pixels[a+1]>240?[88,195,111]:[25,178,75]):[11,106,48];
   for(let c=0;c<3;c++)sheet[b+c]=Math.min(255,Math.round(scale*rgb[c]));
  }else assert.equal(sheet.readUInt32LE(b),pixels.readUInt32LE(a));
  assert.equal(sheet[b+3],pixels[a+3]);stats.alpha++;
 }
}
assert.equal(cursor,buf.length);assert.equal(poses.length,109);
console.error(JSON.stringify(stats));
fs.writeFileSync(1,sheet);
