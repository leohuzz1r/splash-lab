// 2-D grid projection with FLIP/PIC particles and a flexible surface strip.
// Units are mm and ms. 1 mm/ms = 1 m/s. Unit mass per unit fluid area.
#include <vector>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <array>
#include <cassert>
using namespace std;
using F = float;
struct P {
  F x = 0, y = 0;
  P operator+(P b) const { return {x + b.x, y + b.y}; }
  P operator-(P b) const { return {x - b.x, y - b.y}; }
  P operator*(F f) const { return {x * f, y * f}; }
  P &operator+=(P b) {
    x += b.x;
    y += b.y;
    return *this;
  }
  P &operator-=(P b) {
    x -= b.x;
    y -= b.y;
    return *this;
  }
};
F dot(P a, P b) { return a.x * b.x + a.y * b.y; }
F mag(P a) { return sqrtf(dot(a, a)); }
const F W = 400, H = 350, D = 100, g = .00981f, PI = 3.14159265359f;
F speed = sqrtf(2 * g * 230), xoff = 0, dy = 94, h = 2.5f, dt = .5f, blend = .022f, interval = 1;
F R = 22;
const F aspect = 1.32f;
vector<char> fixedCell;
// Radius of the curved bowl at height y, and its inverse graph.
F bowl(F y) { return 56.f + sqrtf(68.f * max(y, 0.f)); }
F floorAt(F x) {
  F dx = max(fabsf(x - W * .5f) - 56.f, 0.f);
  return dx * dx / 68.f;
}
int n = 0, nx, ny, sz;
bool still = false, uncoupled = false;
const int air = 0, fluid = 1, solid = 2;
vector<int> state;
vector<F> u, v, wu, wv, beforeu, beforev, den, pres, diag, div0, tx, ty;
vector<P> xp, vp, paper, pv;
P ball, bc;
F paperLen, dl;
int id(int i, int j) { return i + j * nx; }
void drop(F t, P &b, P &c) {
  F end = 2 * dy / speed;
  b = {W * .5f + xoff, D + aspect * R};
  c = {0, -speed};
  if (still) {
    b.y = 288;
    c.y = 0;
    return;
  }
  if (t <= 0) {
    b.y -= speed * t + .5f * g * t * t;
    c.y -= g * t;
  } else if (t >= end) {
    b.y -= dy;
    c.y = 0;
  } else {
    F r = PI * t / end;
    b.y -= dy * (t / end + sinf(r) / PI);
    c.y = -speed * .5f * (1 + cosf(r));
  }
}
struct Stencil {
  int k;
  F a, b, c, d;
};
inline Stencil weights(F x, F y) {
  int i = int(x), j = int(y);
  F f = x - i, s = y - j;
  return {id(i, j), (1 - f) * (1 - s), f * (1 - s), (1 - f) * s, f * s};
}
inline void splat(vector<F> &a, const Stencil &w, F m) {
  int k = w.k;
  a[k] += w.a * m;
  a[k + 1] += w.b * m;
  a[k + nx] += w.c * m;
  a[k + nx + 1] += w.d * m;
}
inline F val(const vector<F> &a, const Stencil &w) {
  int k = w.k;
  return a[k] * w.a + a[k + 1] * w.b + a[k + nx] * w.c + a[k + nx + 1] * w.d;
}
inline Stencil U(P x) { return weights(x.x / h + 1, x.y / h + .5f); }
inline Stencil V(P x) { return weights(x.x / h + .5f, x.y / h + 1); }
inline P velocity(P a) { return {val(u, U(a)), val(v, V(a))}; }
void extrapolate(vector<F> &a, vector<F> &w, int levels) {
  // Extend MAC velocity through the free surface. w>0 marks a valid face.
  for (int r = 0; r < levels; r++) {
    for (int j = 1; j < ny - 1; j++)
      for (int i = 1; i < nx - 1; i++) {
        int k = id(i, j);
        if (w[k] > 0)
          continue;
        F s = 0;
        int cnt = 0;
        for (int l : {k + 1, k - 1, k + nx, k - nx})
          if (w[l] > 0) {
            cnt++;
            s += a[l];
          }
        if (cnt) {
          a[k] = s / cnt;
          w[k] = -1;
        }
      }
    for (auto &q : w)
      if (q < 0)
        q = 1;
  }
}
void setupGrid() {
  for (auto *a : {&u, &v, &wu, &wv, &den})
    fill(a->begin(), a->end(), 0);
  fill(state.begin(), state.end(), air);
  for (int m = 0; m < (int)xp.size(); m++) {
    P a = xp[m];
    auto wx = U(a), wy = V(a);
    splat(u, wx, vp[m].x);
    splat(v, wy, vp[m].y);
    splat(wu, wx, 1);
    splat(wv, wy, 1);
    splat(den, weights(a.x / h + .5f, a.y / h + .5f), .25f);
    state[id(int(a.x / h) + 1, int(a.y / h) + 1)] = fluid;
  }
  for (int k = 0; k < sz; k++) {
    if (wu[k] > 0)
      u[k] /= wu[k];
    if (wv[k] > 0)
      v[k] /= wv[k];
  }
  for (int j = 0; j < ny; j++)
    for (int i = 0; i < nx; i++) {
      int k = id(i, j);
      if (fixedCell[k])
        state[k] = solid;
      else {
        P q = P{(i - .5f) * h, (j - .5f) * h} - ball;
        q.y /= aspect;
        if (dot(q, q) < R * R)
          state[k] = solid;
      }
    }
  extrapolate(u, wu, 1);
  extrapolate(v, wv, 1);
  beforeu = u;
  beforev = v;
  for (int k = 0; k < sz; k++)
    v[k] -= g * dt;
}
P contact(P a, P b, F rad) {
  P d = a - b;
  d.y /= aspect;
  F m = mag(d);
  d.y *= aspect;
  if (m < rad && m > 1e-6f)
    a = b + d * (rad / m);
  a.x = clamp(a.x, .08f * h, W - .08f * h);
  a.y = clamp(a.y, .08f * h, H - .08f * h);
  F span = bowl(a.y) - .08f * h;
  a.x = clamp(a.x, W * .5f - span, W * .5f + span);
  return a;
}
// Solve short inextensible links by positional relaxation, with weak bending regularization.
void constrain(vector<P> &r, P b, int its) {
  int e = (int)r.size() - 1;
  for (int j = 0; j < its; j++) {
    for (int k = 0; k < e; k++) {
      int i = (j % 2 ? k : e - 1 - k);
      P d = r[i + 1] - r[i];
      F m = max(mag(d), 1e-7f);
      P corr = d * (.68f * (m - dl) / m);
      r[i] += corr;
      r[i + 1] -= corr;
    }
    if (j < 4)
      for (int i = 1; i < e; i++) {
        P z = (r[i + 1] + r[i - 1] - r[i] * 2) * .049f;
        r[i] += z;
        r[i - 1] -= z * .5f;
        r[i + 1] -= z * .5f;
      }
    for (auto &a : r)
      a = contact(a, b, R + .28f * h);
  }
}
void stripStep(P nb) {
  if (!n)
    return;
  int N = paper.size();
  vector<P> im(N), r = paper;
  for (int i = 0; i < N; i++) {
    P q = paper[i];
    P vel = velocity(q);
    F wet = clamp(val(den, weights(q.x / h + .5f, q.y / h + .5f)) * 2.4f, 0.f, 1.f);
    P f = pv[i];
    f.y -= g * dt;
    // Integrated drag for a strip with effective entrained mass. Upward support at wet nodes.
    im[i] = (f * (1 - wet) + vel * wet);
    r[i] += im[i] * dt;
  }
  constrain(r, nb, 36);
  for (int i = 0; i < N; i++) {
    P q = paper[i], a = (r[i] - q) * (1 / dt);
    pv[i] = a;
    if (!uncoupled) {
      // Moving-interface velocity impulse distributed to the MAC faces by the interpolation
      // weights.
      P err = a - im[i];
      F fac = dl / h * 1.18f * ((i == 0 || i == N - 1) ? .5f : 1.f);
      splat(u, U(q), err.x * fac);
      splat(v, V(q), err.y * fac);
    }
  }
  paper.swap(r);
}
vector<int> active[2];
void project() {
  active[0].clear();
  active[1].clear();
  fill(wu.begin(), wu.end(), 0);
  fill(wv.begin(), wv.end(), 0);
  for (int j = 1; j < ny; j++)
    for (int i = 1; i < nx; i++) {
      int k = id(i, j);
      if (state[k] == solid || state[k - 1] == solid)
        u[k] = 0;
      if (state[k] == solid || state[k - nx] == solid)
        v[k] = (fixedCell[k] || fixedCell[k - nx]) ? 0 : bc.y;
      if (state[k] != air || state[k - 1] != air)
        wu[k] = 1;
      if (state[k] != air || state[k - nx] != air)
        wv[k] = 1;
    }
  // p is pressure multiplied by dt/(rho*h). Exterior air pressure zero, Neumann on solids.
  for (int j = 1; j < ny - 1; j++)
    for (int i = 1; i < nx - 1; i++) {
      int k = id(i, j);
      if (state[k] != fluid) {
        pres[k] = 0;
        continue;
      }
      int m = 4 - (state[k - 1] == solid) - (state[k + 1] == solid) - (state[k - nx] == solid) -
              (state[k + nx] == solid);
      if (!m) {
        pres[k] = 0;
        continue;
      }
      diag[k] = 1.f / m;
      F expansion = clamp(den[k] - 1.04f, 0.f, .3f) * .37f;
      div0[k] = u[k] - u[k + 1] + v[k] - v[k + nx] + expansion;
      active[(i + j) & 1].push_back(k);
    }
  // Red-black SOR, warm start.
  int iters = int(58 * (2.5f / h));
  for (int it = 0; it < iters; it++)
    for (auto &color : active)
      for (int k : color) {
        F nv = (div0[k] + pres[k + 1] + pres[k - 1] + pres[k + nx] + pres[k - nx]) * diag[k];
        pres[k] += 1.79f * (nv - pres[k]);
      }
  for (int j = 1; j < ny; j++)
    for (int i = 1; i < nx; i++) {
      int k = id(i, j);
      if (state[k] != solid && state[k - 1] != solid)
        u[k] += pres[k - 1] - pres[k];
      if (state[k] != solid && state[k - nx] != solid)
        v[k] += pres[k - nx] - pres[k];
    }
  extrapolate(u, wu, 2);
  extrapolate(v, wv, 2);
}
F maxSpeed = 0, maxLengthErr = 0, maxSeg = 0;
int hits = 0;
void step(F time) {
  P nb, nc;
  drop(time, ball, bc);
  drop(time + dt, nb, nc);
  setupGrid();
  stripStep(nb);
  project();
  for (int m = 0; m < (int)xp.size(); m++) {
    P a = xp[m];
    auto wx = U(a), wy = V(a);
    P vel{val(u, wx), val(v, wy)}, old{val(beforeu, wx), val(beforev, wy)};
    P a2 = contact(a + vel * dt, nb, R + .03f * h);
    P pvel = vel + (vp[m] - old) * (1 - blend);
    if (a2.x < .16 * h)
      pvel.x = max(0.f, pvel.x);
    if (a2.x > W - .16 * h)
      pvel.x = min(0.f, pvel.x);
    if (a2.y < .16 * h)
      pvel.y = max(0.f, pvel.y);
    if (a2.y > H - .16 * h)
      hits++;
    if (a2.y < floorAt(a2.x) + .28f * h) {
      F z = a2.x - W * .5f;
      P nn = {-copysignf(max(fabsf(z) - 56.f, 0.f) / 34.f, z), 1};
      pvel -= nn * (min(dot(pvel, nn), 0.f) / dot(nn, nn));
    }
    P rel = a2 - nb;
    rel.y /= aspect;
    F d = mag(rel);
    if (d < R + .08 * h) {
      rel.y /= aspect;
      P nn = rel * (1 / mag(rel));
      pvel -= nn * min(dot(pvel - nc, nn), 0.f);
    }
    assert(isfinite(pvel.x) && isfinite(pvel.y));
    maxSpeed = max(maxSpeed, mag(pvel));
    xp[m] = a2;
    vp[m] = pvel;
  }
  if (n) {
    F sum = 0;
    for (int i = 1; i < (int)paper.size(); i++) {
      F z = mag(paper[i] - paper[i - 1]);
      sum += z;
      maxSeg = max(maxSeg, fabsf(z / dl - 1));
    }
    maxLengthErr = max(maxLengthErr, fabsf(sum / paperLen - 1));
  }
}
int main(int argc, char **argv) {
  // Case: prefix sheets dt h offset radius [still|passive]
  if (argc < 7)
    return 1;
  n = atoi(argv[2]);
  dt = atof(argv[3]);
  h = atof(argv[4]);
  xoff = atof(argv[5]);
  R = atof(argv[6]);
  if (R < 15 || R > 32 || fabsf(xoff) > 22 || n < 0 || n > 2 || dt < .1f || dt > .5f || h < 1 ||
      h > 5 || fabsf(1 / dt - round(1 / dt)) > .0001 || fabsf(W / h - round(W / h)) > .0001 ||
      fabsf(H / h - round(H / h)) > .0001)
    return 2;
  if (argc > 7) {
    still = string(argv[7]) == "still";
    uncoupled = string(argv[7]) == "passive";
  }
  nx = lround(W / h) + 2;
  ny = lround(H / h) + 2;
  sz = nx * ny;
  for (auto *q : {&u, &v, &wu, &wv, &den, &pres, &diag, &div0})
    q->resize(sz);
  state.resize(sz);
  fixedCell.resize(sz);
  for (int j = 0; j < ny; j++)
    for (int i = 0; i < nx; i++)
      fixedCell[id(i, j)] =
          !i || !j || i == nx - 1 || j == ny - 1 || (j - .5f) * h < floorAt((i - .5f) * h);
  blend = 1.f - powf(1.f - blend, dt / 0.25f);
  for (int j = 1; j <= lround(D / h); j++)
    for (int i = 1; i < nx - 1; i++)
      pres[id(i, j)] = (lround(D / h) + 1 - j) * g * dt;
  for (int j = 0; j < lround(2 * D / h); j++)
    for (int i = 0; i < (nx - 2) * 2; i++) {
      if ((j + .5f) * h * .5f < floorAt((i + .5f) * h * .5f))
        continue;
      xp.push_back({(i + .5f) * h * .5f, (j + .5f) * h * .5f});
      vp.push_back({0, 0});
    }
  if (n) {
    paperLen = 102 * n;
    int ns = round(paperLen / (h * .85f));
    dl = paperLen / ns;
    for (int i = 0; i <= ns; i++) {
      paper.push_back({W / 2 + (i - .5f * ns) * dl, D});
      pv.push_back({0, 0});
    }
  }
  string file = argv[1];
  bool dump = argc > 7 && string(argv[7]) == "save";
  ofstream out;
  if (dump)
    out.open(file + ".bin", ios::binary);
  ofstream log(file + ".csv");
  if (!log || (dump && !out))
    return 3;
  log << "t_ms,peak_mm,third_mm,area_mm,markers97,paper_mm,x_peak_mm\n";
  int count = xp.size(), np = paper.size();
  if (dump) {
    out.write((char *)&count, 4);
    out.write((char *)&np, 4);
  }
  int stride = round(interval / dt);
  const int first = -30, last = 260;
  for (int fr = first; fr <= last; fr++) {
    drop(fr, ball, bc);
    if (dump) {
      out.write((char *)&ball, 8);
      out.write((char *)paper.data(), np * 8);
      out.write((char *)xp.data(), count * 8);
    }
    vector<F> hv;
    F qmax = -100, xmax = 0;
    int count97 = 0;
    for (P a : xp) {
      if (fabsf(a.x - W * .5f) > 80.f)
        continue;
      F ht = a.y - D;
      if (ht > qmax) {
        qmax = ht;
        xmax = a.x - W / 2;
      }
      hv.push_back(ht);
      if (ht >= 97)
        count97++;
    }
    int q = max(3, int(round(16.f / (.25f * h * h))));
    partial_sort(hv.begin(), hv.begin() + q, hv.end(), greater<F>());
    F len = 0;
    for (int i = 1; i < np; i++)
      len += mag(paper[i] - paper[i - 1]);
    log << fr << "," << qmax << "," << hv[2] << "," << hv[q - 1] << "," << count97 << "," << len
        << "," << xmax << "\n";
    if (fr != last)
      for (int sub = 0; sub < stride; sub++)
        step(fr + sub * dt);
  }
  cerr << file << " water=" << count << " maxV=" << maxSpeed << " maxCFL=" << maxSpeed * dt / h
       << " topHits=" << hits << " maxLengthErr=" << maxLengthErr << " worstSegment=" << maxSeg
       << "\n";
  if (!log || (dump && !out))
    return 4;
}
