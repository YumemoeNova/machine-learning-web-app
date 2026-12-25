import {predictCountry, predictDigit, prepare} from './model.js';

const $ = id => document.getElementById(id);
const canvas = $('ink'), ctx = canvas.getContext('2d', {willReadFrequently:true});
const thumb = $('input').getContext('2d');
const countries = ['澳大利亚','加拿大','德国','英国','美国'];
const examples = {'伦敦':[51.51,-0.13], '多伦多':[43.65,-79.38], '柏林':[52.52,13.41],
                  '悉尼':[-33.87,151.21], '西雅图':[47.61,-122.33]};
const paths = [
  'M119 93 Q197 83 303 95 Q229 186 171 309',
  'M112 148 C127 49 313 55 285 161 C268 219 172 257 110 310 Q206 305 305 314',
  'M276 77 C190 100 79 270 161 315 C271 373 341 171 236 173 Q170 169 124 255',
  'M207 81 C93 77 70 338 197 329 C319 322 335 73 207 81',
  'M129 113 C202 38 359 90 199 193 C369 145 266 393 116 298'
];
let current = 0, demo = true, strokes = [], pointer = null, isUfo = false;
let weights, forest, loadError = false;
const percent = p => (Math.min(1, p) * 100).toFixed(1) + '%';

function display(scores, status) {
  const labels = isUfo ? countries : Array.from('0123456789');
  const best = scores ? scores.indexOf(Math.max(...scores)) : -1;
  $('winner').textContent = labels[best] ?? '—';
  $('confidence').textContent = scores ? '模型得分  ' + percent(scores[best]) : '';
  $('state').textContent = loadError ? '加载失败，请刷新重试' : status;
  $('bars').classList.toggle('countries', isUfo);
  $('bars').replaceChildren(...labels.map((label,i) => {
    const row = document.createElement('div');
    row.className = 'row' + (best === i ? ' best' : '');
    const name = document.createElement('b'), track = document.createElement('div');
    const fill = document.createElement('i'), number = document.createElement('span');
    name.textContent = label;
    track.className = 'track';
    fill.style.width = scores ? percent(scores[i]) : '0%';
    number.textContent = scores ? percent(scores[i]) : '—';
    track.append(fill);
    row.append(name,track,number);
    return row;
  }));
}

function paint() {
  ctx.clearRect(0,0,420,420);
  ctx.strokeStyle = 'white';
  ctx.lineWidth = 26;
  ctx.lineCap = ctx.lineJoin = 'round';
  if (demo) ctx.stroke(new Path2D(paths[current]));
  for (const path of strokes) {
    ctx.beginPath();
    ctx.moveTo(...path[0]);
    for (const pt of path) ctx.lineTo(...pt);
    ctx.stroke();
  }
  $('hint').hidden = !demo && strokes.length > 0;
  $('hint').textContent = demo ? '直接书写即可替换示例' : '请写一个 0–9 的数字';
  $('mode').textContent = demo ? '示例笔迹' : '自由书写';
  $('undo').disabled = strokes.length === 0;
  $('clear').disabled = !demo && !strokes.length;
}

function classify() {
  if (isUfo) return;
  const input = prepare(canvas);
  thumb.clearRect(0,0,28,28);
  if (!input) return display(null, strokes.length ? '笔迹太小，请写大一些' : '等待书写');
  const pixels = thumb.createImageData(28,28);
  input.forEach((x,i) => pixels.data.set([255,255,255, x*255], i*4));
  thumb.putImageData(pixels,0,0);
  if (!weights) return display(null, '正在加载模型…');
  const scores = predictDigit(input, weights);
  display(scores, Math.max(...scores) < .8 ? '结果不确定，可以重写' : '按数字顺序排列');
}

function point(e) {
  const box = canvas.getBoundingClientRect();
  return [(e.clientX-box.left)*420/box.width,(e.clientY-box.top)*420/box.height];
}
canvas.onpointerdown = e => {
  if (pointer !== null || e.button !== 0) return;
  pointer = e.pointerId;
  canvas.setPointerCapture(pointer);
  demo = false;
  strokes.push([point(e)]);
  paint();
};
canvas.onpointermove = e => {
  if (pointer !== e.pointerId) return;
  strokes.at(-1).push(point(e));
  paint();
};
canvas.onlostpointercapture = e => {
  if (pointer !== e.pointerId) return;
  pointer = null;
  classify();
};
$('sample').onclick = () => {
  current = (current+1) % paths.length;
  demo = true;
  strokes = [];
  paint(); classify();
};
$('undo').onclick = () => { strokes.pop(); paint(); classify(); };
$('clear').onclick = () => { demo = false; strokes = []; paint(); classify(); };

function country() {
  if (!isUfo) return;
  if (!$('sighting').checkValidity()) return display(null,'请检查输入范围');
  if (!forest) return display(null,'正在加载模型…');
  const values = ['seconds','lat','lon'].map(id => $(id).valueAsNumber);
  display(predictCountry(values, forest), '五个候选国家');
}
function pickCity(name) {
  for (const button of $('cities').children)
    button.setAttribute('aria-pressed',button.textContent === name);
  if (name) {
    [$('lat').value, $('lon').value] = examples[name];
    country();
  }
}
for (const name of Object.keys(examples)) {
  const button = document.createElement('button');
  button.type = 'button'; button.textContent = name;
  button.onclick = () => pickCity(name);
  $('cities').append(button);
}
$('sighting').oninput = e => {
  if (e.target.id !== 'seconds') pickCity(null);
  display(null, '点击预测国家查看结果');
};
$('sighting').onsubmit = e => { e.preventDefault(); country(); };

function selectTab(ufo) {
  isUfo = ufo;
  $('pad').hidden = document.querySelector('figure').hidden = ufo;
  $('record').hidden = $('note').hidden = !ufo;
  $('digits').setAttribute('aria-pressed', !ufo);
  $('ufo').setAttribute('aria-pressed', ufo);
  $('title').textContent = ufo ? 'UFO 目击地预测' : '手写数字识别';
  $('subtitle').textContent = ufo ? '选择示例城市或输入坐标，预测目击报告来自哪个国家。' :
    '用鼠标或手指写下一个数字，抬笔后自动识别。';
  $('model').textContent = ufo ? '随机森林 · 72 棵树' : '卷积神经网络 · CNN';
  if (ufo) country(); else classify();
}
$('digits').onclick = () => selectTab(false);
$('ufo').onclick = () => selectTab(true);
pickCity('伦敦');
paint();
selectTab(location.hash === '#ufo');

async function load(file) {
  const response = await fetch(file);
  if (!response.ok) throw Error(file);
  return response;
}
Promise.allSettled([
  load('digits.bin').then(r => r.arrayBuffer()).then(data => {
    weights = new Float32Array(data);
    if (!isUfo && pointer === null) classify();
  }),
  load('forest.json').then(r => r.json()).then(data => { forest = data; country(); })
]).then(results => {
  if (results.some(r => r.status === 'rejected')) {
    loadError = true;
    $('state').textContent = '加载失败，请刷新重试';
  }
});
