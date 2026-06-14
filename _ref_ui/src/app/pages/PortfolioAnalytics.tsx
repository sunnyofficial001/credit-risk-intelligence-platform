import {
  BarChart, Bar, LineChart, Line, AreaChart, Area, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend
} from 'recharts'

const vintageData = [
  { quarter: 'Q1 \'22', v2022: 2.1, v2023: null, v2024: null },
  { quarter: 'Q2 \'22', v2022: 3.4, v2023: null, v2024: null },
  { quarter: 'Q3 \'22', v2022: 4.8, v2023: null, v2024: null },
  { quarter: 'Q4 \'22', v2022: 5.2, v2023: null, v2024: null },
  { quarter: 'Q1 \'23', v2022: 6.1, v2023: 2.3, v2024: null },
  { quarter: 'Q2 \'23', v2022: 6.8, v2023: 3.9, v2024: null },
  { quarter: 'Q3 \'23', v2022: 7.1, v2023: 5.4, v2024: null },
  { quarter: 'Q4 \'23', v2022: 7.4, v2023: 6.2, v2024: null },
  { quarter: 'Q1 \'24', v2022: 7.6, v2023: 7.0, v2024: 1.8 },
  { quarter: 'Q2 \'24', v2022: 7.8, v2023: 7.4, v2024: 3.1 },
  { quarter: 'Q3 \'24', v2022: 7.9, v2023: 7.6, v2024: 4.2 },
  { quarter: 'Q4 \'24', v2022: 8.0, v2023: 7.8, v2024: 5.1 },
]

const delinquencyTrend = [
  { month: 'Jan', d30: 3.1, d60: 1.4, d90: 0.7 },
  { month: 'Feb', d30: 3.3, d60: 1.5, d90: 0.8 },
  { month: 'Mar', d30: 3.0, d60: 1.3, d90: 0.6 },
  { month: 'Apr', d30: 3.6, d60: 1.7, d90: 0.9 },
  { month: 'May', d30: 3.4, d60: 1.6, d90: 0.8 },
  { month: 'Jun', d30: 3.8, d60: 1.8, d90: 1.0 },
  { month: 'Jul', d30: 4.1, d60: 2.0, d90: 1.1 },
  { month: 'Aug', d30: 3.9, d60: 1.9, d90: 1.0 },
  { month: 'Sep', d30: 3.7, d60: 1.8, d90: 0.9 },
  { month: 'Oct', d30: 3.9, d60: 1.9, d90: 1.0 },
  { month: 'Nov', d30: 4.2, d60: 2.1, d90: 1.2 },
  { month: 'Dec', d30: 4.0, d60: 2.0, d90: 1.1 },
]

const industryConcentration = [
  { industry: 'Technology', exposure: 4.1, pct: 16.6 },
  { industry: 'Healthcare', exposure: 3.8, pct: 15.4 },
  { industry: 'Finance', exposure: 3.2, pct: 12.9 },
  { industry: 'Manufacturing', exposure: 2.9, pct: 11.7 },
  { industry: 'Retail', exposure: 2.6, pct: 10.5 },
  { industry: 'Education', exposure: 2.3, pct: 9.3 },
  { industry: 'Government', exposure: 1.9, pct: 7.7 },
  { industry: 'Other', exposure: 3.9, pct: 15.8 },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      {payload.map((p: any) => p.value != null && (
        <p key={p.name} className="text-xs" style={{ color: p.color }}>{p.name}: {p.value}%</p>
      ))}
    </div>
  )
}

export default function PortfolioAnalytics() {
  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Portfolio Analytics
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Institutional-grade portfolio intelligence · As of Dec 2024</p>
        </div>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 xl:grid-cols-5 gap-3">
        {[
          { label: 'Total Exposure', val: '$24.7B', sub: '1.24M accounts', color: '#3B82F6' },
          { label: 'Expected Loss', val: '$847M', sub: '3.43% of portfolio', color: '#F59E0B' },
          { label: 'Risk Capital', val: '$2.1B', sub: 'CAR 14.2%', color: '#10B981' },
          { label: 'Net Charge-Off', val: '1.82%', sub: '+0.12pp YoY', color: '#EF4444' },
          { label: 'Coverage Ratio', val: '148%', sub: 'Above requirement', color: '#10B981' },
        ].map((k, i) => (
          <div key={i} className="rounded-xl p-3.5" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
            <div className="text-[9px] uppercase tracking-wider mb-1.5" style={{ color: '#475569' }}>{k.label}</div>
            <div className="text-xl font-bold" style={{ color: k.color, fontFamily: 'JetBrains Mono, monospace' }}>{k.val}</div>
            <div className="text-[10px] mt-0.5" style={{ color: '#64748B' }}>{k.sub}</div>
          </div>
        ))}
      </div>

      {/* Vintage Analysis */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Vintage Analysis</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Cumulative loss rate (%) by origination vintage</p>
          </div>
          <div className="flex items-center gap-4 text-[10px]">
            {[['2022 Vintage', '#EF4444'], ['2023 Vintage', '#F59E0B'], ['2024 Vintage', '#3B82F6']].map(([l, c]) => (
              <div key={l as string} className="flex items-center gap-1.5">
                <div className="w-3 h-0.5 rounded" style={{ background: c as string }} />
                <span style={{ color: '#64748B' }}>{l}</span>
              </div>
            ))}
          </div>
        </div>
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={vintageData}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis dataKey="quarter" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} unit="%" />
            <Tooltip content={<CustomTooltip />} />
            <Line type="monotone" dataKey="v2022" stroke="#EF4444" strokeWidth={2} dot={false} name="2022" connectNulls={false} />
            <Line type="monotone" dataKey="v2023" stroke="#F59E0B" strokeWidth={2} dot={false} name="2023" connectNulls={false} />
            <Line type="monotone" dataKey="v2024" stroke="#3B82F6" strokeWidth={2} dot={false} name="2024" connectNulls={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Delinquency + Industry */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Delinquency */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Delinquency Trends</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>30/60/90+ day past due rates (%)</p>
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={delinquencyTrend}>
              <defs>
                <linearGradient id="d30g" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#F59E0B" stopOpacity={0.25} />
                  <stop offset="100%" stopColor="#F59E0B" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="d60g" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#EF4444" stopOpacity={0.2} />
                  <stop offset="100%" stopColor="#EF4444" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="d90g" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#7C3AED" stopOpacity={0.2} />
                  <stop offset="100%" stopColor="#7C3AED" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="month" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Area type="monotone" dataKey="d30" stroke="#F59E0B" strokeWidth={1.5} fill="url(#d30g)" name="30 DPD" />
              <Area type="monotone" dataKey="d60" stroke="#EF4444" strokeWidth={1.5} fill="url(#d60g)" name="60 DPD" />
              <Area type="monotone" dataKey="d90" stroke="#7C3AED" strokeWidth={1.5} fill="url(#d90g)" name="90 DPD" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Industry Concentration */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Industry Concentration</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Portfolio exposure by borrower sector</p>
          </div>
          <div className="space-y-2.5">
            {industryConcentration.map((ind, i) => {
              const colors = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444', '#06B6D4', '#84CC16', '#64748B']
              const c = colors[i]
              return (
                <div key={i}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-[11px]" style={{ color: '#94A3B8' }}>{ind.industry}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px]" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>${ind.exposure}B</span>
                      <span className="text-[10px] font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{ind.pct}%</span>
                    </div>
                  </div>
                  <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full" style={{ width: `${ind.pct}%`, background: c }} />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Cohort Table */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Cohort Analysis — Default Rate by Risk Grade × Vintage</h3>
        <div className="overflow-x-auto">
          <table className="w-full" style={{ fontFamily: 'JetBrains Mono, monospace' }}>
            <thead>
              <tr>
                <th className="text-left py-2 px-3 text-[10px] uppercase tracking-wider" style={{ color: '#475569' }}>Grade</th>
                {['Q1 \'23', 'Q2 \'23', 'Q3 \'23', 'Q4 \'23', 'Q1 \'24', 'Q2 \'24', 'Q3 \'24', 'Q4 \'24'].map(q => (
                  <th key={q} className="py-2 px-2 text-[10px] text-center" style={{ color: '#475569' }}>{q}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[
                { grade: 'A+', vals: [0.3, 0.4, 0.4, 0.5, 0.4, 0.5, 0.6, 0.5] },
                { grade: 'A', vals: [0.8, 0.9, 1.0, 1.1, 1.0, 1.2, 1.3, 1.1] },
                { grade: 'B', vals: [2.1, 2.3, 2.5, 2.8, 2.6, 2.9, 3.1, 2.8] },
                { grade: 'C', vals: [4.8, 5.2, 5.6, 6.1, 5.8, 6.4, 6.8, 6.2] },
                { grade: 'D', vals: [9.4, 10.1, 11.2, 12.4, 11.8, 13.1, 14.2, 12.9] },
              ].map((row, ri) => (
                <tr key={ri} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                  <td className="py-2 px-3 text-xs font-bold" style={{ color: '#F1F5F9' }}>{row.grade}</td>
                  {row.vals.map((v, ci) => {
                    const color = v > 10 ? '#EF4444' : v > 5 ? '#F59E0B' : v > 2 ? '#3B82F6' : '#10B981'
                    const alpha = Math.min(v / 15, 1)
                    return (
                      <td key={ci} className="py-2 px-2 text-center">
                        <span className="text-[10px] px-1.5 py-0.5 rounded"
                          style={{ background: `${color}${Math.round(alpha * 30 + 8).toString(16).padStart(2, '0')}`, color }}>
                          {v}%
                        </span>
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
  )
}
