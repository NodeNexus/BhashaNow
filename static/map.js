/* global L */
import { byId, post } from './api.js';

const RADIUS = 1500;
const map = L.map('map').setView([21.1458, 79.0882], 12);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(map);
const places = L.layerGroup().addTo(map);
const say = (text) => { byId('map-status').textContent = text; };

/** Build the popup from text nodes: place names come from the internet. */
function popup(name) {
  const box = Object.assign(document.createElement('div'), { className: 'place' });
  const own = document.createElement('b');
  own.textContent = '…';
  box.append(own, name);
  return { box, own };
}

function addPlace({ lat, lon, tags }) {
  const hindi = tags['name:hi'] || (/\p{Script=Devanagari}/u.test(tags.name) ? tags.name : '');
  const { box, own } = popup(tags.name);
  L.marker([lat, lon]).addTo(places).bindPopup(box).on('popupopen', async () => {
    if (own.dataset.done) return;
    try {
      const { result } = await post('/api/transliterate', { text: hindi || tags.name, langFrom: hindi ? 'hindi' : 'english', langTo: byId('map').dataset.language });
      own.textContent = result;
      own.dataset.done = '1';
    } catch (error) { own.textContent = error.message; }
  });
}

async function search({ coords }) {
  const here = [coords.latitude, coords.longitude];
  map.setView(here, 15);
  L.circleMarker(here, { radius: 9, color: '#c8472f' }).addTo(places).bindPopup('You are here');
  say('Looking for places…');
  const query = `[out:json][timeout:20];node(around:${RADIUS},${here})[name][~"^(amenity|shop|tourism|railway|highway)$"~"."];out 80;`;
  const response = await fetch('https://overpass-api.de/api/interpreter', { method: 'POST', body: new URLSearchParams({ data: query }) });
  if (!response.ok) throw new Error();
  const { elements } = await response.json();
  elements.forEach(addPlace);
  say(elements.length ? `${elements.length} places within 1.5 km. Open one to see its name.` : 'No named places within 1.5 km.');
}

byId('locate').addEventListener('click', () => {
  if (!navigator.geolocation) { say('This browser cannot share a location.'); return; }
  say('Waiting for your location…');
  places.clearLayers();
  navigator.geolocation.getCurrentPosition(
    (position) => search(position).catch(() => say('OpenStreetMap did not answer. Try again in a minute.')),
    () => say('Your location is blocked. Allow it in the browser to use the map.'),
    { timeout: 10000 },
  );
});
