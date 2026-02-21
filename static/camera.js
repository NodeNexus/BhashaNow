import { byId, post } from './api.js';

const LONGEST_SIDE = 1600;
let picture = '';

/** Shrink the photo in the browser, so a phone does not upload 10 MB. */
async function shrink(file) {
  const image = await createImageBitmap(file);
  const scale = Math.min(1, LONGEST_SIDE / Math.max(image.width, image.height));
  const canvas = Object.assign(document.createElement('canvas'), { width: Math.round(image.width * scale), height: Math.round(image.height * scale) });
  canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL('image/jpeg', 0.9);
}

byId('file').addEventListener('change', async () => {
  const [file] = byId('file').files;
  if (!file) return;
  try {
    picture = await shrink(file);
    byId('preview').src = picture;
    byId('preview').hidden = false;
    byId('prompt').hidden = true;
  } catch {
    byId('status').textContent = 'That file is not a picture this browser can open.';
  }
});

byId('scan').addEventListener('submit', async (event) => {
  event.preventDefault();
  if (!picture) { byId('status').textContent = 'Choose a photo first.'; return; }
  const button = event.submitter;
  button.disabled = true;
  byId('status').textContent = 'Reading. The first picture in a language can take a minute.';
  try {
    const data = await post('/process_image', { image: picture, langFrom: byId('from').value, langTo: byId('to').value });
    byId('original').value = data.originalText;
    byId('result').value = data.transliteratedText;
    byId('status').textContent = `${data.originalText ? '' : 'No text found. '}${data.scansLeft} scans left`;
  } catch (error) {
    byId('status').textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
