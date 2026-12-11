// Public aggregate proxy: never forward visitor cookies, identity or IP headers.
module.exports = async function communityCount(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error:'Method not allowed'}); }
  try {
    const response = await fetch('https://output.jeezlabs.io/api/community/eznest', {
      redirect:'error', signal:AbortSignal.timeout(5000), headers:{Accept:'application/json'},
    });
    if (!response.ok) throw Error('Unavailable');
    const reader = response.body.getReader();
    let raw = ''; let size = 0;
    try {
      for (;;) {
        const chunk = await reader.read(); if (chunk.done) break;
        size += chunk.value.length; if (size > 1024) throw Error('Too large');
        raw += new TextDecoder().decode(chunk.value);
      }
    } finally { await reader.cancel().catch(()=>{}); reader.releaseLock(); }
    const value = JSON.parse(raw);
    if (!Number.isSafeInteger(value.completedNests) || value.completedNests < 0) throw Error('Invalid count');
    res.setHeader('Cache-Control','public, s-maxage=60, stale-while-revalidate=300');
    return res.status(200).json({completedNests:value.completedNests});
  } catch { return res.status(503).json({error:'Counter temporarily unavailable'}); }
};
