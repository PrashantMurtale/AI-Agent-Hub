import React, { useState } from 'react';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export default function App() {
  const [q, setQ] = useState('Summarize latest Google AI announcements');
  const [loading, setLoading] = useState(false);
  const [resp, setResp] = useState(null);
  const [error, setError] = useState(null);

  const ask = async () => {
    setLoading(true);
    setError(null);
    setResp(null);

    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: q })
      });

      const json = await res.json();
      setResp(json);
    } catch (e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 800, margin: '40px auto', fontFamily: 'sans-serif' }}>
      <h1>Smart Support AI Agent Hub</h1>

      <p>
        Ask any question. The backend routes it to Search, Knowledge, or Task Agents.
        Gemini is used for summarization when enabled.
      </p>

      <div style={{ display: 'flex', gap: 8 }}>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{ flex: 1, padding: 10 }}
        />
        <button onClick={ask} disabled={loading} style={{ padding: '10px 16px' }}>
          {loading ? 'Thinking…' : 'Ask'}
        </button>
      </div>

      {error && (
        <pre style={{ color: 'red', marginTop: 20 }}>{error}</pre>
      )}

      {resp && (
        <div style={{ marginTop: 30 }}>
          <h3>Intent: {resp.intent}</h3>

          {resp.sources?.length > 0 && (
            <>
              <h4>Sources:</h4>
              <ul>
                {resp.sources.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </>
          )}

          <h4>Answer:</h4>
          <pre style={{ whiteSpace: 'pre-wrap' }}>{resp.answer}</pre>
        </div>
      )}
    </div>
  );
}
