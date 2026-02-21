const token = document.querySelector('meta[name="form-token"]').content;

/** POST JSON to our own server. Throws an Error with a message people can read. */
export async function post(url, body) {
  let response;
  try {
    response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Form-Token': token },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error('Could not reach the server. Check your connection.');
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || 'Something went wrong. Try again.');
  return data;
}

export const byId = (id) => document.getElementById(id);
