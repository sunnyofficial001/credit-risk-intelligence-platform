import { useState } from 'react'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, ReferenceLine } from 'recharts'
import { Activity, AlertTriangle, CheckCircle, Clock, TrendingUp, TrendingDown, Zap } from 'lucide-react'

const psiData = Array.from({ length: 24 }, (_, i) => ({
  week: `W${i + 1}`,
  psi: +(Math.random() * 0.15 + 0.05 + (i > 18 ? 0.15 : 0)).toFixed(3),
  threshold: 0.25,
  warning: 0.1,
}))
psiData[21].psi = 0.31
psiData[22].psi = 0.28

const csiData = Array.from({ length: 24 }, (_, i) => ({
  week: `W${i + 1}`,
  csi: +(Math.random() * 0.08 + 0.02).toFixed(3),
  threshold: 0.15,
}))

const driftFeatures = [
  { feature: 'credit_utilization', psi: 0.31, status: 'breach', change: '+0.19' },
  { feature: 'dti_ratio', psi: 0.19, status: 'warning', change: '+0.09' },
  { feature: 'annual_income', psi: 0.08, status: 'stable', change: '+0.02' },
  { feature: 'payment_history', psi: 0.05, status: 'stable', change: '+0.01' },
  { feature: 'num_inquiries', psi: 0.12, status: 'warning', change: '+0.06' },
  { feature: 'employment_length', psi: 0.04, status: 'stable', change: '-0.01' },
  { feature: 'account_age_avg', psi: 0.06, status: 'stable', change: '+0.02' },
  { feature: 'total_debt', psi: 0.09, status: 'stable', change: '+0.03' },
]

const alerts = [
  { id: 1, severity: 'critical', title: 'PSI Threshold Breach', desc: 'credit_utilization PSI=0.31 exceeds limit 0.25', time: '2m ago', resolved: false },
  { id: 2, severity: 'warning', title: 'Feature Drift Detected', desc: 'dti_ratio PSI=0.19 approaching threshold', time: '14m ago', resolved: false },
  { id: 3, severity: 'warning', title: 'Score Distribution Shift', desc: 'Bin 620-640 volume increased 18% WoW', time: '1h ago', resolved: false },
  { id: 4, severity: 'info', title: 'Monthly Recalibration Due', desc: 'XGBoost v2.4.1 — scheduled for Dec 31', time: '2h ago', resolved: false },
  { id: 5, severity: 'success', title: 'Data Quality Check Passed', desc: 'All 47 features within acceptable ranges', time: '6h ago', resolved: true },
]

const modelHealth = [
  { name: 'AUC ROC', current: 0.847, baseline: 0.861, status: 'warning' },
  { name: 'KS Statistic', current: 52.3, baseline: 54.1, status: 'warning' },
  { name: 'Gini', current: 0.694, baseline: 0.722, status: 'warning' },
  { name: 'RMSE', current: 0.0842, baseline: 0.0821, status: 'warning' },
  { name: 'Log Loss', current: 0.2341, baseline: 0.2198, status: 'degraded' },
  { name: 'Precision@90', current: 0.783, baseline: 0.801, status: 'stable' },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} className="text-xs" style={{ color: p.color || '#F1F5F9' }}>{p.name}: {p.value}</p>
      ))}
    </div>
  )
}

export default function MonitoringCenter() {
  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Monitoring Center
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Real-time model & data quality surveillance · XGBoost v2.4.1</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-2 px-3 h-7 rounded-md text-[11px]"
            style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)', color: '#EF4444' }}>
            <AlertTriangle size={11} />
            2 Active Breaches
          </div>
          <div className="flex items-center gap-1.5 px-3 h-7 rounded-md text-[11px]"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#94A3B8' }}>
            <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: '#10B981' }} />
            Live
          </div>
        </div>
      </div>

      {/* Status overview */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
        {[
          { label: 'PSI Status', val: 'BREACH', sub: 'credit_utilization 0.31', color: '#EF4444', icon: AlertTriangle },
          { label: 'CSI Status', val: 'STABLE', sub: 'All features within range', color: '#10B981', icon: CheckCircle },
          { label: 'Data Quality', val: '98.4%', sub: '47/48 features pass', color: '#10B981', icon: Activity },
          { label: 'Model Latency', val: '12ms', sub: 'p50 · SLA: <50ms', color: '#3B82F6', icon: Zap },
        ].map((s, i) => {
          const Icon = s.icon
          return (
            <div key={i} className="rounded-xl p-3.5" style={{ background: '#111827', border: `1px solid ${i === 0 ? 'rgba(239,68,68,0.25)' : 'rgba(255,255,255,0.07)'}` }}>
              <div className="flex items-center justify-between mb-2">
                <span className="text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{s.label}</span>
                <Icon size={12} style={{ color: s.color }} />
              </div>
              <div className="text-lg font-bold" style={{ color: s.color, fontFamily: 'JetBrains Mono, monospace' }}>{s.val}</div>
              <div className="text-[10px] mt-0.5" style={{ color: '#64748B' }}>{s.sub}</div>
            </div>
          )
        })}
      </div>

      {/* PSI Chart */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>PSI Monitoring — 24 Weeks</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Population Stability Index over time</p>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={psiData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="week" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} interval={3} />
              <YAxis tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <ReferenceLine y={0.25} stroke="#EF4444" strokeDasharray="4 2" strokeOpacity={0.6}
                label={{ value: 'Breach', fill: '#EF4444', fontSize: 9, position: 'right' }} />
              <ReferenceLine y={0.1} stroke="#F59E0B" strokeDasharray="4 2" strokeOpacity={0.4}
                label={{ value: 'Warn', fill: '#F59E0B', fontSize: 9, position: 'right' }} />
              <Line type="monotone" dataKey="psi" stroke="#3B82F6" strokeWidth={2} dot={(props) => {
                const { cx, cy, value } = props
                return value > 0.25 ? (
                  <circle key={`dot-${cx}-${cy}`} cx={cx} cy={cy} r={4} fill="#EF4444" stroke="#EF4444" strokeWidth={2} />
                ) : <circle key={`dot-${cx}-${cy}`} cx={cx} cy={cy} r={2} fill="#3B82F6" />
              }} name="PSI" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Feature Stability */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Feature Stability Index</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>PSI per feature — current month vs baseline</p>
          </div>
          <div className="space-y-2">
            {driftFeatures.map((f, i) => {
              const color = f.status === 'breach' ? '#EF4444' : f.status === 'warning' ? '#F59E0B' : '#10B981'
              const pct = Math.min((f.psi / 0.4) * 100, 100)
              return (
                <div key={i} className="flex items-center gap-2">
                  <span className="text-[10px] w-28 text-right" style={{ color: '#94A3B8', fontFamily: 'JetBrains Mono, monospace' }}>
                    {f.feature}
                  </span>
                  <div className="flex-1 h-3 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, background: color }} />
                  </div>
                  <span className="text-[10px] w-8 font-semibold" style={{ color, fontFamily: 'JetBrains Mono, monospace' }}>{f.psi}</span>
                  <span className="text-[9px] px-1.5 py-0.5 rounded w-14 text-center"
                    style={{ background: `${color}15`, color }}>
                    {f.status}
                  </span>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Model Health + Alerts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Model Health */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Model Health Metrics</h3>
          <table className="w-full">
            <thead>
              <tr>
                {['Metric', 'Current', 'Baseline', 'Δ', 'Status'].map(h => (
                  <th key={h} className="text-left py-1.5 px-2 text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {modelHealth.map((m, i) => {
                const delta = (m.current - m.baseline)
                const statusColor = m.status === 'stable' ? '#10B981' : m.status === 'warning' ? '#F59E0B' : '#EF4444'
                return (
                  <tr key={i} style={{ borderTop: '1px solid rgba(255,255,255,0.04)' }}>
                    <td className="py-2 px-2 text-xs" style={{ color: '#CBD5E1', fontFamily: 'JetBrains Mono, monospace' }}>{m.name}</td>
                    <td className="py-2 px-2 text-xs font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{m.current}</td>
                    <td className="py-2 px-2 text-xs" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>{m.baseline}</td>
                    <td className="py-2 px-2 text-xs flex items-center gap-1">
                      {delta < 0 ? <TrendingDown size={10} style={{ color: '#EF4444' }} /> : <TrendingUp size={10} style={{ color: '#EF4444' }} />}
                      <span style={{ color: '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>{delta.toFixed(3)}</span>
                    </td>
                    <td className="py-2 px-2">
                      <span className="text-[9px] px-1.5 py-0.5 rounded capitalize"
                        style={{ background: `${statusColor}15`, color: statusColor }}>
                        {m.status}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        {/* Alerts */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Alert Management</h3>
            <button className="text-[11px] px-2.5 py-1 rounded" style={{ background: 'rgba(255,255,255,0.04)', color: '#94A3B8', border: '1px solid rgba(255,255,255,0.08)' }}>
              Resolve All
            </button>
          </div>
          <div className="space-y-2">
            {alerts.map(a => {
              const colors = { critical: '#EF4444', warning: '#F59E0B', info: '#3B82F6', success: '#10B981' }
              const c = colors[a.severity as keyof typeof colors]
              return (
                <div key={a.id} className="flex items-start gap-3 px-3 py-2.5 rounded-lg"
                  style={{
                    background: a.resolved ? 'rgba(255,255,255,0.02)' : `${c}08`,
                    border: `1px solid ${a.resolved ? 'rgba(255,255,255,0.05)' : `${c}25`}`,
                    opacity: a.resolved ? 0.6 : 1,
                  }}>
                  <div className="w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0"
                    style={{ background: c, boxShadow: !a.resolved ? `0 0 6px ${c}` : 'none' }} />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-semibold" style={{ color: a.resolved ? '#475569' : '#F1F5F9' }}>{a.title}</span>
                      {a.resolved && <span className="text-[9px]" style={{ color: '#475569' }}>RESOLVED</span>}
                    </div>
                    <p className="text-[10px] mt-0.5" style={{ color: '#64748B' }}>{a.desc}</p>
                  </div>
                  <span className="text-[9px] flex-shrink-0" style={{ color: '#475569' }}>{a.time}</span>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
