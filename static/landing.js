import { byId, post } from './api.js';

const targets = { hindi: 'hi', gujarati: 'gu', bengali: 'bn', telugu: 'te', english: 'en' };
let timer;

async function show() {
  const text = byId('word').value.trim();
  if (!text) return;
  const latin = /^[\p{Script=Latin}\P{L}]+$/u.test(text);
  try {
    const { results } = await post('/api/transliterate', { text, langFrom: latin ? 'english' : 'hindi', langTo: Object.keys(targets) });
    if (byId('word').value.trim() !== text) return;  // a newer word is on its way
    byId('board').replaceChildren(...Object.entries(targets).map(([key, code]) => {
      const line = document.createElement('p');
      line.lang = code;
      line.textContent = results[key];
      return line;
    }));
  } catch { /* the board keeps showing the last word */ }
}

byId('word').addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(show, 250); });
byId('try').addEventListener('submit', (event) => { event.preventDefault(); show(); });
