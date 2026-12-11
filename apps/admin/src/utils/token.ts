export async function requestEditorToken(host: string, signal?: AbortSignal): Promise<string> {
  const response = await fetch('/api/editor/token', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ host }),
    signal,
  });

  if (!response.ok) {
    throw new Error('Unable to authenticate editor session.');
  }

  const data: { token: string } = await response.json();
  return data.token;
}
