// Browser inference for the fixed graphs in export_web.py. All tensors are CHW.
export function predictDigit(image, weights) {
  let pos = 0, side = 28, channels = 1, data = image;
  const take = n => weights.subarray(pos, pos += n);
  for (const count of [24, 48, 80]) {
    for (let layer = 0; layer < 2; layer++) {
      const kernel = take(count * channels * 9), bias = take(count);
      const stride = side + 2, area = side * side;
      const padded = new Float32Array(channels * stride * stride);
      for (let c = 0; c < channels; c++) {
        for (let y = 0; y < side; y++) {
          const k = c * area + y * side;
          padded.set(data.subarray(k, k + side), c * stride * stride + (y + 1) * stride + 1);
        }
      }
      const result = new Float32Array(area * count);
      for (let f = 0; f < count; f++) {
        const start = f * area;
        result.fill(bias[f], start, start + area);
        for (let c = 0; c < channels; c++) {
          const k = (f * channels + c) * 9;
          for (let y = 0; y < side; y++) {
            let p = (c * stride + y) * stride;
            for (let x = 0; x < side; x++, p++) {
              const q = p + stride, r = q + stride;
              result[start + y * side + x] +=
                padded[p]*kernel[k] + padded[p+1]*kernel[k+1] + padded[p+2]*kernel[k+2] +
                padded[q]*kernel[k+3] + padded[q+1]*kernel[k+4] + padded[q+2]*kernel[k+5] +
                padded[r]*kernel[k+6] + padded[r+1]*kernel[k+7] + padded[r+2]*kernel[k+8];
            }
          }
        }
      }
      for (let i = 0; i < result.length; i++) result[i] = Math.max(0, result[i]);
      data = result;
      channels = count;
    }
    const half = Math.floor(side / 2);
    const pooled = new Float32Array(channels * half * half);
    let index = 0;
    for (let c = 0; c < channels; c++) {
      for (let y = 0; y < half; y++) {
        for (let x = 0; x < half; x++) {
          const k = (c * side + 2*y) * side + 2*x;
          pooled[index++] = Math.max(data[k], data[k+1], data[k+side], data[k+side+1]);
        }
      }
    }
    data = pooled;
    side = half;
  }
  for (const n of [128, 10]) {
    const w = take(n * data.length), b = take(n), out = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      let v = b[i];
      for (let j = 0; j < data.length; j++) v += data[j] * w[i * data.length + j];
      out[i] = n === 10 ? v : Math.max(0, v);
    }
    data = out;
  }
  if (pos !== weights.length) throw Error("Unexpected model size");
  const peak = Math.max(...data);
  const exp = Array.from(data, x => Math.exp(x - peak));
  const sum = exp.reduce((a, b) => a + b);
  return exp.map(x => x / sum);
}

export function predictCountry(features, {roots, nodes}) {
  const x = new Float32Array(features), scores = Array(5).fill(0);
  for (const root of roots) {
    let row = nodes[root];
    while (row.length === 4) row = nodes[x[row[0]] <= row[1] ? row[2] : row[3]];
    row.forEach((v, i) => scores[i] += v);
  }
  return scores;
}

// Use alpha as ink strength. Crop, area-average, then center on the ink centroid.
export function prepare(canvas) {
  const n = canvas.width;
  const rgba = canvas.getContext('2d').getImageData(0, 0, n, n).data;
  let x0 = n, y0 = n, x1 = -1, y1 = -1;
  for (let i = 0; i < n*n; i++) {
    if (rgba[4*i+3] < 38) continue;
    const x = i % n, y = Math.floor(i / n);
    x0 = Math.min(x0, x); x1 = Math.max(x1, x);
    y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  const width = x1-x0+1, height = y1-y0+1;
  const size = Math.max(width, height);
  if (size < n * 0.1) return null;
  const w = Math.max(1, Math.round(20*width/size)), h = Math.max(1, Math.round(20*height/size));
  const patch = new Float32Array(w*h);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const bucket = Math.floor(y*h/height)*w + Math.floor(x*w/width);
      patch[bucket] += rgba[4*((y+y0)*n+x+x0)+3] / 255;
    }
  }
  let mass = 0, mx = 0, my = 0;
  for (let i = 0; i < patch.length; i++) {
    const value = patch[i] = Math.min(1, patch[i]*w*h/(width*height));
    mass += value; mx += value*(i%w); my += value*Math.floor(i/w);
  }
  const offset = (moment, extent) => Math.max(0, Math.min(28-extent, Math.round(13.5-moment/mass)));
  const left = offset(mx, w), top = offset(my, h), result = new Float32Array(784);
  for (let y = 0; y < h; y++) result.set(patch.subarray(y*w, (y+1)*w), (top+y)*28+left);
  return result;
}
