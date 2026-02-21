import { byId, post } from './api.js';

byId('convert').addEventListener('submit', async (event) => {
  event.preventDefault();
  byId('status').textContent = 'Converting…';
  try {
    const { result } = await post('/api/transliterate', { text: byId('text').value, langFrom: byId('from').value, langTo: byId('to').value });
    byId('result').value = result;
    byId('status').textContent = '';
  } catch (error) {
    byId('status').textContent = error.message;
  }
});

byId('copy').addEventListener('click', async () => {
  if (!byId('result').value) return;
  await navigator.clipboard.writeText(byId('result').value);
  byId('status').textContent = 'Copied.';
});
