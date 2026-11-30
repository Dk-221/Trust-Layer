'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { ArrowLeft, ArrowRight, CheckCircle2, CircleAlert, ShieldCheck, Loader2 } from 'lucide-react'
import { authService } from '@/src/services'

type AuthMode = 'login' | 'register' | 'forgot'
const copy: Record<AuthMode, { eyebrow: string; title: string; description: string; submit: string }> = {
  login: { eyebrow: 'SECURE WORKSPACE', title: 'Welcome back.', description: 'Sign in to your TrustLayer compliance workspace.', submit: 'Continue' },
  register: { eyebrow: 'GET STARTED', title: 'Create your workspace.', description: 'Set up an authenticated account for your compliance team.', submit: 'Create workspace account' },
  forgot: { eyebrow: 'ACCOUNT RECOVERY', title: 'Reset your password.', description: 'Enter your work email and we will send password recovery instructions.', submit: 'Send reset instructions' },
}

export function AuthScreen({ mode }: { mode: AuthMode }) {
  const router = useRouter()
  const [notice, setNotice] = useState('')
  const [isError, setIsError] = useState(false)
  const [loading, setLoading] = useState(false)
  const content = copy[mode]

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setLoading(true)
    setNotice('')
    setIsError(false)

    const formData = new FormData(event.currentTarget)
    const email = String(formData.get('email') || '').trim()
    const password = String(formData.get('password') || '').trim()
    const name = String(formData.get('name') || '').trim()

    try {
      if (mode === 'login') {
        const res = await authService.login({ email, password })
        setNotice(`Welcome back, ${res.user?.name || 'Analyst'}! Redirecting to workspace...`)
        window.setTimeout(() => router.push('/'), 900)
      } else if (mode === 'register') {
        const res = await authService.register({ name, email, password })
        setNotice(`Account created for ${res.user?.name || name}! Redirecting to workspace...`)
        window.setTimeout(() => router.push('/'), 900)
      } else {
        const res = await authService.forgotPassword(email)
        setNotice(res.message || 'Password reset instructions dispatched.')
      }
    } catch (err: any) {
      setIsError(true)
      setNotice(err.message || 'Authentication request failed. Please check your credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="auth-screen">
      <div className="auth-frame">
        <Link className="auth-brand" href="/">
          <span className="auth-logo"><ShieldCheck size={20} /></span>
          <span>trust<span>layer</span><sup>®</sup></span>
        </Link>
        <div className="auth-columns">
          <section className="auth-main">
            <div className="auth-card">
              <span className="eyebrow"><i className="live-dot" />{content.eyebrow}</span>
              <h1>{content.title}</h1>
              <p>{content.description}</p>
              <div className="auth-notice" role="note">
                <CircleAlert size={15} />
                <span>Default analyst: <strong>sarah.mitchell@northstar.com</strong> / <strong>Password123!</strong></span>
              </div>
              <form onSubmit={handleSubmit} className="auth-form">
                {mode === 'register' && (
                  <label>Full name
                    <input name="name" autoComplete="name" required minLength={2} placeholder="Your name" defaultValue="Sarah Mitchell" />
                  </label>
                )}
                <label>Work email
                  <input
                    name="email"
                    type="email"
                    autoComplete="email"
                    required
                    placeholder="you@company.com"
                    defaultValue={mode === 'login' ? 'sarah.mitchell@northstar.com' : ''}
                  />
                </label>
                {mode !== 'forgot' && (
                  <label>Password
                    <input
                      name="password"
                      type="password"
                      autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                      required
                      minLength={6}
                      placeholder="At least 6 characters"
                      defaultValue={mode === 'login' ? 'Password123!' : ''}
                    />
                  </label>
                )}
                {notice && (
                  <div className={`auth-result ${isError ? 'auth-error text-red-400' : ''}`} role="status">
                    {isError ? <CircleAlert size={15} /> : <CheckCircle2 size={15} />}
                    <span>{notice}</span>
                  </div>
                )}
                <button className="button button-primary auth-submit" type="submit" disabled={loading}>
                  {loading ? (
                    <>Processing...</>
                  ) : (
                    <>{content.submit}<ArrowRight size={15} /></>
                  )}
                </button>
              </form>
              {mode === 'login' ? (
                <div className="auth-link-row">
                  <Link href="/forgot-password">Forgot password?</Link>
                  <span>New to TrustLayer? <Link href="/register">Create account</Link></span>
                </div>
              ) : mode === 'register' ? (
                <div className="auth-link-row">
                  <span>Already have an account? <Link href="/login">Sign in</Link></span>
                </div>
              ) : (
                <div className="auth-link-row">
                  <Link href="/login"><ArrowLeft size={13} /> Back to sign in</Link>
                </div>
              )}
            </div>
            <div className="auth-footnote">
              <ShieldCheck size={14} /> Protected by enterprise-grade compliance controls and JWT security.
            </div>
          </section>
          <aside className="auth-aside">
            <div className="auth-orbit">
              <span><ShieldCheck size={24} /></span>
              <i /><i /><i />
            </div>
            <span className="eyebrow">COMPLIANCE, WITH CLARITY</span>
            <h2>Make confident decisions.<br /><em>Every step of the way.</em></h2>
            <p>A single intelligence layer for customer onboarding, screening and investigations.</p>
            <div className="auth-proof">
              <span><CheckCircle2 size={15} /> Risk-based customer due diligence</span>
              <span><CheckCircle2 size={15} /> Explainable screening reviews</span>
              <span><CheckCircle2 size={15} /> Audit-ready case management</span>
            </div>
            <div className="auth-aside-footer">
              <span>TRUSTLAYER</span>
              <span>© 2026 · ENTERPRISE COMPLIANCE</span>
            </div>
          </aside>
        </div>
        <footer className="auth-footer">
          <Link href="/">Return to dashboard <ArrowRight size={13} /></Link>
          <span>Production-ready backend API connected</span>
        </footer>
      </div>
    </main>
  )
}
