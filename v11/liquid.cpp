// Surface reconstruction and lighting in the x,y plane, not used in measurements.
// Little endian. Input: FLIP dump, output: 864 x 640 raw straight RGBA frames.
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cmath>
using namespace std;
struct Point {
  float x, y;
};
const int S = 2, W = S * 432, H = S * 320, N = W * H;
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
  if (np+ns != 2320 || !f || !out)
    return 2;
  vector<Point> pts(np + ns + 1);
  // Dump carries the tagged strip first, followed by pure water.
  vector<float> den(N), tint(N), rays(W);
  vector<unsigned char> rgb(N * 4);
  for (int t = 0; t < 340; t++) {
    f.read((char *)pts.data(), 8 * pts.size());
    if (!f)
      return 3;
    if(t<116)continue;
    fill(den.begin(), den.end(), 0);
    fill(tint.begin(), tint.end(), 0);
    fill(rgb.begin(), rgb.end(), 0);
    const float rad = 5.72 * S;
    for (int n = ns + 1; n < int(pts.size()); n++) {

      float x = (pts[n].x+216.f) * S - .5f, y = H - pts[n].y * S - .5f;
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
      float h = 320.f - (j + .5f) / S, dep = max(0.f, (100 - h) * .01f);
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
        
        float shape = 1 - .28f * sq(xx / 187);
        float beam = lig * (rays[(i + int(j * .24)) % W] - .5f) * .14f + (a - 3.f) * .014f;
        float l = shape * (lig + beam);
        float v = sat((h - 100) * .020f);
        // Soft panel lights reflected along the interface, with depth attenuation.
        float tedge=ramp((1.8f-a)*.81f);
        float nearwall=ramp((fabsf(xx)-64.f-h*.64f+18.f)/28.f);
        float caustic = sq(sq(sat((rays[(i+j/6)%W]+.02f)*.98f)));
        float bright=facet*facet*sq(f)*.25f;
        float velvet=sat(l*.78f+.06f*caustic+nearwall*.09f+.08f*beam);
        float red=18+107*velvet+12*d;
        float green=45+133*velvet+19*d;
        float blue=62+142*velvet+17*d;
        float shine=sat(.48f*foam+.55f*tint[k]+.88f*tedge+bright+.09f*caustic);
        float shadow=ramp((a-1.2f)*1.3f)*ramp((2.4f-a)*1.4f)*.48f;
        rgb[k*4]=col(red*(1-shine)*(1-shadow)+226*shine);
        rgb[k*4+1]=col(green*(1-shine)*(1-shadow)+245*shine);
        rgb[k*4+2]=col(blue*(1-shine)*(1-shadow)+252*shine);
        rgb[k * 4 + 3] = col(255 * alpha);
      }
    }
    out.write((char *)rgb.data(), rgb.size());
    if (!out)
      return 4;
  }
}
