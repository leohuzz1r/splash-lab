/* Side-on seating animation, 1920 x 1080. Logical coordinates in pixels.
 * All artwork is generated here, with the same marker used in the flow view.
 * The leg and arm chains are solved in world space, with the feet planted. */
const avatar = require('./avatar.js');
const tau=2*Math.PI;
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>(x=clamp(x),x*x*(3-2*x));
const mix=(a,b,u)=>a+(b-a)*u;
const arc=(a,b)=>Math.atan2(b.y-a.y,b.x-a.x);
const p=(x,y)=>({x,y});
const plus=(u,x,y)=>p(u.x+x,u.y+y);
function ik(a,b,l,m,direction){
 const theta=arc(a,b),r=Math.min(l+m-.0001,Math.max(Math.abs(l-m)+.001,Math.hypot(b.x-a.x,b.y-a.y)));
 const alpha=theta+direction*Math.acos((r*r+l*l-m*m)/(2*r*l));
 return plus(a,l*Math.cos(alpha),l*Math.sin(alpha));
}
module.exports=function drawIntro(g,s){
 g.save();g.lineCap='round';g.lineJoin='round';
 function stops(z,a){let n=a.length-1;for(let i=0;i<=n;i++)z.addColorStop(i/n,a[i]);return z}
 function grad(x,y,u,v,...a){return stops(g.createLinearGradient(x,y,u,v),a)}
 function radial(x,y,r,...a){return stops(g.createRadialGradient(x,y,0,x,y,r),a)}
 function fill(c){g.fillStyle=c;g.fill()}
 function pen(c,w){g.lineWidth=w;g.strokeStyle=c;g.stroke()}
 function box(x,y,w,h,r,c){g.beginPath();g.roundRect(x,y,w,h,r);fill(c)}
 function oval(x,y,a,b,c,rot=0){g.beginPath();g.ellipse(x,y,a,b,rot,0,tau);fill(c)}
 function line(x,y,u,v,c,w=2){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);pen(c,w)}
 function path(x,y,...pieces){g.beginPath();g.moveTo(x,y);
  for(let el of pieces)if(el.length===2)g.lineTo(...el);else if(el.length===4)g.quadraticCurveTo(...el);else g.bezierCurveTo(...el)}
 function layer(x,y,t,fn){g.save();g.translate(x,y);g.rotate(t);fn();g.restore()}
 function alpha(a,fn){g.save();g.globalAlpha*=clamp(a);fn();g.restore()}
 function marker(x,y,r){g.save();avatar(g,x,y,r,0);g.restore()}
 function word(str,x,y,size,c,weight=700){g.font=weight+' '+size+'px "Noto Sans CJK SC"';g.fillStyle=c;g.textAlign='left';g.textBaseline='middle';g.fillText(str,x,y)}
 const sit=smooth((s-.18)/1.43);
 const contact=Math.sin((s-1.61)*19.2)*Math.exp(-Math.max(0,s-1.61)*8)*(s>=1.61?1:0);
 const reveal=smooth((s-1.96)/.62);
 const phi=(.028+.151*sit+.386*Math.pow(Math.sin(Math.PI*clamp((s-.02)/1.91)),2.2))-.034*contact;
 const hip=p(1542-219*Math.pow(sit,1.16),476+214*sit+2.6*contact);
 const body=(x,y)=>plus(hip,x*Math.cos(phi)-y*Math.sin(phi),x*Math.sin(phi)+y*Math.cos(phi));
 const front=p(1562,912),back=p(1591,902);
 const leg=(far)=>{
  const A=plus(hip,far?9:0,far?-4:0),B=far?back:front,K=ik(A,B,226,218,-1);
  return {A,B,K};
 };
 const legN=leg(false),legF=leg(true);
 function room(){
  box(0,0,1920,1080,0,grad(0,0,1920,0,'#0e1012','#16171a','#1c1e21','#17191b'));
  box(670,0,1250,1080,0,radial(1445,467,781,'#64605a','#3e3f41b5','#17181a00'));
  g.save();g.beginPath();g.rect(755,0,1165,894);g.clip();
  for(let i=0;i<4;i++){
    let x=1220+251*i;
    box(760,0,1170,898,0,grad(x,0,x+266,99,'#f8f6e700','#f8f6e700','#f8f6e70c','#fff9e615','#f8f6e70e','#f8f6e700','#f8f6e700'));
  }
  box(756,0,650,894,0,grad(755,0,1405,0,'#17191b','#17191b00','#17191b00'));
  g.restore();
  box(775,894,1145,186,0,radial(1402,912,615,'#424447','#282a2c','#10101200'));
  line(966,894,1920,894,'#dee1df10',1.4);
  g.save();g.translate(1368,949);g.scale(1,.132);
  oval(0,0,502,502,radial(0,0,502,'#09090aee','#10111275','#090d1100'));g.restore();
  oval(1227,951,180,10,'#07090abd');oval(1580,951,135,7,'#010306bd');
 }
 function porcelain(){
  // Back of the toilet, trap and pedestal.
  const pearl=grad(1085,0,1480,0,'#727b83','#c0c9d0','#f4fbfc','#e1f4f9','#c5dbe7');
  box(1085,724,125,147,21,grad(1085,0,1210,0,'#688da0','#bad7df','#61879a'));
  path(1084,729,[1084,905],[1084,918,1064,918,1064,942],[1064,947,1072,950],[1384,950],
    [1398,950,1398,938,1387,926],[1369,900,1340,903,1359,862],[1377,788],[1084,729]);
  fill(grad(1084,900,1360,910,'#82888f','#d6d9dd','#b1b8bf','#e4f0f6'));
  box(1067,938,327,9,4,grad(1067,0,1394,0,'#9ababf','#effbfd','#d6d9dd'));
  path(1114,744,[1150,821,1178,871,1257,883],[1328,894,1352,887,1364,866],[1357,891,1382,921,1384,924],[1299,906,1204,910,1175,874],[1144,840,1130,812,1114,744]);fill('#49738455');
  path(1050,545,[1050,537,1062,534],[1141,534],[1156,536,1157,552],[1150,723],[1149,741,1129,743],[1081,743],[1067,741,1065,724],[1050,545]);
  fill(grad(1050,0,1156,0,'#8e979e','#d4e9ee','#e8f2f5','#c0dae3','#878b91'));
  box(1046,532,115,17,7,grad(0,532,0,549,'#fafdff','#c0dce9','#97b9c9'));
  box(1068,526,34,7,3,'#a7bcc9');line(1071,527,1100,527,'#ecf5f6',2);
  line(1060,551,1149,551,'#7498a85f',2);
  // Raised lid behind the seated person.
  layer(1182,741,-.061,()=>{
   box(-11,-296,22,290,9,grad(-11,0,11,0,'#c3dfe9','#edf8fb','#a6bdcf'));
   line(8,-277,8,-8,'#c2d6e1',3);
  });
  path(1106,757,[1495,757],[1492,820,1440,882,1349,884],[1226,891,1181,854,1144,798],[1106,790,1106,757]);
  fill(pearl);
  g.save();g.clip();box(1090,750,410,144,0,grad(0,750,0,890,'#497e99b8','#f7ffff00','#c7d4e011','#6c91a79e'));g.restore();
  line(1134,775,1472,775,'#f7fcff9b',3);
  box(1081,750,416,19,7,grad(0,750,0,769,'#ffffff','#d1e3e9','#97b9c8'));
  box(1186,743,24,10,3,'#68899c');box(1452,744,19,9,4,'#95b2be');
  box(1176,735,315,13,7,grad(0,735,0,748,'#faffff','#edfafc','#b1cfdf'));
  line(1194,738,1475,738,'#ffffffad',2.2);
  if(sit>.3)alpha((sit-.3)/.7,()=>oval(1344,737,105,4,'#162a4544'));
 }
 function shoes(B,far){
  layer(B.x,B.y,0,()=>{
   box(-18,-34,36,50,9,far?'#996b37':'#dba587');
   line(-16,-11,17,-11,far?'#493337':'#e2ac87',4);
   path(-27,-6,[-12,-1,12,-7,21,-14],[27,-17,31,-14,37,-7],[47,4,63,7,78,9],[99,11,101,18,96,32],[-30,32],[-35,17,-31,3,-27,-6]);
   fill(far?'#7b9cb0':grad(0,-14,0,33,'#d3e8ee','#f1f9fc','#b9ced7'));
   path(-28,17,[-22,1,-3,4,5,10],[21,22,32,20,55,22],[31,28,-28,28]);fill(far?'#577382':'#9fbccd');
   if(!far){
    line(26,2,36,-3,'#698aa4',3);line(35,8,45,3,'#698aa4',3);line(46,12,55,8,'#698aa4',3);
    path(-5,6,[7,8,17,10,25,17],[-6,13,-5,6]);fill('#7e7367');
   }
   box(-32,25,130,14,6,far?'#344f68':'#7ba3b6');
   box(-32,23,132,12,5,far?'#7896a8':'#e7f8ff');
  })
 }
 function trousers({A,B,K},far){
  shoes(B,far);
  layer(K.x,K.y,arc(K,B),()=>{
   path(-3,-34,[41,-35,86,-27,182,-25],[190,-25,194,-21,194,-16],
    [194,24],[187,29,180,30],[126,29,77,40,28,36],[-8,36,-39,12,-34,-9],[-31,-25,-22,-34,-3,-34]);
   fill(far?'#212127':grad(0,-35,0,37,'#57575d','#42454b','#383a41','#1c1f23'));
   line(189,-22,189,25,far?'#263c51':'#656970',3);
   if(!far){path(126,-18,[142,-12,160,6,174,24],[152,19,138,0,126,-18]);fill('#1c202578');}
  });
  const a=arc(A,K);
  layer(A.x,A.y,a,()=>{
   path(-20,-37,[20,-56,100,-42,193,-36],[233,-36,255,-28,259,-5],
    [264,23,239,35,220,35],[164,32,94,42,52,46],[12,49,-39,56,-47,15],[-54,-13,-44,-32,-20,-37]);
   fill(far?'#252629':grad(0,-44,0,47,'#61636a','#494b51','#393c42','#25262c'));
   if(!far){
    path(6,7,[94,7,151,10,206,11]);pen('#7a7f824d',2);
    path(40,-31,[37,-18,29,10,21,16]);pen('#24385299',3);
    path(189,-28,[208,-14,223,-10,243,-4],[217,-5,206,-7,189,-28]);fill('#1b345841');
    path(199,13,[215,10,219,19,222,30],[202,18,199,13]);fill('#172e4b77');
   }
  });
 }
 function head(){
  const point=body(3,-324),turn=.016+phi*.33+.055*contact;
  const pony=.15+.10*Math.sin(3.7*s)+.17*Math.sin(4*s-.6)*Math.sin(Math.PI*clamp(s/1.9))+.19*contact;
  layer(point.x,point.y,turn,()=>{
   const blink=.94*Math.exp(-((s-1.68)**2)/.0027)+.98*Math.exp(-((s-3.34)**2)/.0018);
   // High loosely tied ponytail with soft secondary motion.
   layer(-54,-41,pony-turn*.25,()=>{
    path(3,1,[-29,-35,-61,-17,-56,46],[-52,100,-77,144,-105,142],[-78,151,-52,140,-39,121],[-19,90,-30,31,-4,16],[4,3]);
    fill(grad(-69,50,-12,49,'#332922','#181515','#372b23','#151313'));
    path(0,0,[-28,-34,-63,-14,-58,42],[-53,99,-76,136,-94,141]);pen('#e4be9175',1.4);
    path(-13,-1,[-47,-8,-48,11,-49,44],[-47,86,-64,113,-75,124],[-41,100,-50,27,-28,12]);fill('#62504677');
    path(-7,7,[-45,27,-6,109,-60,138]);pen('#211c1b',1.8);
    path(-12,5,[-32,27,-35,53,-34,72]);pen('#fdd9a630',1.8)
   });
   path(-38,-24,[-15,-67,47,-58,45,-17],[44,-8,42,-4,47,2],[56,12,57,13,47,15],
    [44,18,44,24,41,29],[38,40,38,49,27,48],[12,47,-7,37,-22,20],[-34,10,-40,-6,-38,-24]);
   fill(grad(-22,49,34,-29,'#ba6747','#e19a72','#f7c69d','#ffddb5'));
   oval(23,19,19,10,radial(23,19,18,'#f1797473','#f1797400'),-.15);
   path(-48,-38,[-77,19,-39,29,-34,58],[-22,48,-9,41,-8,21],[3,-2,28,-5,33,-32],[44,-25,44,-21,45,-14],[51,-23,47,-57,18,-64],[-12,-72,-37,-58,-48,-38]);
   fill(grad(-36,-58,12,37,'#5b4232','#241a17','#211b1b','#151213'));
   path(-48,-39,[-35,-64,12,-83,35,-50]);pen('#ffe1bd7d',1.65);
   path(-49,-30,[-16,-49,-1,-66,28,-48],[6,-52,-10,-31,-49,-30]);fill('#916e533d');
   path(-45,-20,[-23,-11,11,-33,26,-43]);pen('#96684665',2.4);
   path(26,-49,[38,-30,20,-18,-1,-7],[-23,9,-25,23,-23,40],[-31,14,-16,-3,-6,-12],[14,-27,17,-31,26,-49]);fill('#372821');
   path(36,-38,[43,-14,21,-10,17,13],[14,22,20,24,18,34]);pen('#2d201a',1.7);
   path(-49,-44,[-55,-36,-55,-27,-59,-24]);pen('#c2985d',5);
   oval(-10,10,9,13,grad(-14,-2,-8,22,'#f6bd93','#d78867'),-.24);
   path(-14,7,[-9,2,-5,6,-8,13]);pen('#ba6953aa',2);
   oval(-9,21,5.5,5.5,radial(-10,19,9,'#fffcea','#ecd096','#a06743'));
   path(22,-11,[30,-16,33,-12,38,-12]);pen('#58362a',2.6);
   let h=1-blink;
   oval(33,1,4.4,6*h,'#312123');
   path(24,-5*h,[30,1-7*h,37,1-4*h]);pen('#2d2020',2.7);
   if(h>.4)oval(34,-1,1.2,1.2,'#fff');
   path(29,24-1.3*sit,[35,27,38,24,43,24],[39,30,36,31,29,24-1.3*sit]);fill('#9f3b37');
   path(37,27,[39,28,41,27]);pen('#f58c83',1.5)
  })
 }
 function shirt(){
  layer(hip.x,hip.y,phi,()=>{
   box(-21,-310,45,85,17,grad(0,-290,9,-240,'#b76646','#e8a478','#ffcc9f'));
   path(-31,-254,[-72,-242,-66,-209,-62,-170],[-56,-126,-39,-93,-59,-37],[-63,-25,-46,-14,-33,-13],
    [9,-11,52,-12,58,-23],[47,-64,39,-94,61,-145],[70,-169,62,-203,41,-234],[35,-245,28,-247,23,-252],[0,-234,-11,-241,-31,-254]);
   fill(grad(-63,-122,65,-143,'#aaa79c','#d2cfc7','#f2ece4','#fffaf1'));
   path(-47,-33,[-38,-53,-36,-92,-48,-148],[-15,-68,-38,-46,-47,-33]);fill('#7077834d');
   path(56,-31,[21,-17,-21,-38,-49,-24],[-15,-44,28,-23,56,-31]);fill('#7166536a');
   path(-25,-256,[-8,-246,12,-241,22,-251],[33,-237,37,-228,39,-213],[7,-234,-9,-216,-26,-236],[-25,-256]);fill('#f8f1e6');
   path(-26,-236,[0,-214,11,-240,39,-213]);pen('#b7ada6',1.7);
   path(39,-213,[60,-182,63,-167,54,-141]);pen('#c5c2b8',2);
   oval(53,-183,3,3,'#b69371');oval(58,-158,3,3,'#b69371');
   path(-56,-27,[12,-22,44,-30,54,-31],[56,-17],[-12,-8,-50,-13,-56,-17],[-56,-27]);fill('#373435');
   box(37,-32,15,16,2,'#c8af84');box(40,-29,8,10,1,'#373435');
  })
 }
 function arm(far){
   const K=far?legF.K:legN.K,A=body(far?24:-8,far?-216:-218);
   // The wrist reaches toward the knee early enough to avoid the thigh.
   let t=smooth((s-.28)/1.27);
   const wrist=p(mix(A.x+(far?67:56),K.x-34+Number(far)*8,t),mix(A.y+240,K.y-51,t));
   let angle=arc(A,wrist),r=Math.hypot(A.x-wrist.x,A.y-wrist.y);
   if(r>254){wrist.x=A.x+Math.cos(angle)*254;wrist.y=A.y+Math.sin(angle)*254}
   let E=ik(A,wrist,133,123,1);
   const skin=far?'#948c87':grad(A.x-26,A.y,E.x+28,E.y+10,'#a6a39a','#d5d0c8','#f4eee6');
   line(A.x,A.y,E.x,E.y,skin,49);
   layer(E.x,E.y,arc(E,wrist),()=>{
     path(-6,-20,[19,-27,67,-18,119,-13],[138,-12,139,15,117,14],[81,13,57,19,27,22],[-2,26,-23,24,-24,2],[-23,-15,-13,-20,-6,-20]);
     fill(far?'#c5744a':grad(0,-22,0,23,'#ffc18c','#eda36c','#d28451'));
     path(-16,-24,[14,-27,46,-20,74,-20],[77,20],[34,22,-4,30,-21,24],[-37,9,-27,-21,-16,-24]);
     fill(far?'#968f83':grad(0,-25,0,25,'#fffaf1','#e3ded4','#d3cfc7','#948f8a'));
     box(59,-24,24,47,4,far?'#aba495':grad(0,-26,0,25,'#efe9df','#fffaf1','#c1b8b0'));
     if(!far){
      line(61,-20,61,21,'#bfb4a8',1.4);oval(74,14,2.7,2.7,'#b8ab99');
      box(97,-16,9,32,3,grad(0,-16,0,16,'#8b6847','#f5dba3','#8e683f'));
      oval(101,1,11,10,'#d8b57d');oval(101,1,8,8,'#25272b');line(98,-3,101,1,'#f7e5c7',1);line(101,1,105,2,'#f7e5c7',1)
     }
   });
   layer(wrist.x,wrist.y,mix(1.20,.15,t),()=>{g.scale(.95,.83);
    path(-8,-13,[1,-12,13,-17,27,-14],[45,-12,60,-2,61,5],[62,10,58,12,54,10],
    [61,15,56,20,50,18],[47,22,41,20,37,17],[26,12,9,15,-7,13]);
    fill(far?'#c77b54':grad(15,-14,21,16,'#ffbe82','#ef9d68','#d2885a'));
    if(!far){path(32,-2,[44,0,51,6,55,10]);pen('#c8764e',1.4);path(29,6,[38,6,45,12,50,17]);pen('#bd6e4e',1.5)}
   });
   layer(A.x,A.y,arc(A,E),()=>{
    path(-5,-32,[31,-35,56,-29,116,-27],[129,-23,127,11,136,27],[53,38,21,40,-8,36],
      [-56,31,-52,-24,-5,-32]);
    fill(far?'#948e85':grad(0,-34,0,38,'#fffaf2','#ebe6dc','#ded9d0','#c3bdb3'));
    path(109,-24,[122,-18,129,-8,133,19]);pen('#b8afa580',2.2);path(87,29,[111,28,125,15,132,22]);pen('#ac9e9045',2.4);
   });
 }
 function section(){
  if(reveal<=0)return;
  const x=1328,y=779;
  g.save();g.beginPath();g.rect(x-195*reveal,721,390*reveal,191);g.clip();
  path(1167,767,[1458,767],[1447,829,1415,867,1366,868],[1305,869],[1242,868,1194,822,1167,767]);
  fill(grad(0,768,0,869,'#29323a','#41505b','#213139'));
  g.save();g.clip();
  let level=828;path(1156,level,[1224,level+3,1264,level-3,1329,level],[1390,level+3,1421,level-2,1468,level],[1471,888],[1147,890]);
  fill(grad(0,826,0,874,'#b3dfec','#6b9caf','#346886'));
  line(1170,level,1462,level,'#ccfcffcd',2);
  box(1180,760,288,96,0,radial(x,y,55,'#ffffff61','#a7d9ff38','#e2a72b00'));g.restore();
  // Optical window in the seat, with the marker just below its upper surface.
  box(1205,741,253,28,3,'#353c44');
  line(1207,740,1458,740,'#f9ffffd9',2);
  g.restore();
  const u=smooth((s-1.97)/.38);
  if(u>0){
    oval(x,y,55,55,radial(x,y,55,'#fff3da3c','#008afa1f','#ffd24e00'));
    marker(x,y,(34+2*Math.sin((s-2.18)*14)*Math.exp(-Math.max(0,s-2.18)*5))*u);
  }
 }
 room();porcelain();
 trousers(legF,true);arm(true);trousers(legN,false);shirt();head();arm(false);
 section();
 const x=111;
 g.textAlign='left';g.textBaseline='middle';
 function serif(t,x,y,c,z){g.font='700 '+z+'px "Noto Serif CJK SC"';g.fillStyle=c;g.fillText(t,x,y)}
 const rise=(off)=>18*(1-smooth((s-off)/.65));
 word('你问，',x+2,254+rise(0),62,'#ded8ce',400);
 serif('一张卫生纸能不能',x,412+rise(.07),'#f5f3ee',105);
 serif('挡住',x,570+rise(.14),'#f5f3ee',105);
 serif('波塞冬之吻？',x+212,570+rise(.14),'#eac590',105);
 const v=smooth((s-1.95)/.5);
 if(v>0)alpha(v,()=>{
    marker(x+37,780,42);
    word('水碰到噜噜，记一次',x+109,776,43,'#dad9d7',400);
    let u=smooth((s-2.12)/.67);line(661,779,661+u*622,779,'#eac590b0',1.7);oval(661,779,4,4,'#ecd0a6');
 });
 g.restore()
}
