import { useEffect, useState } from 'react'
import './App.css'
import ReactMarkdown from 'react-markdown'

const API_URL = '/api/assistant/ask'

function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('ai-assistant-messages')) || []
    } catch {
      return []
    }
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const askQuestion = async (event) => {
    event.preventDefault()

    const trimmedQuestion = question.trim()
    if (!trimmedQuestion || loading) return

    setMessages((previous) => [
      ...previous,
      { type: 'user', content: trimmedQuestion },
    ])

    setQuestion('')
    setLoading(true)
    setError('')

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: trimmedQuestion }),
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.detail || 'Unable to process your question.')
      }

      setMessages((previous) => [
        ...previous,
        { type: 'assistant', result },
      ])
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    localStorage.setItem(
      'ai-assistant-messages',
      JSON.stringify(messages)
    )
  }, [messages])
  return (
    <main className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">AI</div>
          <div>
            <h1>AI Data Assistant</h1>
            <p>Business intelligence, made simple</p>
          </div>
        </div>
        <div className="header-actions">
          <button
            className="new-chat-button"
            onClick={() => {
              setMessages([])
              setQuestion('')
              setError('')
            }}
          >
            + New Chat
          </button>

          <div className="status">
            <span className="status-dot" />
            Assistant ready
          </div>
        </div>
      </header>

      <section className="workspace">
        {messages.length === 0 ? (
          <div className="welcome">
            <div className="welcome-icon">✦</div>
            <h2>What would you like to know?</h2>
            <p>
              Ask questions about your customers, products, orders,
              revenue, or business policies.
            </p>

            <div className="suggestions">
              {[
                'Which product generated the highest revenue?',
                'Who are our top 5 customers?',
                'How many orders are currently pending?',
                'What is our order cancellation policy?',
              ].map((item) => (
                <button
                  key={item}
                  className="suggestion"
                  onClick={() => setQuestion(item)}
                >
                  {item}
                  <span>↗</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="conversation">
            {messages.map((message, index) => (
              <div key={index} className={`message ${message.type}`}>
                {message.type === 'user' ? (
                  <div className="user-bubble">{message.content}</div>
                ) : (
                  <AssistantMessage result={message.result} />
                )}
              </div>
            ))}

            {loading && (
              <div className="loading">
                <span />
                <span />
                <span />
                <p>Analyzing your question...</p>
              </div>
            )}
          </div>
        )}

        {error && <div className="error">{error}</div>}
      </section>

      <form className="input-area" onSubmit={askQuestion}>
        <div className="input-wrapper">
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask a question about your business..."
            rows={2}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault()
                askQuestion(event)
              }
            }}
          />
          <button
            type="submit"
            className="send-button"
            disabled={!question.trim() || loading}
          >
            {loading ? '...' : '↑'}
          </button>
        </div>
        <p className="input-hint">
          Enter to send · Shift + Enter for a new line
        </p>
      </form>
    </main>
  )
}

function AssistantMessage({ result }) {
  const [showSql, setShowSql] = useState(false)

  return (
    <div className="assistant-content">
      <div className="route-badge">
        {result.route === 'BOTH'
          ? 'RAG + SQL'
          : result.route || 'ASSISTANT'}
      </div>

      <div className="answer">
        <ReactMarkdown>{result.answer || ''}</ReactMarkdown>
      </div>

      {result.data?.length > 0 && (
        <div className="results">
          <h3>Query results</h3>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  {Object.keys(result.data[0]).map((column) => (
                    <th key={column}>{column.replaceAll('_', ' ')}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.data.map((row, index) => (
                  <tr key={index}>
                    {Object.values(row).map((value, cellIndex) => (
                      <td key={cellIndex}>{value ?? '—'}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {result.generated_sql && (
        <div className="sql-section">
          <button
            className="sql-toggle"
            onClick={() => setShowSql(!showSql)}
          >
            {showSql ? '− Hide SQL' : '+ View generated SQL'}
          </button>

          {showSql && <pre>{result.generated_sql}</pre>}
        </div>
      )}

      {result.sources?.length > 0 && (
        <div className="sources">
          <h3>Sources</h3>
          {result.sources.map((source) => (
            <span className="source-tag" key={source}>
              {source}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

export default App
