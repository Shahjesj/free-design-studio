/* Free Design Studio — canvas editor (original code). */
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
let design = {id: null, name: 'Untitled design', width: 1080, height: 1080, background: '#FFFFFF', elements: []};
let selected = null;
let past = [], future = [];
let drag = null, lastUploadDataUrl = null;

const $ = id => document.getElementById(id);
const uid = () => Math.random().toString(36).slice(2, 10);
const clone = o => JSON.parse(JSON.stringify(o));

function snapshot() { past.push(clone(design)); if (past.length > 50) past.shift(); future = []; }
function undo() { if (!past.length) return; future.push(clone(design)); design = past.pop(); selected = null; render(); syncProps(); }
function redo() { if (!future.length) return; past.push(clone(design)); design = future.pop(); selected = null; render(); syncProps(); }

function wrapText(text, maxW) {
  const out = [];
  for (const para of String(text).split('\n')) {
    const words = para.split(' ').filter(Boolean);
    if (!words.length) { out.push(''); continue; }
    let cur = words[0];
    for (const w of words.slice(1)) {
      if (ctx.measureText(cur + ' ' + w).width <= maxW) cur += ' ' + w;
      else { out.push(cur); cur = w; }
    }
    out.push(cur);
  }
  return out;
}

const imgCache = {};
function drawImage(el, done) {
  const img = imgCache[el.data] || (imgCache[el.data] = new Image());
  if (img.complete && img.naturalWidth) { ctx.drawImage(img, el.x, el.y, el.w, el.h); done(); }
  else img.onload = () => { render(); done(); };
}

function render() {
  canvas.width = design.width; canvas.height = design.height;
  ctx.fillStyle = design.background; ctx.fillRect(0, 0, design.width, design.height);
  let pending = design.elements.length;
  if (!pending) finish();
  design.elements.forEach(el => {
    ctx.save();
    if (el.rotation) { ctx.translate(el.x + el.w / 2, el.y + el.h / 2); ctx.rotate(el.rotation * Math.PI / 180); ctx.translate(-el.x - el.w / 2, -el.y - el.h / 2); }
    if (el.type === 'rect') { ctx.fillStyle = el.fill; ctx.fillRect(el.x, el.y, el.w, el.h); if (el.outline) { ctx.strokeStyle = el.outline; ctx.lineWidth = 3; ctx.strokeRect(el.x, el.y, el.w, el.h); } }
    else if (el.type === 'ellipse') { ctx.fillStyle = el.fill; ctx.beginPath(); ctx.ellipse(el.x + el.w / 2, el.y + el.h / 2, el.w / 2, el.h / 2, 0, 0, 2 * Math.PI); ctx.fill(); }
    else if (el.type === 'line') { ctx.strokeStyle = el.color; ctx.lineWidth = el.thickness || 4; ctx.beginPath(); ctx.moveTo(el.x, el.y + el.h / 2); ctx.lineTo(el.x + el.w, el.y + el.h / 2); ctx.stroke(); }
    else if (el.type === 'text') {
      ctx.fillStyle = el.color; ctx.font = `${el.bold ? 'bold ' : ''}${el.font_size}px ${el.font === 'serif' ? 'Georgia, serif' : el.font === 'mono' ? 'monospace' : 'system-ui, sans-serif'}`;
      ctx.textBaseline = 'top';
      const lines = wrapText(el.text, el.w); const lh = el.font_size * 1.25;
      lines.forEach((line, i) => {
        let lx = el.x;
        if (el.align === 'center') lx = el.x + (el.w - ctx.measureText(line).width) / 2;
        if (el.align === 'right') lx = el.x + el.w - ctx.measureText(line).width;
        ctx.fillText(line, lx, el.y + i * lh);
      });
    }
    else if (el.type === 'image') { drawImage(el, () => {}); }
    ctx.restore();
    if (--pending === 0) finish();
  });
  function finish() {
    if (selected) {
      const el = design.elements.find(e => e.id === selected);
      if (el) {
        ctx.strokeStyle = '#f59e0b'; ctx.lineWidth = 3; ctx.setLineDash([8, 6]);
        ctx.strokeRect(el.x - 4, el.y - 4, el.w + 8, el.h + 8); ctx.setLineDash([]);
        ctx.fillStyle = '#f59e0b'; ctx.fillRect(el.x + el.w - 8, el.y + el.h - 8, 16, 16);
      }
    }
    $('designName').textContent = design.name;
    $('designSize').textContent = design.width + '×' + design.height;
    $('bgColor').value = design.background;
    $('nameInput').value = design.name;
  }
}

function toCanvas(e) {
  const r = canvas.getBoundingClientRect();
  return { x: (e.clientX - r.left) * design.width / r.width, y: (e.clientY - r.top) * design.height / r.height };
}
function hit(p) {
  for (let i = design.elements.length - 1; i >= 0; i--) {
    const el = design.elements[i];
    if (p.x >= el.x && p.x <= el.x + el.w && p.y >= el.y && p.y <= el.y + el.h) return el;
  }
  return null;
}
canvas.addEventListener('pointerdown', e => {
  const p = toCanvas(e); const el = hit(p);
  if (el) {
    selected = el.id;
    const onHandle = p.x > el.x + el.w - 20 && p.y > el.y + el.h - 20;
    drag = { el, mode: onHandle ? 'resize' : 'move', dx: p.x - el.x, dy: p.y - el.y, orig: clone(el) };
    canvas.setPointerCapture(e.pointerId);
  } else { selected = null; drag = null; }
  render(); syncProps();
});
canvas.addEventListener('pointermove', e => {
  if (!drag) return;
  const p = toCanvas(e);
  if (drag.mode === 'move') { drag.el.x = p.x - drag.dx; drag.el.y = p.y - drag.dy; }
  else { drag.el.w = Math.max(20, p.x - drag.el.x); drag.el.h = Math.max(20, p.y - drag.el.y); }
  render();
});
canvas.addEventListener('pointerup', () => {
  if (drag && JSON.stringify(drag.orig) !== JSON.stringify(drag.el)) { past.push(clone({...design, elements: design.elements.map(e => e.id === drag.el.id ? drag.orig : e)})); future = []; }
  drag = null; syncProps();
});
canvas.addEventListener('dblclick', e => {
  const el = hit(toCanvas(e));
  if (el && el.type === 'text') {
    const t = prompt('Edit text:', el.text);
    if (t !== null) { snapshot(); el.text = t; render(); syncProps(); }
  }
});

function syncProps() {
  const box = $('props');
  const el = design.elements.find(e => e.id === selected);
  if (!el) { box.innerHTML = '<p class="hint">Select an element to edit it.</p>'; return; }
  let html = `<p><b>${el.type}</b> · ${Math.round(el.w)}×${Math.round(el.h)}</p>`;
  if (el.type === 'text') {
    html += `<label>Text<textarea id="pText">${el.text.replace(/</g, '&lt;')}</textarea></label>
    <label>Font size <input type="number" id="pSize" value="${el.font_size}" min="6" max="400"></label>
    <label>Font <select id="pFont"><option value="sans">Sans</option><option value="serif">Serif</option><option value="mono">Mono</option></select></label>
    <label>Colour <input type="color" id="pColor" value="${el.color}"></label>
    <label>Align <select id="pAlign"><option value="left">Left</option><option value="center">Centre</option><option value="right">Right</option></select></label>
    <label><input type="checkbox" id="pBold" ${el.bold ? 'checked' : ''}> Bold</label>`;
  } else if (el.type === 'rect' || el.type === 'ellipse') {
    html += `<label>Fill <input type="color" id="pFill" value="${el.fill}"></label>`;
  } else if (el.type === 'line') {
    html += `<label>Colour <input type="color" id="pColor" value="${el.color}"></label>`;
  }
  html += `<label>Rotation <input type="number" id="pRot" value="${el.rotation || 0}" min="-180" max="180"></label>`;
  box.innerHTML = html;
  const bind = (id, fn) => { const n = $(id); if (n) n.onchange = () => { snapshot(); fn(n); render(); }; };
  bind('pText', n => el.text = n.value);
  bind('pSize', n => el.font_size = +n.value);
  bind('pFont', n => { el.font = n.value; $('pFont').value = el.font; });
  bind('pColor', n => el.color = n.value);
  bind('pAlign', n => el.align = n.value);
  bind('pBold', n => el.bold = n.checked);
  bind('pFill', n => el.fill = n.value);
  bind('pRot', n => el.rotation = +n.value);
  const pf = $('pFont'); if (pf) pf.value = el.font;
  const pa = $('pAlign'); if (pa) pa.value = el.align || 'left';
}

async function api(path, opts) { const r = await fetch(path, opts); if (!r.ok) throw new Error(await r.text()); return r; }

async function loadTemplates() {
  const tpl = await (await api('/api/templates')).json();
  $('templates').innerHTML = tpl.map(t => `<button class="tpl" data-tpl="${t.id}"><b>${t.name}</b><small>${t.kind} · ${t.width}×${t.height}</small></button>`).join('');
  document.querySelectorAll('[data-tpl]').forEach(b => b.onclick = async () => {
    design = await (await api('/api/templates/' + b.dataset.tpl)).json();
    selected = null; past = []; future = []; render(); syncProps();
  });
}
async function loadSaved() {
  const list = await (await api('/api/designs')).json();
  $('saved').innerHTML = list.length ? list.map(d => `<button class="tpl" data-saved="${d.id}"><b>${d.name}</b><small>${d.width}×${d.height} · ${d.elements.length} elements</small></button>`).join('') : '<p class="hint">No saved designs yet.</p>';
  document.querySelectorAll('[data-saved]').forEach(b => b.onclick = async () => {
    design = await (await api('/api/designs/' + b.dataset.saved)).json();
    selected = null; past = []; future = []; render(); syncProps();
  });
}

document.querySelectorAll('[data-add]').forEach(b => b.onclick = () => {
  snapshot();
  const base = { id: uid(), x: 120, y: 120, w: 400, h: 120, rotation: 0 };
  if (b.dataset.add === 'text') design.elements.push({...base, type: 'text', text: 'Double-click to edit', font_size: 48, font: 'sans', bold: true, color: '#111111', align: 'left'});
  if (b.dataset.add === 'rect') design.elements.push({...base, type: 'rect', fill: '#3B82F6', outline: ''});
  if (b.dataset.add === 'ellipse') design.elements.push({...base, type: 'ellipse', fill: '#F59E0B'});
  if (b.dataset.add === 'line') design.elements.push({...base, type: 'line', color: '#111111', thickness: 4, h: 10});
  selected = design.elements[design.elements.length - 1].id;
  render(); syncProps();
});

$('imgUpload').onchange = e => {
  const f = e.target.files[0]; if (!f) return;
  const reader = new FileReader();
  reader.onload = () => {
    lastUploadDataUrl = reader.result; snapshot();
    const img = new Image();
    img.onload = () => {
      const scale = Math.min(1, 500 / img.width);
      design.elements.push({id: uid(), type: 'image', x: 100, y: 100, w: img.width * scale, h: img.height * scale, rotation: 0, data: reader.result});
      selected = design.elements[design.elements.length - 1].id; render(); syncProps();
    };
    img.src = reader.result;
  };
  reader.readAsDataURL(f);
};

$('bgBtn').onclick = async () => {
  if (!lastUploadDataUrl) { $('bgHint').textContent = 'Upload an image first.'; return; }
  $('bgHint').textContent = 'Removing background…';
  const blob = await (await fetch(lastUploadDataUrl)).blob();
  const fd = new FormData(); fd.append('file', blob, 'image.png');
  try {
    const r = await fetch('/api/remove-bg', {method: 'POST', body: fd});
    if (!r.ok) throw new Error(await r.text());
    const method = r.headers.get('X-Remove-Method');
    const b = await r.blob();
    const reader = new FileReader();
    reader.onload = () => {
      snapshot();
      const el = design.elements.find(e => e.type === 'image' && e.data === lastUploadDataUrl);
      if (el) el.data = reader.result;
      lastUploadDataUrl = reader.result;
      $('bgHint').textContent = method === 'rembg' ? 'Background removed (AI).' : 'Background removed (solid-background fallback — install rembg for AI removal).';
      render();
    };
    reader.readAsDataURL(b);
  } catch (err) { $('bgHint').textContent = 'Background removal failed: ' + err.message; }
};

$('undoBtn').onclick = undo; $('redoBtn').onclick = redo;
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); }
});
$('saveBtn').onclick = async () => {
  design.name = $('nameInput').value || 'Untitled design';
  await api('/api/designs', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(design)});
  await loadSaved(); alert('Design saved locally.');
};
$('exportBtn').onclick = async () => {
  const fmt = $('exportFmt').value;
  const r = await api('/api/export?format=' + fmt, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(design)});
  const blob = await r.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = (design.name || 'design').replace(/\s+/g, '-').toLowerCase() + '.' + fmt; a.click();
};
$('resizeBtn').onclick = async () => {
  const [w, h] = $('presetSel').value.split('x').map(Number);
  snapshot();
  design = await (await api(`/api/resize?width=${w}&height=${h}`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(design)})).json();
  render(); syncProps();
};
$('bgColor').onchange = e => { snapshot(); design.background = e.target.value; render(); };
$('nameInput').onchange = e => { design.name = e.target.value; render(); };
$('newBtn').onclick = async () => { design = await (await api('/api/blank')).json(); selected = null; past = []; future = []; render(); syncProps(); };
$('delBtn').onclick = () => { if (!selected) return; snapshot(); design.elements = design.elements.filter(e => e.id !== selected); selected = null; render(); syncProps(); };
$('dupBtn').onclick = () => {
  const el = design.elements.find(e => e.id === selected); if (!el) return;
  snapshot(); const c = clone(el); c.id = uid(); c.x += 30; c.y += 30;
  design.elements.push(c); selected = c.id; render(); syncProps();
};

loadTemplates(); loadSaved(); render(); syncProps();
