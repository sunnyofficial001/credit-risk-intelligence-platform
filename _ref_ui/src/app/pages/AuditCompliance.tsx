import { useState } from 'react'
import { Search, Filter, Download, Shield, FileCheck, Users, Clock, CheckCircle, AlertTriangle } from 'lucide-react'

const auditLogs = [
  { id: 'AUD-00891', timestamp: '2024-12-13 09:42:20', user: 'sarah.r@creditiq.com', action: 'Decision Submitted', entity: 'APP-2024-084921', decision: 'Manual Review', model: 'XGB-2.4.1', ip: '10.0.1.42', severity: 'info' },
  { id: 'AUD-00890', timestamp: '2024-12-13 09:41:08', user: 'james.l@creditiq.com', action: 'Model Promoted', entity: 'LGB-3.1.0', decision: 'To Staging', model: 'LGB-3.1.0', ip: '10.0.1.15', severity: 'high' },
  { id: 'AUD-00889', timestamp: '2024-12-13 09:18:44', user: 'system@creditiq.com', action: 'PSI Alert Triggered', entity: 'credit_utilization', decision: 'PSI=0.31', model: 'XGB-2.4.1', ip: 'system', severity: 'critical' },
  { id: 'AUD-00888', timestamp: '2024-12-13 08:55:01', user: 'priya.s@creditiq.com', action: 'Validation Report Filed', entity: 'VAL-2024-Q3', decision: 'Approved', model: 'XGB-2.4.1', ip: '10.0.2.8', severity: 'info' },
  { id: 'AUD-00887', timestamp: '2024-12-13 08:30:12', user: 'system@creditiq.com', action: 'Batch Scoring Run', entity: 'BATCH-20241213', decision: '12,841 scored', model: 'XGB-2.4.1', ip: 'system', severity: 'info' },
  { id: 'AUD-00886', timestamp: '2024-12-12 17:22:55', user: 'admin@creditiq.com', action: 'Role Permission Updated', entity: 'priya.s@creditiq.com', decision: 'VALIDATOR granted', model: '—', ip: '10.0.1.1', severity: 'high' },
  { id: 'AUD-00885', timestamp: '2024-12-12 16:45:33', user: 'james.l@creditiq.com', action: 'Decision Overridden', entity: 'APP-2024-084812', decision: 'APPROVE (was REJECT)', model: 'XGB-2.4.1', ip: '10.0.1.15', severity: 'critical' },
  { id: 'AUD-00884', timestamp: '2024-12-12 14:12:09', user: 'sarah.r@creditiq.com', action: 'Report Exported', entity: 'RPT-Q4-2024', decision: 'PDF exported', model: '—', ip: '10.0.1.42', severity: 'info' },
]

const regulatoryEvents = [
  { date: 'Jan 15, 2025', regulation: 'Basel III SR 11-7', type: 'Annual Review', status: 'scheduled', owner: 'Risk Analytics' },
  { date: 'Dec 31, 2024', regulation: 'CECL ASC 326', type: 'Q4 Disclosure', status: 'in-progress', owner: 'Finance' },
  { date: 'Dec 15, 2024', regulation: 'ECOA Reg B', type: 'Adverse Action Audit', status: 'complete', owner: 'Compliance' },
  { date: 'Nov 30, 2024', regulation: 'FCRA', type: 'Consumer Dispute Review', status: 'complete', owner: 'Compliance' },
  { date: 'Oct 15, 2024', regulation: 'IFRS 9', type: 'ECL Validation', status: 'complete', owner: 'Risk Analytics' },
]

const userActivity = [
  { user: 'sarah.r@creditiq.com', role: 'Senior Underwriter', decisions: 142, overrides: 3, reports: 8, lastActive: '2m ago' },
  { user: 'james.l@creditiq.com', role: 'Model Risk Officer', decisions: 0, overrides: 7, reports: 24, lastActive: '45m ago' },
  { user: 'priya.s@creditiq.com', role: 'Model Validator', decisions: 0, overrides: 0, reports: 31, lastActive: '2h ago' },
  { user: 'marcus.t@creditiq.com', role: 'Credit Analyst', decisions: 289, overrides: 12, reports: 4, lastActive: '3h ago' },
  { user: 'system@creditiq.com', role: 'Automated System', decisions: 12841, overrides: 0, reports: 3, lastActive: 'just now' },
]

const severityColors: Record<string, string> = {
  critical: '#EF4444',
  high: '#F59E0B',
  info: '#3B82F6',
}

export default function AuditCompliance() {
  const [filter, setFilter] = useState('all')

  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Audit & Compliance Center
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Immutable audit trail · ECOA/FCRA/Basel/IFRS 9 compliant</p>
        </div>
        <div className="flex items-center gap-2">
          <button className="flex items-center gap-1.5 px-3 h-7 rounded-md text-[11px]"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#94A3B8' }}>
            <Download size={11} />
            Export Audit Log
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
        {[
          { label: 'Audit Events (30d)', val: '8,942', icon: FileCheck, color: '#3B82F6' },
          { label: 'Decision Overrides', val: '22', icon: AlertTriangle, color: '#F59E0B' },
          { label: 'Compliance Score', val: '94.3%', icon: Shield, color: '#10B981' },
          { label: 'Open Investigations', val: '3', icon: Clock, color: '#EF4444' },
        ].map((s, i) => {
          const Icon = s.icon
          return (
            <div key={i} className="rounded-xl p-3.5" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
              <div className="flex items-center justify-between mb-2">
                <span className="text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{s.label}</span>
                <Icon size={12} style={{ color: s.color }} />
              </div>
              <div className="text-xl font-bold" style={{ color: s.color, fontFamily: 'JetBrains Mono, monospace' }}>{s.val}</div>
            </div>
          )
        })}
      </div>

      {/* Audit Log */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Immutable Audit Log</h3>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1.5 px-3 h-7 rounded-md" style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}>
              <Search size={11} style={{ color: '#64748B' }} />
              <input placeholder="Search events..." className="bg-transparent text-[11px] outline-none w-32" style={{ color: '#94A3B8' }} />
            </div>
            <div className="flex items-center gap-1">
              {['all', 'critical', 'high', 'info'].map(f => (
                <button key={f} onClick={() => setFilter(f)}
                  className="px-2.5 py-1 rounded text-[10px] capitalize transition-colors"
                  style={{
                    background: filter === f ? 'rgba(59,130,246,0.15)' : 'rgba(255,255,255,0.04)',
                    color: filter === f ? '#60A5FA' : '#64748B',
                    border: filter === f ? '1px solid rgba(59,130,246,0.3)' : '1px solid rgba(255,255,255,0.06)',
                  }}>
                  {f}
                </button>
              ))}
            </div>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
                {['Audit ID', 'Timestamp', 'User', 'Action', 'Entity', 'Decision', 'Model', 'Severity'].map(h => (
                  <th key={h} className="text-left py-2 px-2 text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {auditLogs
                .filter(l => filter === 'all' || l.severity === filter)
                .map((log, i) => {
                  const c = severityColors[log.severity] || '#64748B'
                  return (
                    <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}
                      onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.02)')}
                      onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                      <td className="py-2 px-2 text-[10px] font-semibold" style={{ color: '#3B82F6', fontFamily: 'JetBrains Mono, monospace' }}>{log.id}</td>
                      <td className="py-2 px-2 text-[10px]" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>{log.timestamp}</td>
                      <td className="py-2 px-2 text-[10px]" style={{ color: '#94A3B8' }}>{log.user}</td>
                      <td className="py-2 px-2 text-[11px] font-medium" style={{ color: '#CBD5E1' }}>{log.action}</td>
                      <td className="py-2 px-2 text-[10px]" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>{log.entity}</td>
                      <td className="py-2 px-2 text-[10px]" style={{ color: '#94A3B8' }}>{log.decision}</td>
                      <td className="py-2 px-2 text-[10px]" style={{ color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>{log.model}</td>
                      <td className="py-2 px-2">
                        <div className="flex items-center gap-1">
                          <div className="w-1.5 h-1.5 rounded-full" style={{ background: c }} />
                          <span className="text-[9px] capitalize" style={{ color: c }}>{log.severity}</span>
                        </div>
                      </td>
                    </tr>
                  )
                })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Regulatory + User Activity */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Regulatory Events */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Regulatory Events Timeline</h3>
          <div className="relative pl-4">
            <div className="absolute left-4 top-0 bottom-0 w-px" style={{ background: 'rgba(255,255,255,0.07)' }} />
            <div className="space-y-4">
              {regulatoryEvents.map((ev, i) => {
                const colors = { scheduled: '#3B82F6', 'in-progress': '#F59E0B', complete: '#10B981' }
                const c = colors[ev.status as keyof typeof colors]
                return (
                  <div key={i} className="relative flex items-start gap-4 pl-3">
                    <div className="absolute left-0 top-1.5 w-2 h-2 rounded-full -translate-x-1/2" style={{ background: c }} />
                    <div className="flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-[10px] font-semibold" style={{ color: '#475569' }}>{ev.date}</span>
                        <span className="text-[9px] px-1.5 py-0.5 rounded" style={{ background: `${c}15`, color: c }}>{ev.status}</span>
                      </div>
                      <p className="text-xs mt-0.5 font-medium" style={{ color: '#CBD5E1' }}>{ev.regulation} — {ev.type}</p>
                      <p className="text-[10px] mt-0.5" style={{ color: '#475569' }}>Owner: {ev.owner}</p>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>

        {/* User Activity */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>User Activity Monitor</h3>
          <div className="space-y-2">
            {userActivity.map((u, i) => (
              <div key={i} className="flex items-center gap-3 px-3 py-2.5 rounded-lg"
                style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)' }}
                onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.05)')}
                onMouseLeave={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.03)')}>
                <div className="w-7 h-7 rounded-full flex items-center justify-center text-[9px] font-bold flex-shrink-0"
                  style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', color: '#fff' }}>
                  {u.user.split('.')[0][0].toUpperCase()}{u.user.split('.')[1]?.[0]?.toUpperCase() || ''}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-[11px] font-medium" style={{ color: '#F1F5F9' }}>{u.user}</div>
                  <div className="text-[9px]" style={{ color: '#475569' }}>{u.role}</div>
                </div>
                <div className="hidden md:grid grid-cols-3 gap-3 text-center">
                  {[
                    { label: 'Decisions', val: u.decisions.toLocaleString() },
                    { label: 'Overrides', val: u.overrides, alert: u.overrides > 10 },
                    { label: 'Reports', val: u.reports },
                  ].map((m, j) => (
                    <div key={j}>
                      <div className="text-[9px]" style={{ color: '#475569' }}>{m.label}</div>
                      <div className="text-[11px] font-semibold" style={{
                        color: m.alert ? '#F59E0B' : '#F1F5F9',
                        fontFamily: 'JetBrains Mono, monospace',
                      }}>{m.val}</div>
                    </div>
                  ))}
                </div>
                <span className="text-[9px] flex-shrink-0" style={{ color: '#475569' }}>{u.lastActive}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
