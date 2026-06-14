import { useState, useEffect, useRef } from 'react'
import {
  AreaChart, Area, BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend
} from 'recharts'
import { TrendingUp, TrendingDown, AlertTriangle, CheckCircle, DollarSign, Shield, Activity, Globe } from 'lucide-react'

function useCountUp(target: number, duration = 1600, decimals = 0) {
  const [val, setVal] = useState(0)
  useEffect(() => {
    const steps = 60
    const increment = target / steps
    let current = 0
    let step = 0
    const timer = setInterval(() => {
      step++
      current = Math.min(current + increment, target)
      setVal(parseFloat(current.toFixed(decimals)))
      if (step >= steps) clearInterval(timer)
    }, duration / steps)
    return () => clearInterval(timer)
  }, [target, duration, decimals])
  return val
}

const approvalTrend = [
  { month: 'Jul', approved: 68.2, rejected: 31.8 },
  { month: 'Aug', approved: 65.8, rejected: 34.2 },
  { month: 'Sep', approved: 67.1, rejected: 32.9 },
  { month: 'Oct', approved: 69.4, rejected: 30.6 },
  { month: 'Nov', approved: 71.2, rejected: 28.8 },
  { month: 'Dec', approved: 68.4, rejected: 31.6 },
]

const portfolioRisk = [
  { month: 'Jul', exposure: 22.1, el: 0.71, pd: 3.2 },
  { month: 'Aug', exposure: 22.8, el: 0.76, pd: 3.4 },
  { month: 'Sep', exposure: 23.5, el: 0.82, pd: 3.6 },
  { month: 'Oct', exposure: 24.0, el: 0.85, pd: 3.9 },
  { month: 'Nov', exposure: 24.4, el: 0.81, pd: 3.7 },
  { month: 'Dec', exposure: 24.7, el: 0.847, pd: 3.8 },
]

const riskSegments = [
  { name: 'Prime', value: 42, color: '#10B981' },
  { name: 'Near-Prime', value: 31, color: '#3B82F6' },
  { name: 'Subprime', value: 19, color: '#F59E0B' },
  { name: 'Deep Sub', value: 8, color: '#EF4444' },
]

const geoRisk = [
  { region: 'Northeast', exposure: 6.2, pd: 2.9 },
  { region: 'Southeast', exposure: 5.8, pd: 4.1 },
  { region: 'Midwest', exposure: 4.7, pd: 3.5 },
  { region: 'Southwest', exposure: 4.3, pd: 4.8 },
  { region: 'West', exposure: 3.7, pd: 3.2 },
]

const alerts = [
  { id: 1, severity: 'high', text: 'PSI breach — Auto loan segment', time: '2m ago' },
  { id: 2, severity: 'high', text: 'Model drift detected on dti_ratio', time: '14m ago' },
  { id: 3, severity: 'medium', text: 'Subprime concentration > 20% threshold', time: '1h ago' },
  { id: 4, severity: 'low', text: 'Monthly risk report due in 3 days', time: '3h ago' },
]

const kpis = [
  {
    label: 'Total Portfolio Exposure',
    value: 24.7,
    unit: 'B',
    prefix: '$',
    decimals: 1,
    trend: +5.2,
    icon: DollarSign,
    color: '#3B82F6',
    bg: 'rgba(59,130,246,0.1)',
  },
  {
    label: 'Avg Probability of Default',
    value: 3.8,
    unit: '%',
    prefix: '',
    decimals: 1,
    trend: +0.2,
    icon: TrendingUp,
    color: '#F59E0B',
    bg: 'rgba(245,158,11,0.1)',
  },
  {
    label: 'Expected Loss',
    value: 847,
    unit: 'M',
    prefix: '$',
    decimals: 0,
    trend: -3.1,
    icon: Shield,
    color: '#10B981',
    bg: 'rgba(16,185,129,0.1)',
  },
  {
    label: 'Approval Rate',
    value: 68.4,
    unit: '%',
    prefix: '',
    decimals: 1,
    trend: +1.8,
    icon: CheckCircle,
    color: '#10B981',
    bg: 'rgba(16,185,129,0.1)',
  },
  {
    label: 'Portfolio Health Score',
    value: 8.2,
    unit: '/10',
    prefix: '',
    decimals: 1,
    trend: -0.3,
    icon: Activity,
    color: '#8B5CF6',
    bg: 'rgba(139,92,246,0.1)',
  },
  {
    label: 'Active Risk Alerts',
    value: 14,
    unit: '',
    prefix: '',
    decimals: 0,
    trend: +3,
    icon: AlertTriangle,
    color: '#EF4444',
    bg: 'rgba(239,68,68,0.1)',
  },
]

function KPICard({ kpi }: { kpi: typeof kpis[0] }) {
  const count = useCountUp(kpi.value, 1400, kpi.decimals)
  const Icon = kpi.icon
  const isPositive = kpi.trend > 0
  const isRisk = kpi.label.includes('Alert') || kpi.label.includes('Default')
  const trendGood = isRisk ? !isPositive : isPositive

  return (
    <div
      className="rounded-xl p-4 transition-all duration-200 cursor-default group"
      style={{
        background: '#111827',
        border: '1px solid rgba(255,255,255,0.07)',
        transform: 'translateY(0)',
      }}
      onMouseEnter={e => {
        e.currentTarget.style.transform = 'translateY(-2px)'
        e.currentTarget.style.borderColor = 'rgba(59,130,246,0.25)'
        e.currentTarget.style.boxShadow = '0 8px 30px rgba(0,0,0,0.3)'
      }}
      onMouseLeave={e => {
        e.currentTarget.style.transform = 'translateY(0)'
        e.currentTarget.style.borderColor = 'rgba(255,255,255,0.07)'
        e.currentTarget.style.boxShadow = 'none'
      }}
    >
      <div className="flex items-center justify-between mb-3">
        <span className="text-[11px] font-medium tracking-wide" style={{ color: '#64748B' }}>{kpi.label.toUpperCase()}</span>
        <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: kpi.bg }}>
          <Icon size={13} style={{ color: kpi.color }} />
        </div>
      </div>
      <div className="flex items-baseline gap-1 mb-2">
        {kpi.prefix && <span className="text-sm" style={{ color: '#94A3B8' }}>{kpi.prefix}</span>}
        <span className="text-2xl font-bold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>
          {count.toFixed(kpi.decimals)}
        </span>
        <span className="text-sm" style={{ color: '#94A3B8' }}>{kpi.unit}</span>
      </div>
      <div className="flex items-center gap-1">
        {trendGood ? (
          <TrendingUp size={11} style={{ color: '#10B981' }} />
        ) : (
          <TrendingDown size={11} style={{ color: '#EF4444' }} />
        )}
        <span className="text-[10px] font-medium" style={{ color: trendGood ? '#10B981' : '#EF4444' }}>
          {kpi.trend > 0 ? '+' : ''}{kpi.trend}{kpi.unit === '%' || kpi.unit === '/10' ? 'pp' : '%'} MoM
        </span>
      </div>
    </div>
  )
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} className="text-xs font-medium" style={{ color: p.color }}>
          {p.name}: {p.value}{p.name.includes('approved') || p.name.includes('rejected') ? '%' : ''}
        </p>
      ))}
    </div>
  )
}

export default function ExecutiveCommandCenter() {
  return (
    <div className="p-6 space-y-6" style={{ fontFamily: 'Inter, sans-serif' }}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold tracking-tight" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Executive Command Center
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>
            Enterprise Credit Risk Intelligence · Q4 2024 · Real-time
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-2 px-3 h-7 rounded-md text-[11px]"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#94A3B8' }}>
            <Globe size={11} />
            All Regions
          </div>
          <div className="flex items-center gap-2 px-3 h-7 rounded-md text-[11px]"
            style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)', color: '#60A5FA' }}>
            Last 6 months
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        {kpis.map((kpi, i) => <KPICard key={i} kpi={kpi} />)}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        {/* Portfolio Exposure */}
        <div className="xl:col-span-2 rounded-xl p-4"
          style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Portfolio Risk Trend</h3>
              <p className="text-[11px]" style={{ color: '#64748B' }}>Exposure ($B) and PD (%) over time</p>
            </div>
            <div className="flex items-center gap-3 text-[10px]" style={{ color: '#64748B' }}>
              <div className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full" style={{ background: '#3B82F6' }} />Exposure</div>
              <div className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full" style={{ background: '#F59E0B' }} />PD %</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={portfolioRisk}>
              <defs>
                <linearGradient id="expGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#3B82F6" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#3B82F6" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="pdGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#F59E0B" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#F59E0B" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="month" tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis yAxisId="left" tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis yAxisId="right" orientation="right" tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Area yAxisId="left" type="monotone" dataKey="exposure" stroke="#3B82F6" strokeWidth={2} fill="url(#expGrad)" name="exposure" />
              <Area yAxisId="right" type="monotone" dataKey="pd" stroke="#F59E0B" strokeWidth={2} fill="url(#pdGrad)" name="pd" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Risk Segmentation */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-4">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Risk Segmentation</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Portfolio distribution by tier</p>
          </div>
          <ResponsiveContainer width="100%" height={140}>
            <PieChart>
              <Pie data={riskSegments} cx="50%" cy="50%" innerRadius={45} outerRadius={65} dataKey="value" strokeWidth={0}>
                {riskSegments.map((s, i) => <Cell key={i} fill={s.color} />)}
              </Pie>
              <Tooltip content={({ active, payload }) => active && payload?.[0] ? (
                <div className="rounded-lg px-2 py-1.5" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
                  <p className="text-xs font-medium" style={{ color: payload[0].payload.color }}>{payload[0].name}: {payload[0].value}%</p>
                </div>
              ) : null} />
            </PieChart>
          </ResponsiveContainer>
          <div className="space-y-2 mt-2">
            {riskSegments.map((s, i) => (
              <div key={i} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-sm" style={{ background: s.color }} />
                  <span className="text-[11px]" style={{ color: '#94A3B8' }}>{s.name}</span>
                </div>
                <span className="text-[11px] font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{s.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        {/* Approval Trends */}
        <div className="xl:col-span-2 rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Approval & Rejection Trends</h3>
              <p className="text-[11px]" style={{ color: '#64748B' }}>Monthly decision outcomes (%)</p>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={approvalTrend} barSize={24} barGap={4}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
              <XAxis dataKey="month" tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} unit="%" />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="approved" fill="#10B981" radius={[3, 3, 0, 0]} name="approved" />
              <Bar dataKey="rejected" fill="#EF4444" radius={[3, 3, 0, 0]} name="rejected" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Geographic Risk */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-4">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Geographic Risk</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Exposure ($B) by region</p>
          </div>
          <div className="space-y-3 mt-2">
            {geoRisk.map((g, i) => {
              const maxExp = 6.2
              const pct = (g.exposure / maxExp) * 100
              const riskColor = g.pd > 4 ? '#EF4444' : g.pd > 3.5 ? '#F59E0B' : '#10B981'
              return (
                <div key={i}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-[11px]" style={{ color: '#94A3B8' }}>{g.region}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px]" style={{ color: riskColor, fontFamily: 'JetBrains Mono, monospace' }}>PD {g.pd}%</span>
                      <span className="text-[11px] font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>${g.exposure}B</span>
                    </div>
                  </div>
                  <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full transition-all duration-700" style={{ width: `${pct}%`, background: `linear-gradient(90deg, #3B82F6, ${riskColor})` }} />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Alerts & Activity */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        {/* Active Alerts */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Active Risk Alerts</h3>
            <span className="text-[10px] px-2 py-0.5 rounded-full font-semibold"
              style={{ background: 'rgba(239,68,68,0.15)', color: '#EF4444' }}>14 Active</span>
          </div>
          <div className="space-y-2">
            {alerts.map(a => {
              const color = a.severity === 'high' ? '#EF4444' : a.severity === 'medium' ? '#F59E0B' : '#64748B'
              return (
                <div key={a.id} className="flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors cursor-pointer"
                  style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)' }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.06)')}
                  onMouseLeave={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.03)')}>
                  <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ background: color, boxShadow: `0 0 6px ${color}` }} />
                  <span className="text-[11px] flex-1" style={{ color: '#CBD5E1' }}>{a.text}</span>
                  <span className="text-[10px] flex-shrink-0" style={{ color: '#475569' }}>{a.time}</span>
                </div>
              )
            })}
          </div>
        </div>

        {/* Portfolio Heatmap */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Portfolio Risk Heatmap</h3>
              <p className="text-[11px]" style={{ color: '#64748B' }}>Loss rate by segment × vintage</p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-[10px]" style={{ fontFamily: 'JetBrains Mono, monospace' }}>
              <thead>
                <tr>
                  <th className="text-left pb-2 pr-2" style={{ color: '#475569' }}>Segment</th>
                  {['2021', '2022', '2023', '2024'].map(y => (
                    <th key={y} className="pb-2 px-2 text-center" style={{ color: '#475569' }}>{y}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[
                  { name: 'Prime', vals: [1.2, 1.4, 1.8, 1.6] },
                  { name: 'Near-Prime', vals: [3.1, 3.8, 4.2, 3.9] },
                  { name: 'Subprime', vals: [6.8, 7.4, 8.1, 7.7] },
                  { name: 'Deep Sub', vals: [12.1, 13.4, 14.8, 13.2] },
                ].map((row, ri) => (
                  <tr key={ri}>
                    <td className="pr-2 py-1.5 text-left" style={{ color: '#94A3B8' }}>{row.name}</td>
                    {row.vals.map((v, ci) => {
                      const intensity = v / 15
                      const color = v > 10 ? '#EF4444' : v > 6 ? '#F59E0B' : v > 3 ? '#3B82F6' : '#10B981'
                      return (
                        <td key={ci} className="px-2 py-1.5 text-center">
                          <div className="inline-block px-2 py-0.5 rounded"
                            style={{ background: `${color}${Math.round(intensity * 35 + 15).toString(16).padStart(2, '0')}`, color }}>
                            {v}%
                          </div>
                        </td>
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
