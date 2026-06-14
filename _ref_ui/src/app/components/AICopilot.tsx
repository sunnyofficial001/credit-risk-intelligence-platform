import { useState, useRef, useEffect } from 'react'
import { motion } from 'motion/react'
import { X, Bot, Send, Sparkles, TrendingUp, AlertTriangle, FileText } from 'lucide-react'

interface AICopilotProps {
  onClose: () => void
}

interface Message {
  id: number
  role: 'assistant' | 'user'
  text: string
  time: string
}

const suggestions = [
  { icon: TrendingUp, text: 'Summarize portfolio risk' },
  { icon: AlertTriangle, text: 'Explain top risk drivers' },
  { icon: FileText, text: 'Generate compliance report' },
  { icon: Sparkles, text: 'Analyze model drift' },
]

const initialMessages: Message[] = [
  {
    id: 1,
    role: 'assistant',
    text: "Hello, Sarah. I'm your CreditIQ AI Copilot. I have full visibility into your portfolio, models, and compliance status.\n\nHow can I assist you today?",
    time: 'just now',
  }
]

const responses: Record<string, string> = {
  default: "Based on current portfolio data, I'm analyzing your request. The XGBoost v2.4.1 production model shows stable performance with AUC 0.847 and KS 52.3. Would you like a detailed breakdown?",
  risk: "Your portfolio's current risk profile shows: Average PD of 3.8%, concentrated risk in the subprime auto segment (PSI=0.28, breaching threshold). I recommend immediate review of segment cutoffs.",
  drift: "Feature drift detected on `dti_ratio` (PSI=0.31) and `revolving_utilization` (PSI=0.19). Both exceed the 0.25 warning threshold. The Champion model may need recalibration. Shall I initiate a challenger comparison?",
  compliance: "I've generated the Q4 2024 Risk Report. Key findings: Basel III capital requirements met (CAR 14.2%), IFRS 9 ECL provisions at $847M (-3% vs prior quarter), CECL compliant. No adverse regulatory events detected.",
  portfolio: "Portfolio summary as of today: $24.7B total exposure across 1.2M active accounts. Risk distribution: Prime 42%, Near-prime 31%, Subprime 27%. Expected loss: $847M. Approval rate trending up 2.1% MoM.",
}

export function AICopilot({ onClose }: AICopilotProps) {
  const [messages, setMessages] = useState<Message[]>(initialMessages)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = (text: string) => {
    if (!text.trim()) return
    const userMsg: Message = { id: Date.now(), role: 'user', text, time: 'just now' }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    setTimeout(() => {
      const lower = text.toLowerCase()
      let resp = responses.default
      if (lower.includes('risk') || lower.includes('portfolio')) resp = responses.portfolio
      if (lower.includes('drift') || lower.includes('psi') || lower.includes('monitor')) resp = responses.drift
      if (lower.includes('compliance') || lower.includes('report') || lower.includes('basel')) resp = responses.compliance
      if (lower.includes('driver') || lower.includes('shap') || lower.includes('explain')) resp = responses.risk

      setMessages(prev => [...prev, { id: Date.now(), role: 'assistant', text: resp, time: 'just now' }])
      setLoading(false)
    }, 1200)
  }

  return (
    <motion.div
      initial={{ x: '100%', opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      exit={{ x: '100%', opacity: 0 }}
      transition={{ duration: 0.25, ease: 'easeOut' }}
      className="fixed right-0 top-0 bottom-0 w-80 z-40 flex flex-col"
      style={{
        background: '#0D1626',
        borderLeft: '1px solid rgba(255,255,255,0.08)',
        boxShadow: '-20px 0 60px rgba(0,0,0,0.4)',
        marginTop: 56,
      }}
    >
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 flex-shrink-0" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
        <div className="w-7 h-7 rounded-lg flex items-center justify-center"
          style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)' }}>
          <Bot size={13} color="#fff" />
        </div>
        <div className="flex-1">
          <div className="text-xs font-semibold" style={{ color: '#F1F5F9' }}>AI Copilot</div>
          <div className="flex items-center gap-1.5">
            <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: '#10B981' }} />
            <span className="text-[10px]" style={{ color: '#10B981' }}>Active</span>
          </div>
        </div>
        <button onClick={onClose} className="w-6 h-6 rounded flex items-center justify-center transition-colors"
          style={{ color: '#475569' }}
          onMouseEnter={e => (e.currentTarget.style.color = '#94A3B8')}
          onMouseLeave={e => (e.currentTarget.style.color = '#475569')}>
          <X size={13} />
        </button>
      </div>

      {/* Suggestions */}
      {messages.length === 1 && (
        <div className="px-3 pt-3 pb-2 grid grid-cols-2 gap-1.5">
          {suggestions.map((s, i) => {
            const Icon = s.icon
            return (
              <button
                key={i}
                onClick={() => send(s.text)}
                className="flex items-center gap-2 px-2.5 py-2 rounded-md text-left transition-colors"
                style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}
                onMouseEnter={e => (e.currentTarget.style.background = 'rgba(59,130,246,0.08)')}
                onMouseLeave={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.04)')}
              >
                <Icon size={11} style={{ color: '#3B82F6', flexShrink: 0 }} />
                <span className="text-[10px] leading-tight" style={{ color: '#94A3B8' }}>{s.text}</span>
              </button>
            )
          })}
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-3 py-2 space-y-3" style={{ scrollbarWidth: 'none' }}>
        {messages.map(msg => (
          <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="w-5 h-5 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5 mr-2"
                style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)' }}>
                <Bot size={9} color="#fff" />
              </div>
            )}
            <div
              className="max-w-[85%] rounded-lg px-3 py-2"
              style={{
                background: msg.role === 'user' ? 'rgba(59,130,246,0.15)' : 'rgba(255,255,255,0.05)',
                border: `1px solid ${msg.role === 'user' ? 'rgba(59,130,246,0.25)' : 'rgba(255,255,255,0.07)'}`,
              }}
            >
              <p className="text-[11px] leading-relaxed whitespace-pre-line" style={{ color: '#CBD5E1' }}>{msg.text}</p>
              <p className="text-[9px] mt-1" style={{ color: '#475569' }}>{msg.time}</p>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex items-center gap-2">
            <div className="w-5 h-5 rounded-md flex items-center justify-center"
              style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)' }}>
              <Bot size={9} color="#fff" />
            </div>
            <div className="flex gap-1 px-3 py-2 rounded-lg" style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.07)' }}>
              {[0, 1, 2].map(i => (
                <div key={i} className="w-1.5 h-1.5 rounded-full animate-bounce" style={{ background: '#475569', animationDelay: `${i * 150}ms` }} />
              ))}
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="px-3 pb-4 pt-2 flex-shrink-0" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
        <div className="flex items-center gap-2 px-3 h-9 rounded-lg"
          style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)' }}>
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter') send(input) }}
            placeholder="Ask about risk, models, compliance..."
            className="flex-1 bg-transparent text-xs outline-none"
            style={{ color: '#F1F5F9' }}
          />
          <button
            onClick={() => send(input)}
            disabled={!input.trim()}
            className="w-5 h-5 rounded flex items-center justify-center transition-colors"
            style={{ color: input.trim() ? '#3B82F6' : '#475569' }}
          >
            <Send size={11} />
          </button>
        </div>
        <p className="text-[9px] text-center mt-1.5" style={{ color: '#334155' }}>
          Powered by Claude · CreditIQ Enterprise
        </p>
      </div>
    </motion.div>
  )
}
