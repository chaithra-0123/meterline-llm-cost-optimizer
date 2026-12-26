import { useEffect, useState, type FormEvent } from 'react'
import './App.css'
import WorkloadForm from './WorkloadForm'

type AuthMode = 'login' | 'register' | null

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001'

function App() {
  const [authMode, setAuthMode] = useState<AuthMode>(null)
  const [authName, setAuthName] = useState('')
  const [authEmail, setAuthEmail] = useState('')
  const [authPhone, setAuthPhone] = useState('')
  const [authPassword, setAuthPassword] = useState('')
  const [authMessage, setAuthMessage] = useState('')
  const [authBusy, setAuthBusy] = useState(false)

  // Always start at the home page.
  const [signedInName, setSignedInName] = useState('')
  const [showOptimizer, setShowOptimizer] = useState(false)

  useEffect(() => {
    const savedSession = sessionStorage.getItem('meterline-session')
    const savedName = sessionStorage.getItem('meterline-user-name')

    if (savedSession) {
      setSignedInName(savedName || '')
      setShowOptimizer(true)
    }
  }, [])

  async function submitAuth(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setAuthMessage('')

    if (authMode === 'register') {
      if (!/^[A-Za-z][A-Za-z0-9 ]{3,59}$/.test(authName.trim())) {
        setAuthMessage('Name must start with a letter and contain at least 4 characters.')
        return
      }

      if (!/^\d{10}$/.test(authPhone)) {
        setAuthMessage('Enter exactly 10 digits for your phone number.')
        return
      }

      if (!/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$/.test(authPassword)) {
        setAuthMessage('Password needs 8 characters with uppercase, lowercase, number and special symbol.')
        return
      }
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(authEmail.trim())) {
      setAuthMessage('Enter a valid email address.')
      return
    }

    setAuthBusy(true)

    try {
      const response = await fetch(`${API_BASE}/auth/${authMode}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(
          authMode === 'register'
            ? {
              name: authName.trim(),
              email: authEmail.trim(),
              phone: authPhone,
              password: authPassword,
            }
            : {
              email: authEmail.trim(),
              password: authPassword,
            }
        ),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Account request failed.')
      }

      // Registration should not automatically sign the user in.
      if (authMode === 'register') {
        setAuthPassword('')
        setAuthMode('login')
        setAuthMessage('Account created successfully! Please sign in.')
        return
      }

      // Only login should open the optimizer.
      if (!data.token) {
        throw new Error('Login successful, but the server did not return a session token.')
      }

      sessionStorage.setItem('meterline-session', data.token)

      const userName = data.user?.name || authEmail.trim()

      sessionStorage.setItem('meterline-user-name', userName)

      setSignedInName(userName)
      setShowOptimizer(true)
      setAuthMode(null)
      setAuthPassword('')
    } catch (error) {
      setAuthMessage(
        error instanceof Error
          ? error.message
          : 'Unable to connect. Please try again.'
      )
    } finally {
      setAuthBusy(false)
    }
  }

  function continueAsGuest() {
    setShowOptimizer(true)
  }

  function signOut() {
    sessionStorage.removeItem('meterline-session')
    sessionStorage.removeItem('meterline-user-name')

    setSignedInName('')
    setShowOptimizer(false)
    setAuthMode(null)
    setAuthPassword('')
    setAuthMessage('')
  }

  return (
    <div className="app-shell">
      <header className="navbar">
        <a className="brand" href="#top" aria-label="Meterline home">
          <span className="brand-mark">M</span>
          <span>meterline</span>
        </a>

        <nav className="nav-actions" aria-label="Main navigation">
          <a href="#how-it-works">How it works</a>

          {showOptimizer ? (
            <>
              <span className="nav-user">
                {signedInName ? `Hi, ${signedInName}` : 'Guest workspace'}
              </span>
              <button className="nav-button quiet" onClick={signOut}>
                Exit
              </button>
            </>
          ) : (
            <>
              <button
                className="nav-button quiet"
                onClick={() => {
                  setAuthMode('login')
                  setAuthMessage('')
                }}
              >
                Sign in
              </button>

              <button
                className="nav-button primary"
                onClick={() => {
                  setAuthMode('register')
                  setAuthMessage('')
                }}
              >
                Create account
              </button>
            </>
          )}
        </nav>
      </header>

      {!showOptimizer ? (
        <main id="top">
          <section className="hero-section">
            <div className="hero-copy">
              <div className="eyebrow">
                <span className="pulse-dot" /> AI SPEND, MADE CLEAR
              </div>

              <h1>
                Make every AI token
                <br />
                <span>work harder.</span>
              </h1>

              <p className="hero-description">
                Find the right models, smarter routing and pricing levers to
                lower your LLM bill — without guessing what quality you’ll lose.
              </p>

              <div className="hero-actions">
                <button className="hero-cta" onClick={continueAsGuest}>
                  Explore the optimizer <span>↗</span>
                </button>

                <button
                  className="text-cta"
                  onClick={() => {
                    setAuthMode('register')
                    setAuthMessage('')
                  }}
                >
                  Create a free account
                </button>
              </div>

              <div className="trust-line">
                <span>✓ No credit card</span>
                <span>✓ No login required</span>
                <span>✓ Transparent estimates</span>
              </div>
            </div>

            <div className="hero-visual" aria-label="Illustrative AI cost dashboard">
              <div className="visual-glow" />

              <div className="visual-card main-visual-card">
                <div className="visual-card-top">
                  <span>MONTHLY AI SPEND</span>
                  <span className="live-pill">● LIVE PREVIEW</span>
                </div>

                <div className="visual-cost">
                  $2,480<span>.00</span>
                </div>

                <div className="visual-chart">
                  <i style={{ height: '42%' }} />
                  <i style={{ height: '65%' }} />
                  <i style={{ height: '48%' }} />
                  <i style={{ height: '76%' }} />
                  <i style={{ height: '58%' }} />
                  <i style={{ height: '88%' }} />
                  <i style={{ height: '54%' }} />
                  <i style={{ height: '35%' }} />
                </div>

                <div className="visual-divider" />

                <div className="visual-saving-row">
                  <div>
                    <small>OPTIMIZATION POTENTIAL</small>
                    <strong>
                      $1,126.40 <em>/ mo</em>
                    </strong>
                  </div>
                  <span className="saving-badge">↓ 45.4%</span>
                </div>
              </div>

              <div className="floating-chip chip-top">
                <span className="chip-icon purple">↘</span>
                <div>
                  <small>Model downgrade</small>
                  <b>Lower cost</b>
                </div>
              </div>

              <div className="floating-chip chip-bottom">
                <span className="chip-icon mint">✦</span>
                <div>
                  <small>Prompt caching</small>
                  <b>Less repetition</b>
                </div>
              </div>
            </div>
          </section>

          <section className="how-section" id="how-it-works">
            <div className="section-kicker">A CLEARER WAY TO OPTIMIZE</div>
            <h2>From AI bill to action plan.</h2>

            <div className="steps-grid">
              <article className="step-card">
                <span>01</span>
                <h3>Describe your stack</h3>
                <p>Enter your models and usage, or explain it in plain English.</p>
              </article>

              <article className="step-card">
                <span>02</span>
                <h3>See the real cost</h3>
                <p>Compare current spend with deterministic, transparent estimates.</p>
              </article>

              <article className="step-card">
                <span>03</span>
                <h3>Choose what to change</h3>
                <p>Review model options, pricing levers and potential savings.</p>
              </article>
            </div>
          </section>
        </main>
      ) : (
        <>
          <div className="workspace-banner">
            <div>
              <span className="section-kicker">YOUR WORKSPACE</span>
              <h1>Let’s find your AI savings.</h1>
              <p>
                Enter your workload details to get a clear cost and optimization report.
              </p>
            </div>

            <button
              className="nav-button quiet"
              onClick={() => setShowOptimizer(false)}
            >
              Back to home
            </button>
          </div>

          <WorkloadForm />
        </>
      )}

      {authMode && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              setAuthMode(null)
            }
          }}
        >
          <section
            className="auth-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="auth-title"
          >
            <button
              className="modal-close"
              aria-label="Close"
              onClick={() => setAuthMode(null)}
            >
              ×
            </button>

            <div className="auth-logo">
              <span className="brand-mark">M</span>
            </div>

            <div className="section-kicker">YOUR METERLINE ACCOUNT</div>

            <h2 id="auth-title">
              {authMode === 'register' ? 'Create your account' : 'Welcome back'}
            </h2>

            <p className="auth-subtitle">
              {authMode === 'register'
                ? 'Save your workspace and return to your AI cost insights.'
                : 'Sign in to continue to your workspace.'}
            </p>

            <form onSubmit={submitAuth} className="auth-form">
              {authMode === 'register' && (
                <label>
                  Full name
                  <input
                    value={authName}
                    onChange={(e) => setAuthName(e.target.value)}
                    placeholder="Your name"
                    minLength={4}
                    required
                  />
                </label>
              )}

              <label>
                Email address
                <input
                  type="email"
                  value={authEmail}
                  onChange={(e) => setAuthEmail(e.target.value)}
                  placeholder="you@company.com"
                  required
                />
              </label>

              {authMode === 'register' && (
                <label>
                  Phone number
                  <input
                    value={authPhone}
                    onChange={(e) =>
                      setAuthPhone(e.target.value.replace(/\D/g, '').slice(0, 10))
                    }
                    placeholder="10-digit mobile number"
                    inputMode="numeric"
                    required
                  />
                </label>
              )}

              <label>
                Password
                <input
                  type="password"
                  value={authPassword}
                  onChange={(e) => setAuthPassword(e.target.value)}
                  placeholder={
                    authMode === 'register'
                      ? 'At least 8 characters'
                      : 'Your password'
                  }
                  minLength={authMode === 'register' ? 8 : 1}
                  required
                />
              </label>

              {authMode === 'register' && (
                <small className="password-hint">
                  Use uppercase, lowercase, a number and a special symbol.
                </small>
              )}

              {authMessage && (
                <p className="auth-message" role="alert">
                  {authMessage}
                </p>
              )}

              <button className="hero-cta auth-submit" disabled={authBusy}>
                {authBusy
                  ? 'Please wait…'
                  : authMode === 'register'
                    ? 'Create account'
                    : 'Sign in'}
                <span>→</span>
              </button>
            </form>

            <p className="auth-switch">
              {authMode === 'register'
                ? 'Already have an account?'
                : 'New to Meterline?'}{' '}
              <button
                onClick={() => {
                  setAuthMode(authMode === 'register' ? 'login' : 'register')
                  setAuthMessage('')
                }}
              >
                {authMode === 'register' ? 'Sign in' : 'Create account'}
              </button>
            </p>

            <button
              className="guest-link"
              onClick={() => {
                setAuthMode(null)
                continueAsGuest()
              }}
            >
              Continue without an account
            </button>
          </section>
        </div>
      )}

      <footer className="site-footer">
        <span>© {new Date().getFullYear()} Meterline</span>
        <span>Clearer AI costs. Better decisions.</span>
      </footer>
    </div>
  )
}

export default App
