// The action is read from solver dumps. Only the porcelain, light and typography are drawn here.
const fs = require('fs'), {once} = require('events'),
      {createCanvas, ImageData} = require('@napi-rs/canvas');
const W = 1080, H = 1800, PI = Math.PI, canvas = createCanvas(W, H), g = canvas.getContext('2d');
const WW = 1200, HH = 1050, len = 4 * WW * HH, buf = Buffer.allocUnsafe(len),
      tile = createCanvas(WW, HH), pen = tile.getContext('2d');
const accent = '#9eeaf1', white = '#f5fbfd', muted = '#a7c1cf', amber = '#ffc680';
const seq = ['02', '00'], names = ['不铺纸', '一张纸', '两张相连'], K = 1.55;
const cn = 'Noto Sans CJK SC', en = 'DejaVu Sans';
const cases = seq.map(id => [0, 1, 2].map(n => {
  let src = 'work/main-' + id + '-' + n, b = fs.readFileSync(src + '.bin');
  let raw = fs.openSync('work/' + id + '-' + n + '.rgba', 'r'), np = b.readInt32LE(0),
      ns = b.readInt32LE(4), stride = 2 * (1 + np + ns);
  let a = fs.readFileSync(src + '.csv', 'utf8')
              .trim()
              .split('\n')
              .slice(1)
              .map(l => l.split(',').map(Number));
  let mx = 0, tm = 0, track = a.map(([t, _, z]) => {
    if (t >= 0 && z > mx) {
      tm = t;
      mx = z
    }
    return mx
  });
  if (b.length !== 8 + 291 * stride * 4 || fs.fstatSync(raw).size !== 291 * len)
    throw Error('missing frames');
  return {
    b, raw, np, ns, stride, a, mx, tm, track
  }
}));
const nums =
    fs.readFileSync('main.csv', 'utf8').trim().split('\n').slice(1).map(l => l.split(',').map(Number));
let higher = 0, lower = 0;
for (let i = 0; i < nums.length; i += 3) {
  if (nums[i + 1][4] > nums[i][4]) higher++;
  if (nums[i + 1][4] < nums[i][4]) lower++
}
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
function shape() {
  g.beginPath();
  g.moveTo(-188, -182);
  g.lineTo(188, -182);
  g.lineTo(188, -165);
  g.bezierCurveTo(179, -64, 126, 5, 85, 16);
  g.quadraticCurveTo(73, 20, 49, 20);
  g.lineTo(-49, 20);
  g.quadraticCurveTo(-73, 20, -85, 16);
  g.bezierCurveTo(-126, 5, -179, -64, -188, -165);
  g.closePath()
}
function inside() {
  let a = Math.sqrt(68 * 180);
  g.beginPath();
  g.moveTo(-56 - a, -180);
  g.quadraticCurveTo(-56 - a / 2, 0, -56, 0);
  g.lineTo(56, 0);
  g.quadraticCurveTo(56 + a / 2, 0, 56 + a, -180);
  g.closePath()
}
function shine(x1, x2) {
  return grad(
      x1, 0, x2, 0, [0, '#a1bccd'], [.05, '#f7fcff'], [.17, '#d3e0e7'], [.46, '#f9fcff'],
      [.80, '#bad0dc'], [.91, '#f5fcff'], [1, '#90aab8'])
}
function shell() {
  g.save();
  g.shadowColor = '#000b';
  g.shadowBlur = 15;
  g.shadowOffsetY = 11;
  shape();
  g.fillStyle = shine(-190, 190);
  g.fill();
  g.restore();
  shape();
  g.fillStyle = grad(
      0, -180, 0, 21, [0, '#41648466'], [.10, '#1d40584d'], [.22, '#e8f8ff55'], [.7, '#a6c5df0d'],
      [.95, '#b1ceda33'], [1, '#405f70bf']);
  g.fill();
  inside();
  g.fillStyle = grad(
      -168, 0, 168, 0, [0, '#90b4c4'], [.06, '#294c5f'], [.25, '#102c40'], [.50, '#071929'],
      [.75, '#102c40'], [.94, '#294c5f'], [1, '#90b4c4']);
  g.fill();
  inside();
  g.fillStyle = grad(0, -183, 0, -88, [0, '#041321'], [.25, '#04132199'], [1, '#22779c11']);
  g.fill();
  // Front edge painted over the fluid below.
  // Cut section of rolled porcelain rim and seat, on both sides of the bowl.
  for (let s of [-1, 1]) {
    g.save();
    g.scale(s, 1);
    g.beginPath();
    g.roundRect(157, -187, 36, 17, 5);
    g.fillStyle =
        grad(0, -187, 0, -170, [0, '#f6ffff'], [.39, '#f8ffff'], [.8, '#bbd0dc'], [1, '#7f97ab']);
    g.fill();
    g.beginPath();
    g.roundRect(172, -191, 11, 4, 1.2);
    g.fillStyle = '#9bb6c3';
    g.fill();
    g.beginPath();
    g.roundRect(153, -204, 45, 13, 6);
    g.fillStyle = grad(0, -204, 0, -191, [0, 'white'], [.4, '#ecf6fb'], [1, '#93aab7']);
    g.fill();
    g.restore();
  }
}
function porcelainReflection() {
  for (let side of [-1, 1]) {
    g.save();
    g.scale(side, 1);
    g.beginPath();
    g.moveTo(166.63, -180);
    g.quadraticCurveTo(111.32, 0, 56, 0);
    g.lineWidth = 2.4;
    g.strokeStyle = '#eaffffb0';
    g.stroke();
    g.beginPath();
    g.moveTo(168, -180);
    g.quadraticCurveTo(112, 1, 56, 1);
    g.lineWidth = .9;
    g.strokeStyle = '#13526666';
    g.stroke();
    g.restore()
  }
  line(-56, 0, 56, 0, '#cdeefe', 1.3);
}
function object(x, y, r) {
  g.save();
  g.translate(x, y);
  g.scale(1, 1.32);
  oval(
      0, 0, r, r,
      radial(
          -.39 * r, -.48 * r, 1.54 * r, [0, '#ffe2ac'], [.18, '#ffb35b'], [.46, '#eb712d'],
          [.76, '#a43416'], [.88, '#722216'], [.975, '#e0a172'], [1, '#ffe6c7']));
  oval(-r * .4, -r * .64, r * .13, r * .065, '#fffadca5');
  g.restore()
}
function water(c, t, k, zero, n) {
  const {raw, b, stride, ns} = c;
  let p = new Float32Array(b.buffer, b.byteOffset + 8 + 4 * stride * (t + 30), stride);
  if (fs.readSync(raw, buf, 0, len, (30 + t) * len) !== len) throw Error('tile');
  pen.putImageData(new ImageData(new Uint8ClampedArray(buf.buffer, buf.byteOffset, len), WW, HH), 0, 0);
  g.imageSmoothingEnabled = true;
  g.imageSmoothingQuality = 'high';
  // Clip the cosmetic edge kernel to the analytic wetted section.
  g.save();
  g.beginPath();
  let v = Math.sqrt(68 * 350);
  g.moveTo(-56 - v, -350);
  g.quadraticCurveTo(-56 - v / 2, 0, -56, 0);
  g.lineTo(56, 0);
  g.quadraticCurveTo(56 + v / 2, 0, 56 + v, -350);
  g.closePath();
  g.clip();
  g.drawImage(tile, -200, -350, 400, 350);
  g.restore();
  object(p[0] - 200, -p[1], 17);
  if (ns) {
    g.save();
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.beginPath();
    for (let j = 1; j <= ns; j++) {
      if (j === 1)
        g.moveTo(p[2 * j] - 200, -p[2 * j + 1]);
      else
        g.lineTo(p[2 * j] - 200, -p[2 * j + 1])
    }
    g.strokeStyle = '#3d301fbd';
    g.lineWidth = 4.6;
    g.stroke();
    g.strokeStyle = '#fff4c6';
    g.lineWidth = 3.2;
    g.stroke();
    if (n === 2) {
      let a = 1 + Math.floor((ns - 1) / 2);
      oval(p[2 * a] - 200, -p[2 * a + 1], 1.7, 1.7, '#ffac5e')
    }
    g.restore();
  }
  porcelainReflection();
}
function panel(top, n, c, t, close) {
  const k = close ? 2.92 : K, baseline = close ? top + 581 : top + 478, zero = baseline - 100 * k;
  g.save();
  clip(0, top + 1, W, 530);
  rect(0, top, W, 532, radial(540, top + 289, 619, [0, '#16364b'], [.64, '#0b2030'], [1, '#061420']));
  g.save();
  g.translate(540, baseline);
  g.scale(k, k);
  if (!close) {
    oval(0, 26, 163, 6, '#030a1470');
  }
  shell();
  water(c, t, k, zero, n);
  g.restore();
  if (close) {
    rect(0, top, 218, 532, grad(0, 0, 218, 0, [0, '#04121fee'], [1, '#05142100']));
    rect(862, top, 218, 532, grad(862, 0, 1080, 0, [0, '#05142100'], [1, '#04121fee']));
  }
  let val = c.track[30 + t], col = n === 1 ? amber : white;
  const pos = close ? top + 75 : top + 134;
  txt(names[n], 39, pos, n === 2 ? 40 : 43, col);
  if (!close) {
    // Thin references only span the central measuring zone.
    line(540 - 80 * k, zero, 540 + 80 * k, zero, '#c0fbffa8', 1.6, [9, 8]);
  }
  if (t >= 1) {
    let py = zero - val * k;
    if (close || val >= 3) {
      line(540 - 80 * k, py, 540 + 80 * k, py, n === 1 ? '#ffd597ce' : '#ddf6ff9d', 2, [7, 6]);
      line(540 + 80 * k, py, 552 + 80 * k, py, col, 4);
    }
  }
  txt(String(Math.round(val)), 1042, pos - 3, 58, col, true, 'right', en);
  txt('mm', 1040, pos + 51, 27, '#c0d7e5', false, 'right', en);
  g.restore();
}
function paint(f) {
  let sector = Math.floor(f / 180), phase = f % 180, close = sector === 2, j = sector === 1 ? 1 : 0;
  let t = close ? Math.round((phase - 24) * 1.15) : Math.min(260, Math.round((phase - 18) * 5 / 3));
  rect(0, 0, W, H, '#06131f');
  for (let i = 0; i < 3; i++) panel(122 + 533 * i, i, cases[j][i], t, close);
  txt(close ? (phase < 121 ? '一张纸，有时反而溅得更高' : '换细网格，部分结果反转') :
              '铺一张纸，水花就小了？',
      38, 57, close ? 49 : 57, white);
  txt(close ? '慢放 · 14 mm' : '落点偏移 ' + (j ? 2 : 14) + ' mm', 1041, 61, 34, accent, true, 'right');
  line(0, 120, W, 120, '#294152', 2);
  if (close) {
    txt('主网格 · 单张 vs 不铺', 39, 1759, 32, muted, false);
    txt(higher + ' 组更高    ' + lower + ' 组更低', 1040, 1758, 39, white, true, 'right');
  } else {
    txt('二维模拟   /   中央水花峰值', 40, 1757, 32, muted, false);
    txt((t > 0 ? '+' : '') + t + ' ms', 1040, 1756, 38, white, true, 'right', en)
  }
}
async function main() {
  if (process.argv.length > 2) {
    for (const n of process.argv.slice(2)) {
      paint(+n);
      fs.writeFileSync('work/still' + n + '.png', canvas.toBuffer('image/png'))
    }
    return;
  }
  for (let f = 0; f < 540; f++) {
    paint(f);
    if (!process.stdout.write(canvas.data())) await once(process.stdout, 'drain');
    if (f % 60 === 0) console.error('frame', f);
  }
}
main().catch(e => {
  console.error(e);
  process.exit(1)
})
