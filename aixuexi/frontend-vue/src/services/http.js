const JSON_HEADERS = {
  'Content-Type': 'application/json'
}

export async function request(url, options = {}) {
  const response = await fetch(url, {
    credentials: 'include',
    ...options,
    headers: {
      ...JSON_HEADERS,
      ...(options.headers || {})
    }
  })

  const isJson = response.headers.get('content-type')?.includes('application/json')
  const data = isJson ? await response.json() : await response.text()

  if (!response.ok) {
    const message =
      typeof data === 'object' && data?.message ? data.message : `Request failed: ${response.status}`
    throw new Error(message)
  }

  return data
}
