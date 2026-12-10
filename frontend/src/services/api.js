const API_BASE = '/api';

export async function checkHealth() {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error('Backend health check failed.');
  }
  return response.json();
}

export async function generateTestCases({ method, endpoint, description, requestBody, apiKey }) {
  const headers = {
    'Content-Type': 'application/json',
  };
  if (apiKey && apiKey.trim()) {
    headers['X-Groq-Api-Key'] = apiKey.trim();
  }

  const response = await fetch(`${API_BASE}/testcases/generate`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      method,
      endpoint,
      description,
      request_body: requestBody || null,
    }),
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed with status ${response.status}`);
  }
  return data;
}
