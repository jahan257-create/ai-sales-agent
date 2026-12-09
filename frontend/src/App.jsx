
import { useEffect, useState } from 'react'
import './App.css'
import {
  ShoppingBag,
  MessageCircle,
  LogOut,
  Send,
  Package,
  Bot,
  User,
  Lock,
  Mail,
  RefreshCw,
  Plus,
  Clock,
} from 'lucide-react'

const API = '/api/v1'

async function apiRequest(path, options = {}, token = null) {
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  }

  const response = await fetch(`${API}${path}`, {
    ...options,
    headers,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      data.detail || data.message || `Request failed: ${response.status}`,
    )
    error.status = response.status
    throw error
  }

  return data
}

function App() {
  const [token, setToken] = useState(
    () => localStorage.getItem('access_token') || '',
  )

  const [authMode, setAuthMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')

  const [products, setProducts] = useState([])
  const [loadingProducts, setLoadingProducts] = useState(false)

  const [messages, setMessages] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [sending, setSending] = useState(false)

  const [conversations, setConversations] = useState([])
  const [activeConversationId, setActiveConversationId] = useState(
    () => localStorage.getItem('active_conversation_id') || '',
  )

  const [loadingConversations, setLoadingConversations] = useState(false)
  const [loadingMessages, setLoadingMessages] = useState(false)

  const [activeTab, setActiveTab] = useState('products')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('active_conversation_id')

    setToken('')
    setProducts([])
    setMessages([])
    setConversations([])
    setActiveConversationId('')
    setActiveTab('products')
    setError('')
    setSuccess('')
  }

  async function handleAuth(event) {
    event.preventDefault()
    setError('')
    setSuccess('')

    try {
      if (authMode === 'register') {
        await apiRequest('/auth/register', {
          method: 'POST',
          body: JSON.stringify({
            email,
            full_name: fullName,
            password,
          }),
        })

        setSuccess('Registration successful. Please log in.')
        setAuthMode('login')
        setPassword('')
        return
      }

      const data = await apiRequest('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      })

      if (!data.access_token) {
        throw new Error('Login response did not contain an access token.')
      }

      localStorage.setItem('access_token', data.access_token)
      setToken(data.access_token)
      setPassword('')
      setSuccess('Login successful.')
    } catch (err) {
      setError(err.message)
    }
  }

  async function loadProducts() {
    setLoadingProducts(true)
    setError('')

    try {
      const data = await apiRequest('/products?page=1&limit=50', {}, token)
      setProducts(Array.isArray(data) ? data : data.items || [])
    } catch (err) {
      if (err.status === 401) {
        logout()
        setError('Your session expired. Please log in again.')
      } else {
        setError(`Could not load products: ${err.message}`)
      }
    } finally {
      setLoadingProducts(false)
    }
  }

  async function loadConversationMessages(conversationId) {
    if (!conversationId) {
      setActiveConversationId('')
      setMessages([])
      localStorage.removeItem('active_conversation_id')
      return
    }

    setLoadingMessages(true)
    setError('')

    try {
      const data = await apiRequest(
        `/conversations/${conversationId}/messages`,
        {},
        token,
      )

      setMessages(
        (Array.isArray(data) ? data : []).map((item) => ({
          ...item,
          role: item.role === 'user' ? 'user' : 'assistant',
        })),
      )

      setActiveConversationId(conversationId)
      localStorage.setItem('active_conversation_id', conversationId)
      setActiveTab('chat')
    } catch (err) {
      if (err.status === 401) {
        logout()
        setError('Your session expired. Please log in again.')
      } else {
        setError(`Could not load conversation: ${err.message}`)
      }
    } finally {
      setLoadingMessages(false)
    }
  }

  async function loadConversations() {
    setLoadingConversations(true)

    try {
      const data = await apiRequest('/conversations', {}, token)
      const items = Array.isArray(data) ? data : []

      setConversations(items)

      if (items.length === 0) {
        setActiveConversationId('')
        setMessages([])
        localStorage.removeItem('active_conversation_id')
        return
      }

      const savedId = localStorage.getItem('active_conversation_id')
      const selected = items.find((item) => item.id === savedId) || items[0]

      await loadConversationMessages(selected.id)
    } catch (err) {
      if (err.status === 401) {
        logout()
        setError('Your session expired. Please log in again.')
      } else {
        setError(`Could not load chat history: ${err.message}`)
      }
    } finally {
      setLoadingConversations(false)
    }
  }

  function startNewChat() {
    setActiveConversationId('')
    localStorage.removeItem('active_conversation_id')
    setMessages([])
    setChatInput('')
    setError('')
    setActiveTab('chat')
  }

  async function sendMessage(event) {
    event.preventDefault()

    const message = chatInput.trim()

    if (!message || sending) return

    setChatInput('')
    setError('')

    const updatedMessages = [
      ...messages,
      { role: 'user', content: message },
    ]

    setMessages(updatedMessages)
    setSending(true)

    try {
      const data = await apiRequest(
        '/chat',
        {
          method: 'POST',
          body: JSON.stringify({
            message,
            conversation_id: activeConversationId || null,
          }),
        },
        token,
      )

      const conversationId = data.conversation_id

      if (conversationId) {
        setActiveConversationId(conversationId)
        localStorage.setItem('active_conversation_id', conversationId)
      }

      setMessages([
        ...updatedMessages,
        {
          role: 'assistant',
          content: data.reply || 'The assistant returned an empty response.',
        },
      ])

      const updatedConversations = await apiRequest(
        '/conversations',
        {},
        token,
      )

      setConversations(
        Array.isArray(updatedConversations) ? updatedConversations : [],
      )
    } catch (err) {
      if (err.status === 401) {
        logout()
        setError('Your session expired. Please log in again.')
      }
      setMessages([
        ...updatedMessages,
        {
          role: 'assistant',
          content: `Sorry, something went wrong: ${err.message}`,
        },
      ])
    } finally {
      setSending(false)
    }
  }

  useEffect(() => {
    if (token) {
      loadProducts()
      loadConversations()
    }
  }, [token])

  if (!token) {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <div className="brand-icon">
            <ShoppingBag size={30} />
          </div>

          <h1>AI Sales Agent</h1>

          <p className="subtitle">
            Your intelligent shopping assistant
          </p>

          <div className="auth-tabs">
            <button
              className={authMode === 'login' ? 'selected' : ''}
              onClick={() => {
                setAuthMode('login')
                setError('')
                setSuccess('')
              }}
            >
              Login
            </button>

            <button
              className={authMode === 'register' ? 'selected' : ''}
              onClick={() => {
                setAuthMode('register')
                setError('')
                setSuccess('')
              }}
            >
              Register
            </button>
          </div>

          {error && <div className="alert error">{error}</div>}
          {success && <div className="alert success">{success}</div>}

          <form onSubmit={handleAuth}>
            {authMode === 'register' && (
              <label className="field">
                <span>Full name</span>

                <div className="input-wrap">
                  <User size={18} />

                  <input
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Your full name"
                    required
                  />
                </div>
              </label>
            )}

            <label className="field">
              <span>Email address</span>

              <div className="input-wrap">
                <Mail size={18} />

                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                />
              </div>
            </label>

            <label className="field">
              <span>Password</span>

              <div className="input-wrap">
                <Lock size={18} />

                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter password"
                  required
                />
              </div>
            </label>

            <button className="primary-button full-button" type="submit">
              {authMode === 'login'
                ? 'Login to dashboard'
                : 'Create account'}
            </button>
          </form>

          <p className="auth-footer">
            AI-powered product discovery and customer support
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="small-brand-icon">
            <ShoppingBag size={23} />
          </div>

          <div>
            <strong>Sales Agent</strong>
            <small>AI Commerce Platform</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <button
          className={`nav-item ${activeTab === 'products' ? 'active' : ''}`}
          onClick={() => setActiveTab('products')}
        >
          <Package size={19} />
          Product Catalog
        </button>

        <button
          className={`nav-item ${activeTab === 'chat' ? 'active' : ''}`}
          onClick={() => setActiveTab('chat')}
        >
          <MessageCircle size={19} />
          AI Assistant
        </button>

        <div className="history-section">
          <div className="history-heading">
            <span>CHAT HISTORY</span>

            <button
              className="new-chat-button"
              onClick={startNewChat}
              title="Start a new conversation"
            >
              <Plus size={16} />
              New
            </button>
          </div>

          {loadingConversations ? (
            <p className="history-empty">Loading history...</p>
          ) : conversations.length === 0 ? (
            <p className="history-empty">No previous chats</p>
          ) : (
            <div className="history-list">
              {conversations.map((conversation) => (
                <button
                  key={conversation.id}
                  className={`history-item ${
                    activeConversationId === conversation.id ? 'selected' : ''
                  }`}
                  onClick={() => loadConversationMessages(conversation.id)}
                  title={conversation.title || 'Conversation'}
                >
                  <Clock size={14} />

                  <span>
                    {conversation.title || 'New conversation'}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="sidebar-bottom">
          <div className="user-info">
            <div className="avatar">
              <User size={18} />
            </div>

            <div>
              <strong>Logged in</strong>
              <small>Authenticated user</small>
            </div>
          </div>

          <button className="logout-button" onClick={logout}>
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h2>
              {activeTab === 'products'
                ? 'Product Catalog'
                : 'AI Assistant'}
            </h2>

            <p>
              {activeTab === 'products'
                ? 'Explore products available in your store'
                : 'Ask questions and get intelligent product recommendations'}
            </p>
          </div>

          <div className="topbar-status">
            <span className="status-dot" />
            Connected
          </div>
        </header>

        {error && (
          <div className="alert error page-alert">
            {error}
            <button onClick={() => setError('')}>×</button>
          </div>
        )}

        {activeTab === 'products' && (
          <section className="content-section">
            <div className="section-heading">
              <div>
                <h3>Available Products</h3>
                <p>{products.length} products loaded</p>
              </div>

              <button
                className="secondary-button"
                onClick={loadProducts}
                disabled={loadingProducts}
              >
                <RefreshCw size={16} />
                Refresh
              </button>
            </div>

            {loadingProducts ? (
              <div className="empty-state">Loading products...</div>
            ) : products.length === 0 ? (
              <div className="empty-state">
                <Package size={38} />
                <h3>No products found</h3>
                <p>
                  Add products through the backend API or Swagger UI.
                </p>
              </div>
            ) : (
              <div className="product-grid">
                {products.map((product) => (
                  <article className="product-card" key={product.id}>
                    <div className="product-image">
                      <ShoppingBag size={38} />
                    </div>

                    <div className="product-details">
                      <span className="product-category">
                        {product.category || 'Product'}
                      </span>

                      <h3>{product.name}</h3>

                      <p className="product-brand">
                        {product.brand || 'Brand not specified'}
                      </p>

                      <div className="product-price">
                        ৳{Number(product.price || 0).toLocaleString()}
                      </div>

                      <div className="product-meta">
                        <span>
                          Stock: {product.stock ?? 'N/A'}
                        </span>

                        <span
                          className={
                            product.in_stock ? 'in-stock' : 'out-stock'
                          }
                        >
                          {product.in_stock
                            ? 'In stock'
                            : product.stock > 0
                              ? 'Available'
                              : 'Out of stock'}
                        </span>
                      </div>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        {activeTab === 'chat' && (
          <section className="chat-panel">
            <div className="chat-heading">
              <div className="bot-avatar">
                <Bot size={23} />
              </div>

              <div>
                <h3>AI Shopping Assistant</h3>
                <p>Powered by Gemini, RAG and product tools</p>
              </div>

              <button
                className="secondary-button chat-new-button"
                onClick={startNewChat}
              >
                <Plus size={16} />
                New Chat
              </button>
            </div>

            <div className="chat-messages">
              {loadingMessages && (
                <div className="empty-state">
                  Loading conversation...
                </div>
              )}

              {messages.length === 0 && !loadingMessages && (
                <div className="chat-welcome">
                  <div className="welcome-icon">
                    <Bot size={32} />
                  </div>

                  <h3>How can I help you?</h3>

                  <p>
                    Ask me about products, prices, stock availability,
                    or recommendations.
                  </p>

                  <div className="suggestions">
                    <button
                      onClick={() =>
                        setChatInput('Suggest a product for me')
                      }
                    >
                      Suggest a product
                    </button>

                    <button
                      onClick={() =>
                        setChatInput('Which products are available?')
                      }
                    >
                      Check availability
                    </button>
                  </div>
                </div>
              )}

              {messages.map((message, index) => (
                <div
                  key={message.id || index}
                  className={`message-row ${
                    message.role === 'user' ? 'user-row' : ''
                  }`}
                >
                  <div className={`message-avatar ${message.role}`}>
                    {message.role === 'user'
                      ? <User size={17} />
                      : <Bot size={17} />}
                  </div>

                  <div className={`message-bubble ${message.role}`}>
                    {message.content}
                  </div>
                </div>
              ))}

              {sending && (
                <div className="typing-indicator">
                  AI assistant is thinking...
                </div>
              )}
            </div>

            <form className="chat-input-area" onSubmit={sendMessage}>
              <input
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Ask about products..."
                disabled={sending}
              />

              <button
                type="submit"
                className="send-button"
                disabled={!chatInput.trim() || sending}
              >
                <Send size={19} />
              </button>
            </form>

            <p className="chat-disclaimer">
              AI responses may occasionally be inaccurate. Verify important
              product details.
            </p>
          </section>
        )}
      </main>
    </div>
  )
}

export default App
