import { useState } from 'react'
import { Search, Bot, Bell, Activity, ChevronDown, AlertTriangle, Circle, Command } from 'lucide-react'

interface TopNavProps {
  onCommandOpen: () => void
  onCopilotOpen: () => void
  copilotOpen: boolean
}

export function TopNav({ onCommandOpen, onCopilotOpen, copilotOpen }: TopNavProps) {
  const [notifOpen, setNotifOpen] = useState(false)

  const notifications = [
    { id: 1, type: 'risk', text: 'PSI breach detected — Auto loan segment', time: '2m ago', dot: '#EF4444' },
    { id: 2, type: 'warn', text: 'Model drift alert: Feature "dti_ratio" unstable', time: '14m ago', dot: '#F59E0B' },
    { id: 3, type: 'info', text: 'Champion model retrained successfully', time: '1h ago', dot: '#3B82F6' },
    { id: 4, type: 'success', text: 'Q4 Risk Report generated and exported', time: '3h ago', dot: '#10B981' },
  ]

  return (
    <div
      className="flex items-center h-14 px-4 gap-3 flex-shrink-0"
      style={{
        background: '#0D1626',
        borderBottom: '1px solid rgba(255,255,255,0.06)',
      }}
    >
      {/* Search */}
      <button
        onClick={onCommandOpen}
        className="flex items-center gap-2 px-3 h-8 rounded-md transition-colors flex-1 max-w-xs text-left"
        style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#475569' }}
        onMouseEnter={e => (e.currentTarget.style.borderColor = 'rgba(59,130,246,0.3)')}
        onMouseLeave={e => (e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)')}
      >
        <Search size={12} />
        <span className="text-xs flex-1">Search anything...</span>
        <span className="text-[10px] flex items-center gap-0.5 px-1.5 py-0.5 rounded"
          style={{ background: 'rgba(255,255,255,0.06)', color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>
          <Command size={9} />K
        </span>
      </button>

      <div className="flex-1" />

      {/* Environment */}
      <div className="flex items-center gap-1.5 px-2.5 h-7 rounded"
        style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.15)' }}>
        <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: '#10B981' }} />
        <span className="text-[10px] font-semibold tracking-wider" style={{ color: '#10B981', fontFamily: 'JetBrains Mono, monospace' }}>
          PROD
        </span>
      </div>

      {/* System Health */}
      <div className="flex items-center gap-1.5 px-2.5 h-7 rounded"
        style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}>
        <Activity size={11} style={{ color: '#10B981' }} />
        <span className="text-[10px]" style={{ color: '#94A3B8', fontFamily: 'JetBrains Mono, monospace' }}>
          99.97%
        </span>
      </div>

      {/* Risk Indicator */}
      <div className="flex items-center gap-1.5 px-2.5 h-7 rounded"
        style={{ background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.15)' }}>
        <AlertTriangle size={11} style={{ color: '#F59E0B' }} />
        <span className="text-[10px] font-semibold" style={{ color: '#F59E0B', fontFamily: 'JetBrains Mono, monospace' }}>
          MEDIUM
        </span>
      </div>

      {/* AI Copilot */}
      <button
        onClick={onCopilotOpen}
        className="flex items-center gap-1.5 px-3 h-7 rounded-md text-xs transition-all duration-150"
        style={{
          background: copilotOpen ? 'rgba(59,130,246,0.2)' : 'rgba(59,130,246,0.1)',
          border: `1px solid ${copilotOpen ? 'rgba(59,130,246,0.4)' : 'rgba(59,130,246,0.2)'}`,
          color: '#60A5FA',
        }}
      >
        <Bot size={12} />
        <span className="text-[11px] font-medium">AI Copilot</span>
      </button>

      {/* Notifications */}
      <div className="relative">
        <button
          onClick={() => setNotifOpen(!notifOpen)}
          className="relative w-7 h-7 rounded-md flex items-center justify-center transition-colors"
          style={{ background: notifOpen ? 'rgba(255,255,255,0.08)' : 'transparent', color: '#64748B' }}
          onMouseEnter={e => { e.currentTarget.style.background = 'rgba(255,255,255,0.06)'; e.currentTarget.style.color = '#94A3B8' }}
          onMouseLeave={e => { if (!notifOpen) { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = '#64748B' } }}
        >
          <Bell size={14} />
          <span className="absolute top-0.5 right-0.5 w-3 h-3 rounded-full text-[8px] flex items-center justify-center font-bold"
            style={{ background: '#EF4444', color: '#fff' }}>
            3
          </span>
        </button>

        {notifOpen && (
          <>
            <div className="fixed inset-0 z-40" onClick={() => setNotifOpen(false)} />
            <div className="absolute right-0 top-9 w-80 rounded-lg z-50 overflow-hidden"
              style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.1)', boxShadow: '0 20px 60px rgba(0,0,0,0.5)' }}>
              <div className="flex items-center justify-between px-4 py-3" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                <span className="text-xs font-semibold" style={{ color: '#F1F5F9' }}>Notifications</span>
                <span className="text-[10px] px-1.5 py-0.5 rounded" style={{ background: 'rgba(239,68,68,0.15)', color: '#EF4444' }}>3 unread</span>
              </div>
              <div className="divide-y" style={{ borderColor: 'rgba(255,255,255,0.04)' }}>
                {notifications.map(n => (
                  <div key={n.id} className="flex items-start gap-3 px-4 py-3 transition-colors cursor-pointer"
                    onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.03)')}
                    onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                    <Circle size={6} className="mt-1.5 flex-shrink-0 fill-current" style={{ color: n.dot }} />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs leading-tight" style={{ color: '#CBD5E1' }}>{n.text}</p>
                      <p className="text-[10px] mt-0.5" style={{ color: '#475569' }}>{n.time}</p>
                    </div>
                  </div>
                ))}
              </div>
              <div className="px-4 py-2.5 text-center" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                <button className="text-[11px]" style={{ color: '#3B82F6' }}>View all notifications</button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Profile */}
      <button className="flex items-center gap-2 px-2 h-7 rounded-md transition-colors"
        style={{ color: '#64748B' }}
        onMouseEnter={e => { e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#94A3B8' }}
        onMouseLeave={e => { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = '#64748B' }}>
        <div className="w-5 h-5 rounded-full flex items-center justify-center text-[9px] font-bold flex-shrink-0"
          style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', color: '#fff' }}>
          SR
        </div>
        <span className="text-xs hidden sm:block" style={{ color: '#94A3B8' }}>Sarah R.</span>
        <ChevronDown size={10} />
      </button>
    </div>
  )
}
