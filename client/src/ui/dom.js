// Küçük DOM yardımcıları ve simge parçaları.
import MAP from './ikonlar.json';
import { ITEMS } from '../game/data.js';
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
export const el = (cls, html = '', tag = 'div') => { const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; return e; };
export const ikn = id => { const i = MAP.m[id] ?? 0, x = i % MAP.n, y = i / MAP.n | 0; return `<i class="ikn" style="background-position:${x / (MAP.n - 1) * 100}% ${y / (MAP.r - 1) * 100}%"></i>`; };
export const yuva = (s, i, o = {}) => { const I = s && ITEMS[s.id]; return `<button class="yv${I?.ra ? ' r' + I.ra : ''}${o.on ? ' on' : ''}${o.c ? ' ' + o.c : ''}" data-i="${i}"${o.k ? ` data-k="${o.k}"` : ''}${I ? ` aria-label="${I.ad} ${s.n}"` : ' aria-label="Boş yuva"'}>${I ? ikn(s.id) + (s.n > 1 ? `<small>${s.n}</small>` : '') : o.ic || ''}</button>`; };
export const on = (root, ev, sel, f) => root.addEventListener(ev, e => { const t = e.target.closest?.(sel); if (t && root.contains(t)) f(t, e); });
export const sure = s => s < 3600 ? Math.round(s / 60) + ' dk' : (s / 3600).toFixed(1).replace('.', ',') + ' sa';
