// Surface reconstruction and lighting in the x,y plane, not used in measurements.
// Little endian. Input: FLIP dump, output: 1200 x 1050 raw straight RGBA frames.
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cmath>
using namespace std;
struct Point {
  float x, y;
};
const int S = 3, W = S * 400, H = S * 350, N = W * H;
float sat(float a) { return max(0.f, min(1.f, a)); }
float ramp(float a) {
  a = sat(a);
  return a * a * (3 - 2 * a);
}
unsigned char col(float x) { return max(0.f, min(255.f, x + .5f)); }
float sq(float x) { return x * x; }
int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  ifstream f(argv[1], ios::binary);
  ofstream out(argv[2], ios::binary);
  int np = 0, ns = 0;
  f.read((char *)&np, 4);
  f.read((char *)&ns, 4);
  if (np != 14210 || !f || !out)
    return 2;
  vector<Point> pts(np + ns + 1);
  vector<float> den(N), tint(N), rays(W);
  vector<unsigned char> rgb(N * 4);
  for (int t = -30; t <= 260; t++) {
    f.read((char *)pts.data(), 8 * pts.size());
    if (!f)
      return 3;
    fill(den.begin(), den.end(), 0);
    fill(tint.begin(), tint.end(), 0);
    fill(rgb.begin(), rgb.end(), 0);
    const float rad = 2.45 * S;
    for (int n = ns + 1; n < int(pts.size()); n++) {
      float x = pts[n].x * S - .5f, y = H - pts[n].y * S - .5f;
      unsigned int hash = (n - ns) * 2654435761u;
      hash ^= hash >> 16;
      hash *= 0x7feb352dU;
      hash ^= hash >> 15;
      hash *= 0x846ca68bU;
      hash ^= hash >> 16;
      float m = (hash >> 24) < 4 && (hash % 11) < 7 ? 1.0f : 0.f;
      for (int j = max(0, int(y - rad)); j <= min(H - 1, int(y + rad)); j++) {
        float q = 1 - sq(j - y) / (rad * rad);
        if (q <= 0)
          continue;
        int a = int(x - sqrtf(q) * rad) + 1, b = int(x + sqrtf(q) * rad);
        for (int i = max(0, a); i <= min(W - 1, b); i++) {
          float z = q - sq(i - x) / (rad * rad);
          den[j * W + i] += z * z * z;
          if (m && z > .84f)
            tint[j * W + i] += (z - .84f) * 6.25f;
        }
      }
    }
    for (int i = 0; i < W; i++)
      rays[i] = .5f + .20f * sinf(i * .031f) + .07f * sinf(i * .16f) + .23f * sinf(i * .075f);
    for (int j = 0; j < H; j++) {
      float h = 350.f - (j + .5f) / S, dep = max(0.f, (100 - h) * .01f);
      float lig = expf(-dep * 2.35f), d = expf(-dep * 6);
      for (int i = 0; i < W; i++) {
        int k = i + W * j;
        float a = den[k];
        if (a < .385f)
          continue;
        float alpha = ramp((a - .385f) * 2.9f);
        float dx = den[k + min(4, W - 1 - i)] - den[k - min(i, 4)],
              dy = den[k + min(H - 1 - j, 4) * W] - den[k - min(j, 4) * W];
        float mag = sqrtf(dx * dx + dy * dy);
        float facet = sat((-.45f * dx + .89f * dy) / (mag + .001f));
        float f = sat(mag * .42f), glow = ramp(1 - (a - .55f) * .43f);
        float sparkle = sq(sq(facet));
        float edge = sat(glow * (.65f + .38f * facet + .46f * sparkle) * (.59f + .41f * f));
        float foam = sat(edge + tint[k] * .54f + sq(f) * .20f * facet);
        float xx = (i - .5f * W) / S;
        float wall = sat((fabsf(xx) - 56) / sqrtf(max(1.f, 68 * h)));
        float shape = 1 - .28f * sq(xx / 173);
        float beam = lig * (rays[(i + int(j * .24)) % W] - .5f) * .14f + (a - 3.f) * .014f;
        float l = shape * (lig + beam);
        float v = sat((h - 100) * .020f);
        float red = 2 + 4 * l + 4 * d + 9 * v + 6 * f + 15 * sq(sq(wall));
        float green = 63 + 85 * l + 24 * d + 17 * v + 28 * f + 24 * sq(sq(wall));
        float blue = 114 + 85 * l + 15 * d + 5 * v + 22 * f + 19 * sq(sq(wall));
        rgb[k * 4] = col(red + (229 - red) * foam);
        rgb[k * 4 + 1] = col(green + (255 - green) * foam);
        rgb[k * 4 + 2] = col(blue + (255 - blue) * foam);
        rgb[k * 4 + 3] = col(255 * alpha);
      }
    }
    out.write((char *)rgb.data(), rgb.size());
    if (!out)
      return 4;
  }
}
