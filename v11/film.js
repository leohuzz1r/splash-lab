// V11 | Original cross-section animation, with trajectories from the upstream strip.cpp solver.
const fs=require('fs'), {once}=require('events'), {createCanvas,ImageData,loadImage}=require('@napi-rs/canvas');
const drawIntro=require('./intro.js'), avatar=require('./avatar.js');
const closeUp=process.env.DETAIL==='1';
const W=1920,H=1080,PI=Math.PI,canvas=closeUp?createCanvas(1300,730):createCanvas(W,H);
let g=canvas.getContext('2d');
const white='#f3f1ec', muted='#b5b6b8', amber='#edca98', aqua='#bde0ef',cn='Noto Sans CJK SC',en='Inter';
const WW=864,HH=640,len=4*WW*HH,buf=Buffer.allocUnsafe(len),tile=createCanvas(WW,HH),pen=tile.getContext('2d');
const clamp=s=>Math.min(1,Math.max(0,s)),smooth=s=>(s=clamp(s),s*s*(3-2*s));
const names=['不放纸','放一张','放两张'];
const id=66,fmt=i=>String(i).padStart(3,'0'), src=(i,n)=>'cache/'+fmt(i)+'-'+n;
const csv=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(l=>l.split(','));
const [head,...data]=csv('results.csv');
const trials=[0,1,2].map(n=>data.filter(a=>+a[head.indexOf('sheets')]==n).map(a=>Object.fromEntries(head.map((k,j)=>[k,+a[j]]))));
const counts=trials.map(a=>a.reduce((s,o)=>s+o.hit,0));
const baseY=903,K=2.03,cy=baseY-221*K,targetR=24*K,cols=[480,1440];
const waterDir=process.env.WATER_DIR||'cache';
const scenes={};
for(const id of [66,145,95])scenes[id]=trials.map((arr,n)=>{
 if(n===2&&id!==66)return null;
 let path=src(id,n),b=fs.readFileSync(path+'.bin'),np=b.readInt32LE(0),ns=b.readInt32LE(4),stride=2*(1+np+ns);
 const raw=(id!==66&&Number(process.env.START||0)>=1440)?null:fs.openSync(waterDir+'/'+fmt(id)+'-'+n+'.rgba','r'),times=csv(path+'.csv').slice(1).map(a=>a.map(Number));
 let peak=0,track=times.map(a=>peak=Math.max(peak,a[2]));
 if(b.length!==8+340*stride*4||Math.abs(peak-arr[id-1].water_peak)>.002)throw Error('inconsistent data');
 return {...arr[id-1],raw,b,np,ns,stride,track,times};
});
function rect(x, y, w, h, c) {
  g.fillStyle = c;
  g.fillRect(x, y, w, h)
}
function line(x, y, u, v, c, w = 1, d = []) {
  g.strokeStyle = c;
  g.lineWidth = w;
  g.setLineDash(d);
  g.beginPath();
  g.moveTo(x, y);
  g.lineTo(u, v);
  g.stroke();
  g.setLineDash([])
}
function txt(s, x, y, sz, c = white, bold = true, align = 'left', face = cn) {
  g.font = (bold ? '700 ' : '400 ') + sz + 'px "' + face + '"';
  g.textAlign = align;
  g.textBaseline = 'middle';
  g.fillStyle = c;
  g.fillText(s, x, y);
}
function oval(x, y, r, h, c) {
  g.fillStyle = c;
  g.beginPath();
  g.ellipse(x, y, r, h, 0, 0, 2 * PI);
  g.fill()
}
function grad(x, y, u, v, ...stops) {
  let q = g.createLinearGradient(x, y, u, v);
  for (let [n, c] of stops) q.addColorStop(n, c);
  return q
}
function radial(x, y, r, ...stops) {
  let q = g.createRadialGradient(x, y, 0, x, y, r);
  for (let [n, c] of stops) q.addColorStop(n, c);
  return q
}
function clip(x, y, w, h) {
  g.beginPath();
  g.rect(x, y, w, h);
  g.clip()
}
const center=(s,x,y,size,c=white,b=true,face=cn)=>txt(s,x,y,size,c,b,'center',face);
const fade=(a,draw)=>{if(a>0){g.save();g.globalAlpha*=clamp(a);draw();g.restore()}};
const round=(x,y,w,h,r,c)=>{g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()};
function offscreen(w,h,draw){
 const c=createCanvas(w,h),old=g;g=c.getContext('2d');draw();g=old;return c;
}
const wallY=[0,40,100,150,210,260,300],wallX=[62,105,136,161,193,204,206];
function half(y){let i=1;while(i<6&&y>wallY[i])i++;return wallX[i-1]+(wallX[i]-wallX[i-1])*(y-wallY[i-1])/(wallY[i]-wallY[i-1])}
function bowlShape(y=228){
 g.beginPath();g.moveTo(-half(y),-y);
 for(let i=6;i>=0;i--)if(y>wallY[i])g.lineTo(-wallX[i],-wallY[i]);
 for(let i=0;i<=6;i++)if(y>wallY[i])g.lineTo(wallX[i],-wallY[i]);
 g.lineTo(half(y),-y);
}
const serif="Noto Serif CJK SC", ink=white,blue=aqua,ivory='#f8f8f3';
const stroke=(c,w)=>{g.strokeStyle=c;g.lineWidth=w;g.stroke()};
const alpha=fade;
const paper=offscreen(W,H,()=>{
 rect(0,0,W,H,grad(0,0,160,1100,[0,'#121315'],[.52,'#1a1c1e'],[1,'#0c0d0e']));
 // Diffuse light reflected on a neutral matte surface.
 for(const x of cols){
   rect(x-480,60,960,940,radial(x,537,465,[0,'#ffffff0e'],[.72,'#ffffff06'],[1,'#ffffff00']));
 }
 let seed=1;const random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296};
 const tex=g.getImageData(0,0,W,H);for(let i=0;i<tex.data.length;i+=4){
  const d=(random()+random()-1)*3.5;for(let k=0;k<3;k++)tex.data[i+k]+=d;
 }g.putImageData(tex,0,0)
});
function object(x,y,r){
 // The circle is the actual solid boundary. Flat fill and a centre mark.
 g.save();g.translate(x,y);oval(0,0,r,r,'#131416');stroke('#f7e2bd',1.15);
 line(-4,0,4,0,'#f9e3bb',.74);line(0,-4,0,4,'#f9e3bb',.74);g.restore();
}
function ceramic(){
 const edge=half(228);
 g.save();g.translate(0,15);g.scale(1,.09);
 oval(0,0,188,188,radial(0,0,184,[0,'#000000cf'],[.45,'#00000070'],[1,'#00000000']));g.restore();
 bowlShape();g.lineTo(216,-228);g.bezierCurveTo(202,-144,124,13,65,15);
 g.lineTo(-65,15);g.bezierCurveTo(-124,13,-202,-144,-216,-228);g.closePath();
 g.fillStyle=grad(-215,0,215,0,[0,'#636468'],[.024,'#ecece9'],[.054,'#929598'],[.094,'#ececeb'],[.19,'#94979a'],[.32,'#4e5256'],[.52,'#909498'],[.76,'#dbdad6'],[.84,'#77797d'],[.93,'#c4c7c9'],[.99,'#45474a'],[1,'#9a9da1']);g.fill();stroke('#faf7e882',.5);
 g.save();g.clip();
 rect(-216,-228,432,244,grad(0,-225,0,16,[0,'#08090bb0'],[.06,'#fffffa25'],[.26,'#fffffa07'],[.91,'#00000066'],[1,'#000000af']));g.restore();
 bowlShape();g.closePath();g.fillStyle=grad(0,-225,0,0,[0,'#15161900'],[.34,'#282b2f82'],[.78,'#2d3339'],[1,'#1b1c1f']);g.fill();
 bowlShape();stroke('#e8e9ec99',.95);
 for(let d of [-1,1]){
  g.save();g.scale(d,1);
  round(edge-1.8,-231,23,9,4,grad(0,-231,0,-222,[0,'#86898d'],[.43,'#e4e3e2'],[1,'#606265']));stroke('#ced1d67a',.45);
  round(edge-1,-235,16,4,1,'#55565c');
  round(edge-16,-245,39,10,5,grad(0,-245,0,-235,[0,'#ebebe7'],[.43,'#f9f8f5'],[1,'#a7a8ac']));stroke('#e6e4db8a',.5);
  line(edge-9,-244,edge+17,-244,'#fffffff2',.8);
  g.restore()
 }
}
const scene=offscreen(W,H,()=>{
 
 for(const x of cols){g.save();g.translate(x,baseY);g.scale(K,K);ceramic();g.restore()}
});
function wetPaper(g,p,ns,n,micro=false){
 if(!ns)return;
 g.save();g.lineCap='round';g.lineJoin='round';g.beginPath();
 for(let j=1;j<=ns;j++)g[j===1?'moveTo':'lineTo'](p[j*2],-p[j*2+1]);
 if(!micro)stroke('#6b4225',4.4);
 stroke(micro?'#f7cb88':'#ffdca3',micro?5:3.5);
 if(n===2){let j=1+Math.floor((ns-1)/2);oval(p[j*2],-p[j*2+1],2.35,2.35,'#fffbf3');stroke('#7f361b',.7)}
 g.restore()
}
function topLine(title,right,ind){
 txt(title,90,52,30,muted,false);
 txt(right,1830,52,30,muted,false,'right');
 line(90,100,1830,100,'#ffffff2c',1.3);
 line(90,100,90+1740*clamp(ind),100,'#d3ba9288',1.6)
}
const impact=Math.sqrt(230/4905)*1000;
function stepAt(f,curve){
 // Each pair uses the same simulation step. Make first contact and entry land exactly on their cues.
 for(let j=1;j<curve.length;j++){
   const [start,a]=curve[j-1],[end,b]=curve[j];if(f>end)continue;
   return a+Math.floor((b-a)*clamp((f-start)/(end-start))+1e-7);
 }
 return curve.at(-1)[1]
}
const cuts=[
 {start:120,length:270,id:66, left:0,right:1,hit:135,curve:[[0,116],[30,145],[90,193],[135,219],[181,244],[220,287],[254,339]]},
 {start:390,length:240,id:145,left:0,right:1,hit:120,curve:[[0,116],[30,145],[87,191],[120,210],[173,245],[225,339]]},
 {start:630,length:210,id:95, left:0,right:1,hit:120,curve:[[0,119],[23,145],[83,211],[120,239],[146,251],[166,254],[201,339]]},
 {start:990,length:300,id:66,left:1,right:2,hit:150,curve:[[0,116],[45,145],[107,193],[150,219],[208,244],[246,284],[282,339]]},
 {start:1440,length:300,id:66,order:[0,1,2],hit:96,curve:[[0,116],[24,145],[96,219],[155,246],[207,262],[249,286],[298,339]]}
];
for(const [i,c] of cuts.entries()){
 const order=c.order||[c.left,c.right];
 const wet=order.map(n=>scenes[c.id][n].first_step);
 const first=wet.find(t=>t>=0);
 if(stepAt(c.hit-1,c.curve)>=first||stepAt(c.hit,c.curve)!==first)throw Error('audio timing');
 if(wet.findIndex(t=>t>=0)!==[1,0,0,0,1][i]||c.hit+c.start!==[255,510,750,1140,1536][i])throw Error('cue channel');
}
function header(x,n,peak){
 txt(names[n],x-370,186,69,ink,true,'left',serif);
 txt('峰值',x+39,194,31,muted,false,'right');
 txt(peak.toFixed(1),x+282,185,72,ink,true,'right',en);
 txt('mm',x+299,201,32,muted,false,'left',en)
}
function flow(x,n,t,fr,cut){
 const c=scenes[cut.id][n],{b,stride,ns,raw,radius}=c,i=t-116;
 const points=new Float32Array(b.buffer,b.byteOffset+8+4*stride*t,stride);
 if(fs.readSync(raw,buf,0,len,i*len)!==len)throw Error('water texture');
 pen.putImageData(new ImageData(new Uint8ClampedArray(buf.buffer,buf.byteOffset,len),WW,HH),0,0);
 const wet=c.hit&&t>=c.first_step,finish=smooth((fr-cut.hit-18)/8),peak=c.track[i];
 const age=(fr-cut.hit)/30;
 const zoom=smooth((fr-cut.hit+64)/56)*(1-smooth((fr-cut.length+60)/44));
 const z=1+(cut.id===95?.31:cut.right===2?.57:.48)*zoom;
 g.save();clip(x-472,252,944,700);
 // A synchronised optical push-in. Every point and the detector have the same transform.
 const ox=x+(cut.id===95?0:110),oy=537;
 g.translate(ox,oy+22*zoom);g.scale(z,z);g.translate(-ox,-oy);
 g.drawImage(scene,0,0);
 const bottom=baseY-100*K;
 line(x-353,cy+targetR,x+350,cy+targetR,'#d0d5da4c',1.5,[5,8]);
 line(x-247,bottom,x+247,bottom,'#ffffff38',1.9,[8,9]);
 const ax=x+100*K;
 oval(ax,cy,targetR,targetR,'#1a1a1a80');stroke(wet?'#badeea':'#f4d09b66',wet?1.9:1.2);
 avatar(g,ax,cy,targetR,wet,age);
 g.save();g.translate(x,baseY);g.scale(K,K);g.save();
 bowlShape(300);g.closePath();g.clip();g.imageSmoothingQuality='high';g.drawImage(tile,-216,-320,432,320);g.restore();
 object(points[0],-points[1],radius);
 wetPaper(g,points,ns,n);g.restore();
 if(cut.id===95&&n===1&&fr>=100&&fr<181){
  // Track the actual highest water particle on the opposite side of this bowl.
  let best=2*(ns+1);
  for(let j=best+2;j<points.length;j+=2) if(points[j+1]>points[best+1])best=j;
  const px=x+K*points[best],py=baseY-K*points[best+1];
  fade(smooth((fr-100)/13)*(1-smooth((fr-166)/13)),()=>{
    oval(px,py,9,9,'#191a1b99');stroke(amber,2.4);line(px+7,py-7,px+42,py-72,amber,1.6);
    txt('最高点',px+50,py-80,29,amber,true)
  })
 }
 if(wet){
  const u=clamp(age/.72);
  fade(1-u,()=>{g.beginPath();g.arc(ax,cy,targetR+38*(1-(1-u)*(1-u)),0,2*PI);stroke(blue,3-2*u)});
 }
 fade(wet?smooth((age-.08)/.17):finish,()=>{
   const col=ink;line(ax-60,cy,ax-94,cy,col,1.6);
   txt(wet?'打湿了':'没打湿',ax-106,cy-3,36,col,true,'right')
 });
 g.restore();
 header(x,n,peak);
 if(cut.id!==66)return;
 if(fr>cut.hit+18)return;
 const w=[0,102,204][n],h=1011;
 line(x-310,h,x-58,h,'#686b70',3);
 if(w)line(x-184-w*.463+(n===2?5.56:0),h-4,x-184+w*.463+(n===2?5.56:0),h-4,'#eac590',8);
 if(n===2){oval(x-178.44,h-4,5.1,5.1,'#fffffb');stroke('#9e4c2b',1)}
 txt(['无遮盖','平铺   ·   102 mm','相连平铺   ·   204 mm'][n],x-28,h-4,32,muted,false)
}
function split(f,cut){
 const fr=f-cut.start,t=stepAt(fr,cut.curve),ms=Math.round(t*1.5-impact);
 const {id:which,left,right,hit,length}=cut;
 g.drawImage(paper,0,0);
 topLine('二维仿真    ·    第 '+which+' 组',(ms<0?'入水前  ':'入水后  ')+Math.abs(ms)+' ms',fr/length);
 flow(480,left,t,fr,cut);flow(1440,right,t,fr,cut);
 line(960,110,960,943,'#ffffff28',1.3);
 const outcome=which===145?'这次，一张纸挡住了水花':which===95?'右边溅得更高，打湿的却是左边':right===2?'同一组条件，换成两张就挡住了':'这一次，垫了纸反而被溅到了';
 const prompt=which===145?'换个落点，落下的球也小一点':which===95?'水花更高，就一定会打湿吗？':'';
 if(prompt)fade(1-smooth((fr-hit)/10),()=>center(prompt,960,1004,53,ink,true,serif));
 const k=smooth((fr-hit-19)/10);
 fade(k,()=>center(outcome,960,1005+9*(1-k),54,ink,true,serif))
}
const mini={},cw=55,ch=56;
function mosaic(n,right){
 const key=n+10*right;
 if(mini[key])return mini[key];
 mini[key]=offscreen(cw*15,ch*10,()=>{
  for(let i=0;i<150;i++){
   const k=i+1,a=trials[n][i],x=cw*(i%15+.5),y=ch*(Math.floor(i/15)+.5),wet=a.hit;
   const b=fs.readFileSync(src(k,n)+'.thumb'),ns=b.readInt32LE(4),p=new Float32Array(b.buffer,b.byteOffset+12,(b.length-12)/4);
   if(b.readInt32LE(8)!==a.snapshot)throw Error('snapshot');
   round(x-cw/2+1.5,y-ch/2+1.5,cw-3,ch-3,3,wet?'#b4dff1':'#2b2d30');
   g.save();g.beginPath();g.rect(x-cw/2+2,y-ch/2+2,cw-4,ch-4);g.clip();
   g.translate(x,y+18);g.scale(.122,.122);
   bowlShape();stroke(wet?'#19536c':'#6d7279',10);
   g.fillStyle=wet?'#1b6585':'#545d65';
   const pixels=new Uint8Array(55*56);
   for(let j=ns+1;j<p.length/2;j++){
    let xx=Math.round(p[2*j]*.122+27),yy=Math.round(46-p[2*j+1]*.122);
    if(xx>=0&&xx<55&&yy>=0&&yy<56)pixels[yy*55+xx]=1
   }
   for(let r=0;r<56;r++)for(let l=0;l<55;l++){
    if(!pixels[r*55+l])continue;
    let u=l+1;while(u<55&&pixels[r*55+u])u++;
    g.fillRect((l-27.6)/.122,(r-46.6)/.122,(u-l+.2)/.122,1.4/.122);l=u-1
   }
   oval(p[0],-p[1],a.radius,a.radius,wet?'#14191c':'#1b1d1f');wetPaper(g,p,ns,n,true);
   oval(100,-221,24,24,wet?'#182f39':'#727578');
   g.restore();
   if((right===2?[66]:[66,95,145]).includes(k)){g.beginPath();g.roundRect(x-cw/2+1.7,y-ch/2+1.7,cw-3.4,ch-3.4,3);stroke('#f0bc73',4.4)}
  }
 });return mini[key]
}
function numbers(s,n,x,right){
 txt(names[n],x-404,181,65,ink,true,'left',serif);
 txt(String(counts[n]),x+237,180,90,ink,true,'right',en);
 txt('/ 150',x+256,197,45,ink,false,'left',en);
 const m=mosaic(n,right);
 for(let row=0;row<10;row++){
  const u=smooth((s-.042*row)/.26);
  fade(u,()=>g.drawImage(m,0,row*ch,m.width,ch,x-m.width/2,262+row*ch+15*(1-u),m.width,ch))
 }
}
function summary(s,right){
 g.drawImage(paper,0,0);topLine('全部 150 组','打湿噜噜的次数   /   总组数',s/5);
 line(960,132,960,822,'#ffffff28',1.5);
 numbers(s,right-1,480,right);numbers(s,right,1440,right);
 const msg=right===1?'放一张纸还多打湿一次':'两张连铺，150 组都没打湿';
 const u=smooth((s-.53)/.36);
 fade(u,()=>center(msg,960,914+10*(1-u),64,ink,true,serif));
 for(const [x,c,t]of [[504,blue,'打湿'],[736,'#555b61','未打湿'],[981,amber,'回放组']]){
   if(t==='回放组'){g.beginPath();g.rect(x,1006,23,23);stroke(c,3)}else rect(x,1006,23,23,c);
   txt(t,x+40,1014,31,muted,false)
 }
 txt('每格一组',1219,1014,31,muted,false)
}
const lower=trials.map(a=>a.filter((o,i)=>o.water_peak<trials[0][i].water_peak).length);
if(counts.join()!=='4,5,0'||lower.join()!=='0,77,118')throw Error('Check figures before publication');
const medians=trials.map(a=>{
 const h=a.map(r=>r.water_peak).sort((a,b)=>a-b);
 return (h[74]+h[75])/2
});
const finalBowl=offscreen(460,310,()=>{
 g.translate(230,278);ceramic()
});
function replay(n,x,fr,u){
 const cut=cuts[4],t=stepAt(fr,cut.curve),i=t-116;
 const c=scenes[66][n],{raw,b,stride,ns,radius}=c;
 const pts=new Float32Array(b.buffer,b.byteOffset+8+t*4*stride,stride);
 if(fs.readSync(raw,buf,0,len,i*len)!==len)throw Error('summary tile');
 pen.putImageData(new ImageData(new Uint8ClampedArray(buf.buffer,buf.byteOffset,len),WW,HH),0,0);
 const wet=c.hit&&t>=c.first_step;
 g.save();g.translate(x,810-248*u);g.scale(1.345-.30*u,1.345-.30*u);
 g.drawImage(finalBowl,-230,-278);
 line(-164,-197,163,-197,'#d5dada70',1,[4,6]);
 avatar(g,100,-221,24,wet,(fr-cut.hit)/30);
 g.save();bowlShape(290);g.closePath();g.clip();
 g.drawImage(tile,-216,-320,432,320);g.restore();
 object(pts[0],-pts[1],radius);wetPaper(g,pts,ns,n);
 g.restore();
}
// Gold line enters on the pop. Its spring peaks in 0.213 s, then settles.
// Use continuous response rather than a sequence of fixed size steps.
function lastLine(fr){
 const t=(fr-215)/30;
 if(t<=0)return;
 const w=PI/.213,k=9.22;
 const err=Math.exp(-k*t)*(Math.cos(w*t)+(k/w)*Math.sin(w*t))*(1-smooth((t-.54)/.13));
 const caption='放两张纸巾才能保护你的噜噜';
 const lift=1003+32*err-7*Math.sin(PI*clamp(t/.42));
 fade(smooth(t/.108),()=>{
  g.translate(960,lift);
  g.scale(1-.65*err,1-.83*err);
  center(caption,0,0,54,amber,true,serif);
 });
 // A quick four-point glint at each end, one per bell attack.
 for(const [side,hit] of [[-1,55.43],[1,55.76]]){
  const age=(fr+1440)/30-hit;
  const amp=smooth((age+.065)/.09)*(1-smooth((age-.037)/.343));
  fade(amp,()=>{
   const u=clamp((age+.064)/.45);
   const halfWidth=caption.length*27*(1-.65*err);
   g.translate(960+side*(halfWidth+45+22*u),lift-1-11*u);
   g.rotate(side*(u-.35)*.46);
   const r=18*amp;
   oval(0,0,2.25*r,2.25*r,radial(0,0,2.25*r,[0,'#ffd78b73'],[1,'#ffba5700']));
   const a=.105*r,b=.275*r;
   g.beginPath();g.moveTo(0,-r);
   g.bezierCurveTo(a,-b,b,-a,r,0);
   g.bezierCurveTo(b,a,a,b,0,r);
   g.bezierCurveTo(-a,b,-b,a,-r,0);
   g.bezierCurveTo(-b,-a,-a,-b,0,-r);
   g.closePath();g.fillStyle='#ffdfa5';g.fill();
   oval(side*20,10,3.15*amp,3.15*amp,'#e9ba75');
   oval(-side*11,-16,1.7*amp,1.7*amp,'#fff4d7')
  })
 }
}

// An edge-lit champagne pedestal, 15 px past the last glyph.
function plinth(x,y,k,contact){
 if(k<=0)return;
 g.save();g.translate(x,y);g.scale(k,k);
 g.shadowColor='#000b';g.shadowBlur=8;g.shadowOffsetY=4;
 oval(0,5,31.5,5.9,'#423221');
 g.shadowColor='#0000';
 g.beginPath();g.moveTo(-32,0);g.lineTo(-32,4.3);g.bezierCurveTo(-32,13,32,13,32,4.3);g.lineTo(32,0);g.closePath();
 g.fillStyle=grad(-32,0,32,0,[0,'#a47843'],[.11,'#59402d'],[.28,'#cea260'],[.47,'#856342'],[.79,'#493422'],[.96,'#c19759'],[1,'#715129']);g.fill();
 oval(0,.5,32,6.3,'#fff0c3');
 oval(0,-.36,32,6.14,grad(-27,-4,26,4,[0,'#c29864'],[.30,'#fff0c6'],[.74,'#ebc288'],[1,'#b69362']));
 oval(0,-.65,30.3,5.38,grad(0,-6,0,5,[0,'#8b673e'],[.38,'#cba36c'],[1,'#eed5a5']));
 g.scale(1,.209);
 fade(contact,()=>oval(0,0,24,24,radial(0,0,24,[0,'#40200ccb'],[.45,'#6e381993'],[1,'#4a240a00'])));
 g.restore();
}
// Place the 3D frames in the caption strip. The pixels at the bottom edge
// clip the lower part of the mesh while the paws take its weight.
const little=new Map();
async function readPoses(){
 const files=csv('cache/little/motion.csv').slice(1);
 for(let row of files){
  const [id,x,y,dip]=row.map(Number);
  const path='cache/little/'+fmt(id)+'.png';
  if(fs.existsSync(path))little.set(id,{x,y,dip,img:await loadImage(path)});
 }
}
function greeting(i){
 if(i<0||i>=120)return;
 if(!little.has(i))throw Error('Missing pose '+i);
 const {x,y,dip,img}=little.get(i),t=i/30;
 const bump=(c,w)=>Math.exp(-Math.pow((t-c)/w,2));
 const arrive=smooth((t-.905)/.254);
 const k=arrive*(1+.08*bump(1.14,.065)-.015*bump(1.245,.048));
 const touch=smooth((t-1.731)/.23)*(1-.47*bump(2.09,.054));
 const base=1032+dip+7*(1-arrive);
 plinth(1359,base,k,touch);
 // A narrow specular flicker passes over the rim as it locks in place.
 fade(bump(1.165,.088),()=>{
  const s=1359-29+58*clamp((t-1.051)/.234);
  const d=(s-1359)/30;
  let h=base+6*Math.sqrt(1-d*d);
  oval(s,h,6,.86,'#fff6ce');oval(s,h,1.14,1.05,'#fffdf3');
 });
 // A little edge light beneath the fingers, clear of the type.
 fade(smooth((t-.22)/.19)*(1-smooth((t-1.35)/.18)),()=>{
  g.save();g.translate(1424,1078.7);g.scale(1,.17);
  oval(0,6,46,46,radial(0,6,46,[0,'#deba772b'],[1,'#92634200']));
  g.restore();
  line(1387,1078.95,1461,1078.95,grad(1387,0,1461,0,[0,'#f7e0a500'],[.19,'#eac28b99'],[.84,'#eac28b99'],[1,'#f7e0a500']),1.6);
 });
 g.save();
 g.imageSmoothingQuality='high';
 // The model is 4.34 units high, with an orthographic window of 5.2.
 // At 15 px per unit a standing pose is 65 px high beside the 54 px text.
 g.shadowColor='rgba(0,0,0,0.32)';g.shadowBlur=3;g.shadowOffsetY=1.8;
 g.drawImage(img,x-39,y-72,78,78);g.restore();
 // Two very short glints on the outward wave beats.
 for(const c of [2.635,3.091,3.543]){
  const w=clamp((t-c+.11)/.26);
  if(w<=0||w>=1)continue;
  g.save();g.translate(x+25.5+4*w,base-35.4-3*w);g.lineCap='round';
  fade(Math.sin(PI*w)*.88,()=>{
   line(0,-2.4,2.5,-5.45,amber,1.34);
   line(3,.54,6.66,-.54,amber,1.34);
  });g.restore();
 }
}
function ending(fr){
 const u=smooth((fr-138)/18);
 g.drawImage(paper,0,0);
 fade(1-smooth(u/.5),()=>{
  txt('同步回放',94,86,76,ink,true,'left',serif);
  txt('第 66 组',441,103,31,muted,false);
  txt('二维仿真   ·   组内落点和尺寸相同',1828,102,33,muted,false,'right')
 });
 fade(smooth((u-.48)/.52),()=>{
  txt('150 组溅水对比',94,86,74,ink,true,'left',serif);
  txt('本次二维仿真   ·   每种铺法 150 次',1828,102,33,muted,false,'right');
 });
 line(94,166,1826,166,'#ffffff47',1.5);
 const x0=100;
 fade(smooth((u-.71)/.29),()=>{
  txt('同步回放',x0,389,54,ink,true,'left',serif);
  txt('第 66 组',x0,462,28,muted,false);
  txt('水花峰值',x0,682,43,ink,true,'left',serif);
  txt('中位数',x0,741,32,muted,false);
  txt('打湿噜噜',x0,868,43,ink,true,'left',serif);
  line(94,604,1826,604,'#ffffff36',1.5);
  line(94,794,1826,794,'#ffffff22',1.3);
  line(94,938,1826,938,'#ffffff38',1.5);
 });
 const order=cuts[4].order;
 for(let i=0;i<3;i++){
   const x=(350+610*i)*(1-u)+(620+480*i)*u,n=order[i],col=n===2?amber:ink;
   if(i>0)line(x-(305-65*u),209,x-(305-65*u),925,'#ffffff22',1.1);
   center(names[n],x,270-35*u,67-11*u,col,true,serif);
   replay(n,x,fr,u);
   fade(smooth((u-.71)/.29),()=>{
    txt(medians[n].toFixed(1),x+54,693,79,col,true,'right',en);
    txt('mm',x+70,707,31,muted,false,'left',en);
    txt(String(counts[n]),x-12,864,77,col,true,'right',en);
    txt('次',x+8,875,37,muted,false)
   });
   fade(1-u,()=>center(['无遮盖','平铺   ·   102 mm','相连平铺   ·   204 mm'][n],x,919,38,muted,false));
 }
 lastLine(fr);
 greeting(fr-240);
}
function paint(f){
 g.save();
 if(closeUp){
  // Detail view is rendered from source, before 1080p downsampling.
  g.scale(4.6,4.6);g.translate(-1188,-921.3043478261);
  g.drawImage(paper,0,0);
  line(94,938,1826,938,'#ffffff38',1.5);
  center('噜噜',1257,1003,54,amber,true,serif);
  greeting(f-1680);
 }
 else if(f<120)drawIntro(g,f/30);
 else if(f<390)split(f,cuts[0]);
 else if(f<630)split(f,cuts[1]);
 else if(f<840)split(f,cuts[2]);
 else if(f<990)summary((f-840)/30,1);
 else if(f<1290)split(f,cuts[3]);
 else if(f<1440)summary((f-1290)/30,2);
 else ending(f-1440);
 g.restore()
}
async function main(){
 await avatar.prepare();
 if(process.argv.length>2 || Number(process.env.END||1800)>1680)await readPoses();
 if(trials.some(a=>a.length!==150))throw Error('Expected 150 matched conditions');
 if(process.argv.length>2){
  for(let n of process.argv.slice(2)){paint(+n);fs.writeFileSync('cache/f'+n+'.jpg',canvas.toBuffer('image/jpeg',95))}
  return;
 }
 for(let f=Number(process.env.START||0);f<Number(process.env.END||1800);f++){
  paint(f);
  if(!process.stdout.write(canvas.data()))await once(process.stdout,'drain');
  if(f%60===0)console.error('frame',f);
 }
}
main().catch(e=>{console.error(e);process.exit(1)})
