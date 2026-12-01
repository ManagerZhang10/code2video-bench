```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
<title>11 — 光线追踪</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #0d1118;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas#gl {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .hud {
    position: absolute;
    top: 64px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    color: #f4f1ea;
    text-shadow: 0 4px 24px rgba(0, 0, 0, 0.55);
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(244, 241, 234, 0.76);
    margin-bottom: 18px;
  }
  .title {
    font-size: 88px;
    font-weight: 800;
    line-height: 1.04;
    letter-spacing: -0.02em;
    color: #ffffff;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 38px;
    font-weight: 500;
    line-height: 1.25;
    letter-spacing: 0.04em;
    color: rgba(244, 241, 234, 0.9);
  }
  .subtitle .accent {
    color: #ff3b30;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl" width="1080" height="1440"></canvas>
  <div class="hud">
    <div class="kicker">11 — 测试 · 光学渲染</div>
    <h1 class="title">光线追踪</h1>
    <p class="subtitle">反射、折射与<span class="accent">焦散</span></p>
  </div>
</div>

<script>
(() => {
  const WIDTH = 1080;
  const HEIGHT = 1440;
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
    throw new Error('WebGL2 not available');
  }

  const vertSrc = `#version 300 es
  precision highp float;
  out vec2 vUv;
  void main() {
    vec2 pos = vec2(
      (gl_VertexID == 1) ? 3.0 : -1.0,
      (gl_VertexID == 2) ? 3.0 : -1.0
    );
    vUv = pos * 0.5 + 0.5;
    gl_Position = vec4(pos, 0.0, 1.0);
  }`;

  const fragSrc = `#version 300 es
  precision highp float;

  in vec2 vUv;
  out vec4 fragColor;

  uniform float uTime;
  uniform vec2 uResolution;

  const float PI = 3.14159265359;
  const float INF = 1e6;

  // Scene objects
  const vec3 METAL_POS = vec3(-1.18, 1.02, -0.24);
  const float METAL_R  = 1.02;

  const vec3 GLASS_POS = vec3(1.16, 1.08, 0.28);
  const float GLASS_R  = 1.08;
  const float GLASS_IOR = 1.52;

  // Overhead rectangular area light (tilted slightly toward origin)
  const vec3 LIGHT_CENTER = vec3(1.75, 4.15, 0.55);
  const vec2 LIGHT_HALF   = vec2(1.15, 0.78);
  const vec3 LIGHT_TARGET = vec3(0.25, 0.75, 0.05);
  const vec3 LIGHT_COLOR  = vec3(3.4, 3.22, 2.95);

  void getLightBasis(out vec3 lDir, out vec3 lU, out vec3 lV) {
    lDir = normalize(LIGHT_TARGET - LIGHT_CENTER);
    vec3 upRef = vec3(0.0, 0.0, 1.0);
    lU = normalize(cross(upRef, lDir));
    lV = normalize(cross(lDir, lU));
  }

  vec2 intersectSphere(vec3 ro, vec3 rd, vec3 center, float radius) {
    vec3 oc = ro - center;
    float b = dot(oc, rd);
    float c = dot(oc, oc) - radius * radius;
    float h = b * b - c;
    if (h < 0.0) return vec2(-1.0);
    h = sqrt(h);
    return vec2(-b - h, -b + h);
  }

  float intersectFloor(vec3 ro, vec3 rd) {
    if (abs(rd.y) < 1e-5) return -1.0;
    float t = -ro.y / rd.y;
    return t > 0.0005 ? t : -1.0;
  }

  float intersectAreaLight(vec3 ro, vec3 rd, vec3 lDir, vec3 lU, vec3 lV, out bool frontFace) {
    float denom = dot(rd, lDir);
    if (abs(denom) < 1e-5) {
      frontFace = false;
      return -1.0;
    }
    float t = dot(LIGHT_CENTER - ro, lDir) / denom;
    if (t <= 0.0005) {
      frontFace = false;
      return -1.0;
    }
    vec3 p = ro + rd * t - LIGHT_CENTER;
    if (abs(dot(p, lU)) <= LIGHT_HALF.x && abs(dot(p, lV)) <= LIGHT_HALF.y) {
      frontFace = (denom < 0.0);
      return t;
    }
    frontFace = false;
    return -1.0;
  }

  float schlickFresnel(float cosTheta, float iorFrom, float iorTo) {
    float r0 = (iorFrom - iorTo) / (iorFrom + iorTo);
    r0 = r0 * r0;
    float x = clamp(1.0 - cosTheta, 0.0, 1.0);
    return r0 + (1.0 - r0) * (x * x * x * x * x);
  }

  // Rich studio environment so reflections and inverted refractions read clearly
  vec3 evalEnvironment(vec3 rd) {
    float y = clamp(rd.y, -1.0, 1.0);
    vec3 zenith  = vec3(0.055, 0.085, 0.145);
    vec3 midSky  = vec3(0.16, 0.22, 0.31);
    vec3 horizon = vec3(0.84, 0.79, 0.72);
    vec3 groundB = vec3(0.08, 0.09, 0.11);

    vec3 col;
    if (y >= 0.0) {
      float t1 = smoothstep(0.0, 0.26, y);
      float t2 = smoothstep(0.22, 0.85, y);
      col = mix(horizon, midSky, t1);
      col = mix(col, zenith, t2);
    } else {
      col = mix(horizon, groundB, smoothstep(0.0, -0.25, y));
    }

    // Studio warm & cool accent strips on the horizon for vivid refraction/reflection
    float az = atan(rd.z, rd.x);
    float bandY = exp(-pow((y - 0.12) / 0.14, 2.0));
    float strip1 = exp(-pow(sin(az - 0.85), 2.0) * 18.0) * bandY;
    float strip2 = exp(-pow(sin(az + 1.95), 2.0) * 14.0) * bandY;
    float strip3 = exp(-pow(sin(az + 0.35), 2.0) * 22.0) * exp(-pow((y - 0.22) / 0.10, 2.0));

    col += vec3(0.95, 0.58, 0.32) * strip1 * 0.85;
    col += vec3(0.32, 0.65, 0.98) * strip2 * 0.85;
    col += vec3(0.95, 0.92, 0.86) * strip3 * 0.55;

    return col;
  }

  // Checkerboard pattern with subtle anti-aliased grid
  vec3 evalCheckerAlbedo(vec3 p) {
    float scale = 1.15;
    vec2 uv = p.xz * scale;
    vec2 fw = fwidth(uv);
    vec2 fuzz = clamp(fw * 1.15, 0.001, 0.35);
    vec2 f = smoothstep(0.5 - fuzz, 0.5 + fuzz, fract(uv));
    float c1 = abs(f.x - f.y);

    // Subtle tile joint line
    vec2 edge = abs(fract(uv) - 0.5);
    float grout = 1.0 - smoothstep(0.475, 0.498, max(edge.x, edge.y));

    vec3 lightTile = vec3(0.87, 0.84, 0.78);
    vec3 darkTile  = vec3(0.14, 0.16, 0.20);
    vec3 tileCol = mix(darkTile, lightTile, c1);
    tileCol = mix(vec3(0.09, 0.10, 0.13), tileCol, 0.35 + 0.65 * grout);

    // Gentle distance fade into studio horizon
    float distFade = exp(-dot(p.xz, p.xz) * 0.0028);
    return mix(vec3(0.42, 0.41, 0.40), tileCol, distFade);
  }

  // Soft shadow + physically-motivated spherical-lens caustic from 16 area light samples
  void evalLightingOnFloor(vec3 p, vec3 lDir, vec3 lU, vec3 lV, out vec3 directLight, out vec3 causticLight) {
    directLight = vec3(0.0);
    causticLight = vec3(0.0);

    // 4x4 stratified deterministic samples on the area light
    const int N = 4;
    float invN = 1.0 / float(N);
    float totalWeight = 0.0;

    for (int iy = 0; iy < N; iy++) {
      for (int ix = 0; ix < N; ix++) {
        // Deterministic sub-cell Halton-like offset
        float jx = fract(sin(float(ix * 17 + iy * 31) * 12.9898) * 43758.5453) * 0.6 + 0.2;
        float jy = fract(sin(float(ix * 43 + iy * 19) * 78.233) * 43758.5453) * 0.6 + 0.2;
        float u = ((float(ix) + jx) * invN - 0.5) * 2.0 * LIGHT_HALF.x;
        float v = ((float(iy) + jy) * invN - 0.5) * 2.0 * LIGHT_HALF.y;

        vec3 samplePos = LIGHT_CENTER + lU * u + lV * v;
        vec3 toL = samplePos - p;
        float distL = length(toL);
        vec3 dirL = toL / distL;

        float ndotl = max(dot(vec3(0.0, 1.0, 0.0), dirL), 0.0);
        float atten = 18.0 / (distL * distL + 4.0);

        // Visibility against metal sphere
        vec2 hitMetal = intersectSphere(p + vec3(0.0, 0.002, 0.0), dirL, METAL_POS, METAL_R);
        float visMetal = (hitMetal.x > 0.0 && hitMetal.x < distL) ? 0.0 : 1.0;

        // Visibility against glass sphere (blocks direct unrefracted rays, lets partial ambient through)
        vec2 hitGlass = intersectSphere(p + vec3(0.0, 0.002, 0.0), dirL, GLASS_POS, GLASS_R);
        float visGlass = (hitGlass.x > 0.0 && hitGlass.x < distL) ? 0.14 : 1.0;

        directLight += LIGHT_COLOR * ndotl * atten * visMetal * visGlass;

        // Caustic focusing through the glass sphere from this light sample
        if (visMetal > 0.5) {
          vec3 axis = normalize(GLASS_POS - samplePos);
          if (axis.y < -0.05) {
            float tAxis = -samplePos.y / axis.y;
            vec3 pFocus = samplePos + axis * tAxis;

            // Distance from floor point p to the refracted optical axis
            vec3 dVec = p - pFocus;
            float dPerp = length(dVec - axis * dot(dVec, axis));

            // Projected shadow radius of glass sphere on the floor
            float distLG = length(GLASS_POS - samplePos);
            float distLP = length(pFocus - samplePos);
            float rShadow = GLASS_R * (distLP / max(distLG, 0.1));

            // Normalized radial coordinate inside the caustic cone
            float rNorm = dPerp / max(rShadow, 0.05);

            // Chromatic dispersion (R, G, B slightly different focal widths)
            float coreR = exp(-pow(rNorm / 0.165, 2.0)) * 2.6;
            float coreG = exp(-pow(rNorm / 0.155, 2.0)) * 2.7;
            float coreB = exp(-pow(rNorm / 0.145, 2.0)) * 2.6;

            // Subtle spherical aberration caustic ring
            float ringR = exp(-pow((rNorm - 0.42) / 0.095, 2.0)) * 0.55;
            float ringG = exp(-pow((rNorm - 0.40) / 0.090, 2.0)) * 0.55;
            float ringB = exp(-pow((rNorm - 0.38) / 0.085, 2.0)) * 0.55;

            vec3 cSample = vec3(coreR + ringR, coreG + ringG, coreB + ringB);
            causticLight += LIGHT_COLOR * cSample * atten * 0.85;
          }
        }
        totalWeight += 1.0;
      }
    }

    directLight /= totalWeight;
    causticLight /= totalWeight;
  }

  // Evaluate direct specular highlight from the area light on a sphere
  vec3 evalAreaLightSpecular(vec3 p, vec3 n, vec3 v, float shininess, vec3 lDir, vec3 lU, vec3 lV) {
    vec3 r = reflect(-v, n);
    bool frontFace;
    float tL = intersectAreaLight(p, r, lDir, lU, lV, frontFace);
    if (tL > 0.0 && frontFace) {
      return LIGHT_COLOR * 1.15;
    }
    // Soft glossy lobe toward light center
    vec3 toL = normalize(LIGHT_CENTER - p);
    vec3 h = normalize(toL + v);
    float spec = pow(max(dot(n, h), 0.0), shininess);
    return LIGHT_COLOR * spec * 0.25;
  }

  // Trace secondary ray (used for reflections and refracted rays)
  vec3 traceSecondary(vec3 ro, vec3 rd, int maxDepth, vec3 lDir, vec3 lU, vec3 lV) {
    vec3 throughput = vec3(1.0);
    vec3 accum = vec3(0.0);

    for (int bounce = 0; bounce < 4; bounce++) {
      if (bounce >= maxDepth) break;

      float tMin = INF;
      int hitType = 0; // 0: env, 1: floor, 2: metal, 3: glass, 4: light
      bool lightFront = false;

      float tFloor = intersectFloor(ro, rd);
      if (tFloor > 0.0 && tFloor < tMin) {
        tMin = tFloor;
        hitType = 1;
      }

      vec2 hMetal = intersectSphere(ro, rd, METAL_POS, METAL_R);
      if (hMetal.x > 0.0 && hMetal.x < tMin) {
        tMin = hMetal.x;
        hitType = 2;
      }

      vec2 hGlass = intersectSphere(ro, rd, GLASS_POS, GLASS_R);
      if (hGlass.x > 0.0 && hGlass.x < tMin) {
        tMin = hGlass.x;
        hitType = 3;
      }

      bool lFront;
      float tLight = intersectAreaLight(ro, rd, lDir, lU, lV, lFront);
      if (tLight > 0.0 && tLight < tMin) {
        tMin = tLight;
        hitType = 4;
        lightFront = lFront;
      }

      if (hitType == 0) {
        accum += throughput * evalEnvironment(rd);
        break;
      }

      if (hitType == 4) {
        vec3 lCol = lightFront ? LIGHT_COLOR * 1.35 : vec3(0.12, 0.13, 0.16);
        accum += throughput * lCol;
        break;
      }

      vec3 hitPos = ro + rd * tMin;

      if (hitType == 1) {
        vec3 albedo = evalCheckerAlbedo(hitPos);
        vec3 directL, causticL;
        evalLightingOnFloor(hitPos, lDir, lU, lV, directL, causticL);
        vec3 ambient = vec3(0.24, 0.27, 0.33);
        vec3 floorCol = albedo * (ambient + directL + causticL);
        accum += throughput * floorCol;
        break;
      }

      if (hitType == 2) {
        vec3 n = normalize(hitPos - METAL_POS);
        throughput *= vec3(0.94, 0.95, 0.97);
        ro = hitPos + n * 0.0015;
        rd = reflect(rd, n);
        continue;
      }

      if (hitType == 3) {
        vec3 n = normalize(hitPos - GLASS_POS);
        float cosTheta = max(dot(-rd, n), 0.0);
        float fresnel = schlickFresnel(cosTheta, 1.0, GLASS_IOR);
        vec3 reflDir = reflect(rd, n);

        // Refract into glass sphere
        vec3 tIn = refract(rd, n, 1.0 / GLASS_IOR);
        vec2 exitHit = intersectSphere(hitPos - n * 0.001, tIn, GLASS_POS, GLASS_R);
        vec3 pExit = (hitPos - n * 0.001) + tIn * exitHit.y;
        vec3 nExit = normalize(pExit - GLASS_POS);
        vec3 tOut = refract(tIn, -nExit, GLASS_IOR);
        if (length(tOut) < 0.001) {
          tOut = reflect(tIn, -nExit);
        }

        // Blend subtle reflection with main refraction
        accum += throughput * fresnel * evalEnvironment(reflDir) * 0.8;
        throughput *= (1.0 - fresnel) * vec3(0.95, 0.985, 1.0);
        ro = pExit + nExit * 0.0015;
        rd = normalize(tOut);
        continue;
      }
    }

    return accum;
  }

  // Trace primary camera ray with full reflection + refraction splitting
  vec3 tracePrimary(vec3 ro, vec3 rd, vec3 lDir, vec3 lU, vec3 lV) {
    float tMin = INF;
    int hitType = 0;
    bool lightFront = false;

    float tFloor = intersectFloor(ro, rd);
    if (tFloor > 0.0 && tFloor < tMin) {
      tMin = tFloor;
      hitType = 1;
    }

    vec2 hMetal = intersectSphere(ro, rd, METAL_POS, METAL_R);
    if (hMetal.x > 0.0 && hMetal.x < tMin) {
      tMin = hMetal.x;
      hitType = 2;
    }

    vec2 hGlass = intersectSphere(ro, rd, GLASS_POS, GLASS_R);
    if (hGlass.x > 0.0 && hGlass.x < tMin) {
      tMin = hGlass.x;
      hitType = 3;
    }

    bool lFront;
    float tLight = intersectAreaLight(ro, rd, lDir, lU, lV, lFront);
    if (tLight > 0.0 && tLight < tMin) {
      tMin = tLight;
      hitType = 4;
      lightFront = lFront;
    }

    if (hitType == 0) {
      return evalEnvironment(rd);
    }

    if (hitType == 4) {
      if (lightFront) {
        return LIGHT_COLOR * 1.45;
      }
      // Back housing of the softbox
      return vec3(0.10, 0.11, 0.14);
    }

    vec3 hitPos = ro + rd * tMin;

    if (hitType == 1) {
      vec3 albedo = evalCheckerAlbedo(hitPos);
      vec3 directL, causticL;
      evalLightingOnFloor(hitPos, lDir, lU, lV, directL, causticL);

      vec3 ambient = vec3(0.24, 0.27, 0.33);
      vec3 diffuse = albedo * (ambient + directL + causticL);

      // Subtle glossy floor reflection
      vec3 reflDir = reflect(rd, vec3(0.0, 1.0, 0.0));
      vec3 floorRefl = traceSecondary(hitPos + vec3(0.0, 0.002, 0.0), reflDir, 2, lDir, lU, lV);
      float fres = schlickFresnel(max(-rd.y, 0.0), 1.0, 1.38);
      return mix(diffuse, floorRefl, fres * 0.28);
    }

    if (hitType == 2) {
      vec3 n = normalize(hitPos - METAL_POS);
      vec3 reflDir = reflect(rd, n);
      vec3 reflCol = traceSecondary(hitPos + n * 0.0015, reflDir, 4, lDir, lU, lV);
      vec3 spec = evalAreaLightSpecular(hitPos, n, -rd, 240.0, lDir, lU, lV);
      return reflCol * vec3(0.93, 0.95, 0.98) + spec * 0.15;
    }

    if (hitType == 3) {
      vec3 n = normalize(hitPos - GLASS_POS);
      float cosTheta = max(dot(-rd, n), 0.0);
      float fresnel = schlickFresnel(cosTheta, 1.0, GLASS_IOR);

      // Reflection branch
      vec3 reflDir = reflect(rd, n);
      vec3 reflCol = traceSecondary(hitPos + n * 0.0015, reflDir, 3, lDir, lU, lV);

      // Refraction branch through sphere (two interfaces)
      vec3 tIn = refract(rd, n, 1.0 / GLASS_IOR);
      vec2 exitHit = intersectSphere(hitPos - n * 0.001, tIn, GLASS_POS, GLASS_R);
      vec3 pExit = (hitPos - n * 0.001) + tIn * exitHit.y;
      vec3 nExit = normalize(pExit - GLASS_POS);
      vec3 tOut = refract(tIn, -nExit, GLASS_IOR);

      if (length(tOut) < 0.001) {
        // Total internal reflection fallback
        vec3 tIn2 = reflect(tIn, -nExit);
        vec2 exitHit2 = intersectSphere(pExit - nExit * 0.001, tIn2, GLASS_POS, GLASS_R);
        vec3 pExit2 = (pExit - nExit * 0.001) + tIn2 * exitHit2.y;
        vec3 nExit2 = normalize(pExit2 - GLASS_POS);
        tOut = refract(tIn2, -nExit2, GLASS_IOR);
        if (length(tOut) < 0.001) tOut = tIn2;
        pExit = pExit2;
        nExit = nExit2;
      }

      vec3 refrCol = traceSecondary(pExit + nExit * 0.0015, normalize(tOut), 3, lDir, lU, lV);
      // Subtle optical crown-glass absorption tint
      refrCol *= vec3(0.94, 0.985, 1.0);

      // Subtle rim/caustic glow inside glass
      vec3 spec = evalAreaLightSpecular(hitPos, n, -rd, 320.0, lDir, lU, lV);
      return mix(refrCol, reflCol, fresnel) + spec * 0.08;
    }

    return vec3(0.0);
  }

  vec3 acesToneMap(vec3 x) {
    float a = 2.51;
    float b = 0.03;
    float c = 2.43;
    float d = 0.59;
    float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
  }

  void main() {
    vec3 lDir, lU, lV;
    getLightBasis(lDir, lU, lV);

    // Smooth half-circle orbit over 10 seconds
    float u = clamp(uTime / 10.0, 0.0, 1.0);
    float smoothU = mix(u, u * u * (3.0 - 2.0 * u), 0.45);
    float theta = -0.35 + PI * smoothU;

    float camRadius = 6.25;
    float camHeight = 2.55 + 0.22 * sin(PI * smoothU);
    vec3 camPos = vec3(sin(theta) * camRadius, camHeight, cos(theta) * camRadius);
    vec3 camTarget = vec3(0.0, 1.18, 0.0);

    vec3 forward = normalize(camTarget - camPos);
    vec3 right   = normalize(cross(forward, vec3(0.0, 1.0, 0.0)));
    vec3 up      = normalize(cross(right, forward));

    float aspect = uResolution.x / uResolution.y;
    float focal  = 1.48;

    // 2x2 rotated-grid deterministic super-sampling for crisp edges
    vec2 offsets[4];
    offsets[0] = vec2(-0.375, -0.125);
    offsets[1] = vec2( 0.125, -0.375);
    offsets[2] = vec2( 0.375,  0.125);
    offsets[3] = vec2(-0.125,  0.375);

    vec3 totalCol = vec3(0.0);
    for (int i = 0; i < 4; i++) {
      vec2 fragCoord = gl_FragCoord.xy + offsets[i];
      vec2 ndc = (fragCoord / uResolution) * 2.0 - 1.0;
      vec2 screen = vec2(ndc.x * aspect, ndc.y);
      vec3 rd = normalize(forward * focal + right * screen.x + up * screen.y);
      totalCol += tracePrimary(camPos, rd, lDir, lU, lV);
    }
    totalCol *= 0.25;

    // Subtle top-left readability vignette for typography
    float topVignette = smoothstep(0.45, 1.0, vUv.y) * smoothstep(0.65, 0.0, vUv.x);
    totalCol *= (1.0 - 0.28 * topVignette);

    totalCol = acesToneMap(totalCol);
    totalCol = pow(totalCol, vec3(1.0 / 2.2));

    fragColor = vec4(totalCol, 1.0);
  }`;

  function compileShader(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      const info = gl.getShaderInfoLog(shader);
      gl.deleteShader(shader);
      throw new Error('Shader compile error: ' + info);
    }
    return shader;
  }

  const vs = compileShader(gl.VERTEX_SHADER, vertSrc);
  const fs = compileShader(gl.FRAGMENT_SHADER, fragSrc);

  const program = gl.createProgram();
  gl.attachShader(program, vs);
  gl.attachShader(program, fs);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    throw new Error('Program link error: ' + gl.getProgramInfoLog(program));
  }

  const uTimeLoc = gl.getUniformLocation(program, 'uTime');
  const uResLoc  = gl.getUniformLocation(program, 'uResolution');

  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.useProgram(program);
  gl.viewport(0, 0, WIDTH, HEIGHT);
  gl.uniform2f(uResLoc, WIDTH, HEIGHT);

  function renderAt(t) {
    const clampedT = Math.max(0.0, Math.min(DUR, Number(t) || 0.0));
    gl.useProgram(program);
    gl.bindVertexArray(vao);
    gl.uniform1f(uTimeLoc, clampedT);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.finish();
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  const init = async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderAt(0.0);
    window.READY = true;
  };

  init();
})();
</script>
</body>
</html>
```
