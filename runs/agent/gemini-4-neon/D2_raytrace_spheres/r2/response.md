改动：将顶部面光源抬高至画面上方以避免遮挡左上角标题文字，收紧并增强玻璃球下方的焦散亮斑与周围软阴影对比度，并微调镜头距离让双球构图更舒展。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>11 — 测试 · 光学渲染 — 光线追踪</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #090b10;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #090b10;
  }
  #gl {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header-scrim {
    position: absolute;
    top: 0;
    left: 0;
    width: 760px;
    height: 360px;
    background: radial-gradient(ellipse at 0% 0%, rgba(7, 9, 14, 0.72) 0%, rgba(7, 9, 14, 0.28) 50%, rgba(7, 9, 14, 0) 80%);
    pointer-events: none;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 68px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(236, 240, 248, 0.72);
    margin-bottom: 14px;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.6);
  }
  .title {
    font-size: 86px;
    font-weight: 700;
    line-height: 1.06;
    letter-spacing: 0.04em;
    color: #f6f8fc;
    margin-bottom: 18px;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.6);
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(232, 236, 244, 0.86);
    text-shadow: 0 3px 16px rgba(0, 0, 0, 0.6);
  }
  .subtitle .accent {
    color: #ff453a;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl" width="1080" height="1440"></canvas>
  <div class="header-scrim"></div>
  <header class="header">
    <div class="kicker">11 — 测试 · 光学渲染</div>
    <h1 class="title">光线追踪</h1>
    <p class="subtitle">反射、折射与<span class="accent">焦散</span></p>
  </header>
</div>

<script>
(() => {
  const DUR = 10.0;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('gl');
  const gl = canvas.getContext('webgl2', {
    antialias: false,
    alpha: false,
    depth: false,
    stencil: false,
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance'
  });

  if (!gl) {
    throw new Error('WebGL2 not supported');
  }

  const vsSource = `#version 300 es
  precision highp float;
  const vec2 POS[3] = vec2[3](
    vec2(-1.0, -1.0),
    vec2( 3.0, -1.0),
    vec2(-1.0,  3.0)
  );
  void main() {
    gl_Position = vec4(POS[gl_VertexID], 0.0, 1.0);
  }
  `;

  const fsSource = `#version 300 es
  precision highp float;

  uniform vec2 uRes;
  uniform float uTime;
  uniform float uDur;

  out vec4 fragColor;

  const float PI = 3.14159265359;
  const float INF = 1e6;

  // Scene objects
  const vec3  GLASS_C  = vec3(-1.24, 1.0, 0.0);
  const float GLASS_R  = 1.0;

  const vec3  METAL_C  = vec3( 1.24, 1.0, 0.0);
  const float METAL_R  = 1.0;

  // Overhead studio softbox area light (positioned cleanly above camera frustum so it never overlaps the header,
  // while casting crisp soft shadows, focused caustics, and bright rectangular reflections on both spheres)
  const vec3  LIGHT_POS   = vec3(0.28, 4.55, -2.05);
  const vec3  LIGHT_AIM   = vec3(-0.18, 0.65, 0.18);
  const float LIGHT_HW    = 1.18;
  const float LIGHT_HH    = 0.66;
  const vec3  LIGHT_COLOR = vec3(1.0, 0.96, 0.90);

  const float TILE_SIZE = 0.72;

  // Orthonormal basis for area light
  void getLightBasis(out vec3 lRight, out vec3 lUp, out vec3 lNorm) {
    lNorm  = normalize(LIGHT_AIM - LIGHT_POS);
    lRight = normalize(cross(vec3(0.0, 1.0, 0.0), -lNorm));
    lUp    = cross(-lNorm, lRight);
  }

  // Ray-sphere intersection: returns vec2(tNear, tFar), or vec2(-1.0) on miss
  vec2 hitSphere(vec3 ro, vec3 rd, vec3 c, float r) {
    vec3 oc = ro - c;
    float b = dot(oc, rd);
    float h = b * b - (dot(oc, oc) - r * r);
    if (h < 0.0) return vec2(-1.0);
    h = sqrt(h);
    return vec2(-b - h, -b + h);
  }

  // Ray-plane intersection for floor y = 0
  float hitFloor(vec3 ro, vec3 rd) {
    if (abs(rd.y) < 1e-5) return -1.0;
    float t = -ro.y / rd.y;
    return t > 1e-4 ? t : -1.0;
  }

  // Ray-rectangle intersection for the area light softbox (returns t, local uv, frontFacing, isFrame)
  float hitAreaLight(vec3 ro, vec3 rd, out vec2 uv, out bool frontFacing, out bool isFrame) {
    vec3 lRight, lUp, lNorm;
    getLightBasis(lRight, lUp, lNorm);
    float denom = dot(rd, lNorm);
    if (abs(denom) < 1e-5) return -1.0;
    float t = dot(LIGHT_POS - ro, lNorm) / denom;
    if (t <= 1e-4) return -1.0;
    vec3 p = ro + rd * t - LIGHT_POS;
    float u = dot(p, lRight);
    float v = dot(p, lUp);
    float border = 0.07;
    if (abs(u) <= LIGHT_HW + border && abs(v) <= LIGHT_HH + border) {
      uv = vec2(u / LIGHT_HW, v / LIGHT_HH);
      frontFacing = denom < 0.0;
      isFrame = (abs(u) > LIGHT_HW || abs(v) > LIGHT_HH);
      return t;
    }
    return -1.0;
  }

  // Analytical studio environment backdrop (gives crisp horizon & subtle studio gradient for reflections/refractions)
  vec3 evalEnv(vec3 rd) {
    float y = clamp(rd.y, -1.0, 1.0);
    // Deep studio slate-navy gradient
    vec3 lowCol  = vec3(0.058, 0.072, 0.102);
    vec3 midCol  = vec3(0.028, 0.036, 0.052);
    vec3 topCol  = vec3(0.012, 0.016, 0.025);
    vec3 col = mix(lowCol, midCol, smoothstep(0.0, 0.28, max(y, 0.0)));
    col = mix(col, topCol, smoothstep(0.28, 0.85, max(y, 0.0)));

    // Subtle soft studio rim strip near horizon to enhance glass refraction & chrome contours
    float horizonGlow = exp(-pow((y - 0.05) * 9.0, 2.0));
    col += vec3(0.12, 0.145, 0.19) * horizonGlow;

    // Subtle secondary studio fill card on the right-front side (helps chrome & glass readability)
    vec3 fillDir = normalize(vec3(0.75, 0.42, 0.52));
    float fillSpec = pow(max(dot(rd, fillDir), 0.0), 10.0);
    col += vec3(0.24, 0.28, 0.36) * fillSpec;

    // Subtle warm rim from left-back
    vec3 rimDir = normalize(vec3(-0.82, 0.32, -0.45));
    float rimSpec = pow(max(dot(rd, rimDir), 0.0), 14.0);
    col += vec3(0.22, 0.18, 0.14) * rimSpec;

    return col;
  }

  // Filtered analytical checkerboard pattern (zero aliasing / moire)
  float checkerFiltered(vec2 p, float fw) {
    vec2 w = vec2(max(fw, 0.0015));
    vec2 i = 2.0 * (abs(fract((p - 0.5 * w) * 0.5) - 0.5) - abs(fract((p + 0.5 * w) * 0.5) - 0.5)) / w;
    return 0.5 - 0.5 * i.x * i.y;
  }

  // Analytical soft occlusion of a sphere against a spherical sub-light
  float sphereSoftVisibility(vec3 p, vec3 lightPos, float lightRadius, vec3 sphereC, float sphereR) {
    vec3 toLight = lightPos - p;
    float distL = length(toLight);
    vec3 lDir = toLight / distL;

    vec3 oc = sphereC - p;
    float proj = dot(oc, lDir);
    if (proj <= 0.0 || proj >= distL) return 1.0;

    float h = length(oc - lDir * proj);
    float angS = sphereR / max(proj, 0.001);
    float angL = lightRadius / max(distL, 0.001);
    float angD = h / max(proj, 0.001);

    return smoothstep(angS - angL, angS + angL, angD);
  }

  // Physically-inspired refractive caustic from a single sub-light through the glass sphere onto floor point p
  vec3 glassCausticFromSubLight(vec3 p, vec3 subLightPos, float subLightRadius) {
    vec3 axis = GLASS_C - subLightPos;
    float axisLen = length(axis);
    vec3 u = axis / axisLen;
    if (u.y >= -0.05) return vec3(0.0);

    vec3 v = p - GLASS_C;
    float z = dot(v, u);
    if (z <= 0.05) return vec3(0.0);

    // Perpendicular distance from light-sphere optical axis
    float r = length(v - u * z);

    // Ball lens (IOR 1.5) focuses light into a tight luminous core + spherical-aberration caustic cusp ring
    float angSpread = (subLightRadius / axisLen) * z;
    float coreR = 0.165 * GLASS_R + angSpread * 0.72;
    float ringR = 0.275 * GLASS_R + angSpread * 0.28;
    float ringW = 0.058 * GLASS_R + angSpread * 0.46;

    // Subtle chromatic dispersion: red focuses slightly wider, blue slightly tighter
    vec3 dispScale = vec3(1.085, 1.000, 0.915);
    vec3 rScaled = vec3(r) / dispScale;

    vec3 core = exp(-pow(rScaled / coreR, vec3(2.0)));
    vec3 ring = exp(-pow((rScaled - ringR) / ringW, vec3(2.0)));

    // Combine intense core + crisp caustic cusp ring
    vec3 caustic = core * 1.95 + ring * 1.45;

    float nDotL = clamp(-u.y, 0.0, 1.0);
    return caustic * nDotL * 3.45;
  }

  // Analytical sphere ambient occlusion on floor y = 0
  float sphereFloorAO(vec3 p, vec3 c, float r) {
    vec3 d = c - p;
    float l2 = dot(d, d);
    float occ = (r * r) * max(0.0, d.y) / (l2 * sqrt(l2));
    return 1.0 - clamp(occ * 1.08, 0.0, 0.90);
  }

  // Shade the visible softbox area light
  vec3 shadeAreaLight(vec2 uv, bool frontFacing, bool isFrame) {
    if (isFrame) return vec3(0.045, 0.050, 0.060);
    if (!frontFacing) return vec3(0.025, 0.028, 0.036);
    float edgeFade = smoothstep(1.0, 0.72, max(abs(uv.x), abs(uv.y)));
    float centerHot = 1.0 + 0.35 * exp(-dot(uv, uv) * 1.2);
    return LIGHT_COLOR * (2.8 * (0.68 + 0.32 * edgeFade) * centerHot);
  }

  // Shade the checkerboard floor at point p (includes 3x3 area light soft shadows, chromatic caustic, AO)
  vec3 shadeFloor(vec3 p, vec3 rd, float dist) {
    vec2 tileCoord = p.xz / TILE_SIZE;
    float fw = clamp(dist * 0.0024 / max(abs(rd.y), 0.07), 0.002, 1.6) / TILE_SIZE;
    float chk = checkerFiltered(tileCoord, fw);

    // High-contrast studio checkerboard (warm ivory & deep charcoal slate)
    vec3 colLight = vec3(0.76, 0.74, 0.70);
    vec3 colDark  = vec3(0.028, 0.034, 0.044);
    vec3 albedo   = mix(colDark, colLight, chk);

    vec3 lRight, lUp, lNorm;
    getLightBasis(lRight, lUp, lNorm);

    // 3x3 stratified area light integration for smooth soft shadows + physically shaped caustic
    vec3 directDiff = vec3(0.0);
    vec3 causticSum = vec3(0.0);
    vec3 specSum    = vec3(0.0);
    float subRadiusShadow  = 0.45;
    float subRadiusCaustic = 0.24;
    vec3 N = vec3(0.0, 1.0, 0.0);
    vec3 V = -rd;

    for (int iy = -1; iy <= 1; iy++) {
      for (int ix = -1; ix <= 1; ix++) {
        vec2 off = vec2(float(ix), float(iy)) * 0.62;
        vec3 subL = LIGHT_POS + lRight * (off.x * LIGHT_HW) + lUp * (off.y * LIGHT_HH);

        vec3 toL = subL - p;
        float d2 = dot(toL, toL);
        float dL = sqrt(d2);
        vec3 L = toL / dL;

        float nDotL = max(dot(N, L), 0.0);
        // Directional softbox falloff
        float spot = smoothstep(0.0, 0.35, dot(-L, lNorm));
        float atten = 22.0 / (d2 + 5.0);

        float visMetal = sphereSoftVisibility(p, subL, subRadiusShadow, METAL_C, METAL_R);
        float visGlass = sphereSoftVisibility(p, subL, subRadiusShadow, GLASS_C, GLASS_R);

        // Glass redirects direct light out of its shadow rim into the focused caustic core inside the shadow
        float glassDirect = mix(0.07, 1.0, visGlass);
        float vis = visMetal * glassDirect;

        vec3 rad = LIGHT_COLOR * (atten * spot);
        directDiff += rad * (nDotL * vis);

        // Caustic light (occluded if metal sphere blocks it)
        vec3 caust = glassCausticFromSubLight(p, subL, subRadiusCaustic) * visMetal;
        causticSum += rad * caust;

        // Subtle glossy sheen on floor tiles
        vec3 H = normalize(L + V);
        float spec = pow(max(dot(N, H), 0.0), 42.0) * 0.16;
        specSum += rad * (spec * vis);
      }
    }
    directDiff /= 9.0;
    causticSum /= 9.0;
    specSum    /= 9.0;

    // Contact ambient occlusion (softened where caustic shines intensely)
    float aoMetal = sphereFloorAO(p, METAL_C, METAL_R);
    float aoGlass = sphereFloorAO(p, GLASS_C, GLASS_R);
    float causticLuma = dot(causticSum, vec3(0.3, 0.6, 0.1));
    aoGlass = mix(aoGlass, 1.0, clamp(causticLuma * 0.50, 0.0, 0.78));
    float ao = aoMetal * aoGlass;

    // Ambient studio fill
    vec3 ambient = vec3(0.082, 0.092, 0.112) * ao;

    // Floor color: lit checkerboard + intense focused caustic + subtle specular
    vec3 col = albedo * (ambient + directDiff + causticSum * 1.25) + specSum + causticSum * 0.14;

    // Subtle radial distance fade into dark studio backdrop (clean horizon, no harsh edge)
    float radDist = length(p.xz);
    float floorFade = exp(-pow(max(radDist - 5.8, 0.0) * 0.082, 2.0));
    vec3 horizonCol = evalEnv(vec3(rd.x, 0.02, rd.z));
    return mix(horizonCol, col, floorFade);
  }

  // Trace a simple background ray (area light, floor, or studio env) — no sphere recursion
  vec3 traceBackground(vec3 ro, vec3 rd) {
    float tBest = INF;
    vec3 col = evalEnv(rd);

    vec2 luv;
    bool frontF, isFr;
    float tL = hitAreaLight(ro, rd, luv, frontF, isFr);
    if (tL > 0.0 && tL < tBest) {
      tBest = tL;
      col = shadeAreaLight(luv, frontF, isFr);
    }

    float tF = hitFloor(ro, rd);
    if (tF > 0.0 && tF < tBest) {
      tBest = tF;
      col = shadeFloor(ro + rd * tF, rd, tF);
    }

    return col;
  }

  // Trace ray against metal sphere + background (used by glass refractions & reflections)
  vec3 traceWithMetal(vec3 ro, vec3 rd) {
    float tBest = INF;
    int hitId = 0;

    vec2 tM = hitSphere(ro, rd, METAL_C, METAL_R);
    if (tM.x > 1e-4 && tM.x < tBest) {
      tBest = tM.x;
      hitId = 1;
    }

    vec2 luv;
    bool frontF, isFr;
    float tL = hitAreaLight(ro, rd, luv, frontF, isFr);
    if (tL > 0.0 && tL < tBest) {
      tBest = tL;
      hitId = 2;
    }

    float tF = hitFloor(ro, rd);
    if (tF > 0.0 && tF < tBest) {
      tBest = tF;
      hitId = 3;
    }

    if (hitId == 1) {
      vec3 hp = ro + rd * tBest;
      vec3 N  = normalize(hp - METAL_C);
      vec3 R  = reflect(rd, N);
      vec3 refl = traceBackground(hp + N * 1e-3, R);
      vec3 F0 = vec3(0.95, 0.96, 0.98);
      float cosT = max(dot(-rd, N), 0.0);
      vec3 fres = F0 + (1.0 - F0) * pow(1.0 - cosT, 5.0);
      return refl * fres;
    }
    if (hitId == 2) return shadeAreaLight(luv, frontF, isFr);
    if (hitId == 3) return shadeFloor(ro + rd * tBest, rd, tBest);
    return evalEnv(rd);
  }

  // Trace a single-wavelength refracted ray through the glass sphere (entry -> chord -> exit)
  vec3 traceGlassRefractChannel(vec3 hp, vec3 rd, vec3 N, float ior) {
    vec3 rdIn = refract(rd, N, 1.0 / ior);
    if (length(rdIn) < 1e-4) {
      return traceWithMetal(hp + N * 1e-3, reflect(rd, N));
    }

    // Distance to back surface of sphere
    vec2 tIn = hitSphere(hp - N * 1e-3, rdIn, GLASS_C, GLASS_R);
    float distIn = max(tIn.y, 0.01);
    vec3 hpOut = hp - N * 1e-3 + rdIn * distIn;
    vec3 Nout  = normalize(hpOut - GLASS_C);

    // Exit refraction (inside glass -> air)
    vec3 rdOut = refract(rdIn, -Nout, ior);
    if (length(rdOut) < 1e-4) {
      // Total internal reflection (1 bounce inside glass, then exit)
      vec3 rTir = reflect(rdIn, -Nout);
      vec2 tIn2 = hitSphere(hpOut - Nout * 1e-3, rTir, GLASS_C, GLASS_R);
      float d2 = max(tIn2.y, 0.01);
      vec3 hp2 = hpOut - Nout * 1e-3 + rTir * d2;
      vec3 N2  = normalize(hp2 - GLASS_C);
      rdOut = refract(rTir, -N2, ior);
      if (length(rdOut) < 1e-4) {
        return evalEnv(reflect(rd, N));
      }
      hpOut = hp2;
      Nout  = N2;
      distIn += d2;
    }

    // Subtle Beer-Lambert optical crystal glass absorption
    vec3 absorb = exp(-distIn * vec3(0.032, 0.012, 0.008));
    return traceWithMetal(hpOut + Nout * 1e-3, rdOut) * absorb;
  }

  // Full glass sphere shading: Fresnel reflection + chromatic 2-surface refraction
  vec3 shadeGlass(vec3 hp, vec3 rd, vec3 N, bool doDispersion) {
    float cosT = clamp(dot(-rd, N), 0.0, 1.0);
    // Schlick Fresnel for IOR 1.5 (F0 = 0.04)
    float F = 0.04 + 0.96 * pow(1.0 - cosT, 5.0);

    vec3 refl = traceWithMetal(hp + N * 1e-3, reflect(rd, N));

    vec3 refr;
    if (doDispersion) {
      float rCh = traceGlassRefractChannel(hp, rd, N, 1.482).r;
      float gCh = traceGlassRefractChannel(hp, rd, N, 1.500).g;
      float bCh = traceGlassRefractChannel(hp, rd, N, 1.520).b;
      refr = vec3(rCh, gCh, bCh);
    } else {
      refr = traceGlassRefractChannel(hp, rd, N, 1.500);
    }

    return mix(refr, refl, F);
  }

  // Mirror metal sphere shading: reflects glass sphere (with its refraction!), floor, caustic, area light, env
  vec3 shadeMetal(vec3 hp, vec3 rd, vec3 N) {
    vec3 R = reflect(rd, N);
    vec3 ro2 = hp + N * 1e-3;

    float tBest = INF;
    int hitId = 0;

    // Check glass sphere first so metal mirror reflects the glass sphere clearly
    vec2 tG = hitSphere(ro2, R, GLASS_C, GLASS_R);
    if (tG.x > 1e-4 && tG.x < tBest) {
      tBest = tG.x;
      hitId = 1;
    }

    vec2 luv;
    bool frontF, isFr;
    float tL = hitAreaLight(ro2, R, luv, frontF, isFr);
    if (tL > 0.0 && tL < tBest) {
      tBest = tL;
      hitId = 2;
    }

    float tF = hitFloor(ro2, R);
    if (tF > 0.0 && tF < tBest) {
      tBest = tF;
      hitId = 3;
    }

    vec3 reflCol;
    if (hitId == 1) {
      vec3 gHp = ro2 + R * tBest;
      vec3 gN  = normalize(gHp - GLASS_C);
      reflCol = shadeGlass(gHp, R, gN, false);
    } else if (hitId == 2) {
      reflCol = shadeAreaLight(luv, frontF, isFr);
    } else if (hitId == 3) {
      reflCol = shadeFloor(ro2 + R * tBest, R, tBest);
    } else {
      reflCol = evalEnv(R);
    }

    // Polished chrome / silver Fresnel metallic reflectance
    vec3 F0 = vec3(0.93, 0.945, 0.97);
    float cosT = clamp(dot(-rd, N), 0.0, 1.0);
    vec3 fres = F0 + (1.0 - F0) * pow(1.0 - cosT, 5.0);
    return reflCol * fres;
  }

  // Primary ray tracer
  vec3 tracePrimary(vec3 ro, vec3 rd) {
    float tBest = INF;
    int hitId = 0;

    vec2 tG = hitSphere(ro, rd, GLASS_C, GLASS_R);
    if (tG.x > 1e-4 && tG.x < tBest) {
      tBest = tG.x;
      hitId = 1;
    }

    vec2 tM = hitSphere(ro, rd, METAL_C, METAL_R);
    if (tM.x > 1e-4 && tM.x < tBest) {
      tBest = tM.x;
      hitId = 2;
    }

    vec2 luv;
    bool frontF, isFr;
    float tL = hitAreaLight(ro, rd, luv, frontF, isFr);
    if (tL > 0.0 && tL < tBest) {
      tBest = tL;
      hitId = 3;
    }

    float tF = hitFloor(ro, rd);
    if (tF > 0.0 && tF < tBest) {
      tBest = tF;
      hitId = 4;
    }

    if (hitId == 1) {
      vec3 hp = ro + rd * tBest;
      vec3 N  = normalize(hp - GLASS_C);
      return shadeGlass(hp, rd, N, true);
    }
    if (hitId == 2) {
      vec3 hp = ro + rd * tBest;
      vec3 N  = normalize(hp - METAL_C);
      return shadeMetal(hp, rd, N);
    }
    if (hitId == 3) {
      return shadeAreaLight(luv, frontF, isFr);
    }
    if (hitId == 4) {
      vec3 hp = ro + rd * tBest;
      vec3 baseFloor = shadeFloor(hp, rd, tBest);

      // Subtle glossy reflection of spheres & light on the studio checkerboard floor
      vec3 R = reflect(rd, vec3(0.0, 1.0, 0.0));
      float cosT = clamp(-rd.y, 0.0, 1.0);
      float fresFloor = 0.02 + 0.10 * pow(1.0 - cosT, 4.0);

      vec3 floorRefl = vec3(0.0);
      float tRBest = INF;
      int rHit = 0;
      vec2 rG = hitSphere(hp + vec3(0.0, 1e-3, 0.0), R, GLASS_C, GLASS_R);
      if (rG.x > 1e-4 && rG.x < tRBest) { tRBest = rG.x; rHit = 1; }
      vec2 rM = hitSphere(hp + vec3(0.0, 1e-3, 0.0), R, METAL_C, METAL_R);
      if (rM.x > 1e-4 && rM.x < tRBest) { tRBest = rM.x; rHit = 2; }
      vec2 ruv; bool rff, rfr;
      float rL = hitAreaLight(hp + vec3(0.0, 1e-3, 0.0), R, ruv, rff, rfr);
      if (rL > 0.0 && rL < tRBest) { tRBest = rL; rHit = 3; }

      if (rHit == 1) {
        vec3 gHp = hp + vec3(0.0, 1e-3, 0.0) + R * tRBest;
        floorRefl = shadeGlass(gHp, R, normalize(gHp - GLASS_C), false);
      } else if (rHit == 2) {
        vec3 mHp = hp + vec3(0.0, 1e-3, 0.0) + R * tRBest;
        floorRefl = traceBackground(mHp + normalize(mHp - METAL_C) * 1e-3, reflect(R, normalize(mHp - METAL_C)));
      } else if (rHit == 3) {
        floorRefl = shadeAreaLight(ruv, rff, rfr);
      } else {
        floorRefl = evalEnv(R);
      }

      float radFade = exp(-pow(max(length(hp.xz) - 4.5, 0.0) * 0.12, 2.0));
      return mix(baseFloor, floorRefl, fresFloor * radFade);
    }

    return evalEnv(rd);
  }

  // ACES Filmic tone mapping
  vec3 acesFilm(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
  }

  void main() {
    float u = clamp(uTime / uDur, 0.0, 1.0);

    // Smooth cinematic 180-degree (half-circle) orbit around both spheres
    float ease = 0.72 * u + 0.28 * (0.5 - 0.5 * cos(PI * u));
    float thetaStart = -1.26;
    float theta = thetaStart + PI * ease;

    float camRadius = 5.75;
    float camHeight = 3.35 - 0.30 * sin(PI * u);

    vec3 ro = vec3(
      camRadius * sin(theta),
      camHeight,
      camRadius * cos(theta)
    );
    vec3 target = vec3(0.0, 0.96, 0.05);

    vec3 fwd   = normalize(target - ro);
    vec3 right = normalize(cross(fwd, vec3(0.0, 1.0, 0.0)));
    vec3 up    = cross(right, fwd);

    // Vertical FOV = 54 deg for crisp 3:4 portrait framing
    float fovScale = tan(radians(54.0) * 0.5);
    float aspect = uRes.x / uRes.y;

    // 2x2 Rotated Grid Supersampling (RGSS) for razor-sharp edges
    const vec2 RGSS[4] = vec2[4](
      vec2(-0.375, -0.125),
      vec2( 0.125, -0.375),
      vec2( 0.375,  0.125),
      vec2(-0.125,  0.375)
    );

    vec3 col = vec3(0.0);
    for (int i = 0; i < 4; i++) {
      vec2 px = gl_FragCoord.xy + RGSS[i];
      vec2 ndc = (px / uRes) * 2.0 - 1.0;
      vec3 rd = normalize(fwd + right * (ndc.x * aspect * fovScale) + up * (ndc.y * fovScale));
      col += tracePrimary(ro, rd);
    }
    col *= 0.25;

    // Subtle exposure & ACES Filmic tone mapping
    col *= 1.12;
    col = acesFilm(col);

    // Gentle photographic vignette
    vec2 q = gl_FragCoord.xy / uRes;
    float vig = 1.0 - 0.22 * dot(q - 0.5, q - 0.5) * 2.2;
    col *= clamp(vig, 0.72, 1.0);

    // sRGB gamma
    col = pow(max(col, 0.0), vec3(1.0 / 2.2));
    fragColor = vec4(col, 1.0);
  }
  `;

  function compileShader(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(sh);
      throw new Error('Shader compile error: ' + log);
    }
    return sh;
  }

  const prog = gl.createProgram();
  gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, vsSource));
  gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, fsSource));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
    throw new Error('Program link error: ' + gl.getProgramInfoLog(prog));
  }

  const uResLoc  = gl.getUniformLocation(prog, 'uRes');
  const uTimeLoc = gl.getUniformLocation(prog, 'uTime');
  const uDurLoc  = gl.getUniformLocation(prog, 'uDur');

  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.viewport(0, 0, canvas.width, canvas.height);

  function renderAt(t) {
    const clampedT = Math.max(0.0, Math.min(DUR, Number(t) || 0.0));
    gl.useProgram(prog);
    gl.bindVertexArray(vao);
    gl.uniform2f(uResLoc, canvas.width, canvas.height);
    gl.uniform1f(uTimeLoc, clampedT);
    gl.uniform1f(uDurLoc, DUR);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.finish();
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderAt(0.0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
