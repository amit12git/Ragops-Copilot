import { useState } from 'react'

const apiBase = 'http://localhost:8000'

export default function App() {
  const [namespace, setNamespace] = useState('default')
  const [paths, setPaths] = useState({ logs_path: '', wiki_path: '', chat_path: '' })
  const [query, setQuery] = useState('Why are pods restarting in payments?')
  const [ingestResult, setIngestResult] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)

  const onPathChange = (key, value) => setPaths((prev) => ({ ...prev, [key]: value }))

  async function ingest() {
    setLoading(true)
    setAnalysis(null)
    const response = await fetch(`${apiBase}/api/ingest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ paths, namespace, clear_namespace: false }),
    })
    const data = await response.json()
    setIngestResult(data)
    setLoading(false)
  }

  async function analyze() {
    setLoading(true)
    const response = await fetch(`${apiBase}/api/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ namespace, query, include_actions: true }),
    })
    const data = await response.json()
    setAnalysis(data)
    setLoading(false)
  }

  async function restartPod() {
    if (!analysis?.analysis?.recommended_actions?.length) return
    const action = analysis.analysis.recommended_actions.find((a) => a.tool === 'restart_pod')
    if (!action) return alert('No restart_pod action proposed by the model.')

    const response = await fetch(`${apiBase}/api/tools/execute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tool_name: action.tool, parameters: action.parameters }),
    })
    const data = await response.json()
    alert(JSON.stringify(data, null, 2))
  }

  return (
    <div className="page">
      <header>
        <h1>RAGOps Copilot</h1>
        <p>Ingest logs, wiki docs, and chat exports. Run RAG, generate structured incident analysis, then execute controlled actions.</p>
      </header>

      <section className="card grid3">
        <div>
          <label>Logs folder</label>
          <input value={paths.logs_path} onChange={(e) => onPathChange('logs_path', e.target.value)} placeholder="/data/logs" />
        </div>
        <div>
          <label>Wiki folder</label>
          <input value={paths.wiki_path} onChange={(e) => onPathChange('wiki_path', e.target.value)} placeholder="/data/wiki" />
        </div>
        <div>
          <label>Slack / Teams folder</label>
          <input value={paths.chat_path} onChange={(e) => onPathChange('chat_path', e.target.value)} placeholder="/data/chat" />
        </div>
        <div>
          <label>Namespace</label>
          <input value={namespace} onChange={(e) => setNamespace(e.target.value)} />
        </div>
        <div className="actions">
          <button onClick={ingest} disabled={loading}>Pre-analyze + index</button>
        </div>
      </section>

      <section className="card">
        <label>Incident question</label>
        <textarea rows="4" value={query} onChange={(e) => setQuery(e.target.value)} />
        <div className="actions">
          <button onClick={analyze} disabled={loading}>Analyze incident</button>
          <button onClick={restartPod} disabled={loading}>Execute restart_pod</button>
        </div>
      </section>

      {ingestResult && (
        <section className="card">
          <h2>Pre-analysis</h2>
          <pre>{JSON.stringify(ingestResult, null, 2)}</pre>
        </section>
      )}

      {analysis && (
        <section className="card">
          <h2>Structured analysis</h2>
          <pre>{JSON.stringify(analysis, null, 2)}</pre>
        </section>
      )}
    </div>
  )
}
