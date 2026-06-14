import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Cell, AreaChart, Area
} from 'recharts'
import { User, Calendar, CreditCard, TrendingUp, TrendingDown, AlertTriangle } from 'lucide-react'

const paymentHistory = [
  { month: 'Jan', paid: 100, missed: 0, late: 0 },
  { month: 'Feb', paid: 100, missed: 0, late: 0 },
  { month: 'Mar', paid: 100, missed: 0, late: 0 },
  { month: 'Apr', paid: 85, missed: 0, late: 15 },
  { month: 'May', paid: 100, missed: 0, late: 0 },
  { month: 'Jun', paid: 100, missed: 0, late: 0 },
  { month: 'Jul', paid: 70, missed: 30, late: 0 },
  { month: 'Aug', paid: 100, missed: 0, late: 0 },
  { month: 'Sep', paid: 100, missed: 0, late: 0 },
  { month: 'Oct', paid: 100, missed: 0, late: 0 },
  { month: 'Nov', paid: 100, missed: 0, late: 0 },
  { month: 'Dec', paid: 100, missed: 0, late: 0 },
]

const creditScoreHistory = [
  { month: 'Jul \'23', score: 701 },
  { month: 'Aug \'23', score: 698 },
  { month: 'Sep \'23', score: 695 },
  { month: 'Oct \'23', score: 688 },
  { month: 'Nov \'23', score: 684 },
  { month: 'Dec \'23', score: 679 },
  { month: 'Jan \'24', score: 671 },
  { month: 'Feb \'24', score: 668 },
  { month: 'Mar \'24', score: 673 },
  { month: 'Apr \'24', score: 676 },
  { month: 'May \'24', score: 680 },
  { month: 'Dec \'24', score: 682 },
]

const debtBreakdown = [
  { type: 'Mortgage', balance: 0, limit: 0, util: 0 },
  { type: 'Auto Loan', balance: 18400, limit: 25000, util: 73.6 },
  { type: 'Credit Card #1', balance: 8200, limit: 11000, util: 74.5 },
  { type: 'Credit Card #2', balance: 3800, limit: 6500, util: 58.5 },
  { type: 'Student Loan', balance: 112400, limit: 120000, util: 93.7 },
  { type: 'Personal Loan', balance: 0, limit: 0, util: 0 },
]

const timeline = [
  { date: 'Oct 2024', event: 'New credit inquiry — CreditIQ Platform', type: 'inquiry', severity: 'neutral' },
  { date: 'Jul 2024', event: 'Missed payment — Auto Loan (30 days)', type: 'derog', severity: 'high' },
  { date: 'Apr 2024', event: 'Late payment — Credit Card #1 (15 days)', type: 'late', severity: 'medium' },
  { date: 'Jan 2024', event: 'Credit limit increase — Card #1 +$1,500', type: 'positive', severity: 'positive' },
  { date: 'Nov 2023', event: 'Credit inquiry — mortgage pre-approval', type: 'inquiry', severity: 'neutral' },
  { date: 'Jun 2023', event: 'Student loan refinanced at 5.25%', type: 'positive', severity: 'positive' },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} className="text-xs font-medium" style={{ color: p.color }}>{p.name}: {p.value}</p>
      ))}
    </div>
  )
}

export default function ApplicantIntelligence() {
  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Applicant Intelligence
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Complete Customer Risk Profile · Marcus J. Williams</p>
        </div>
      </div>

      {/* Applicant Header Card */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <div className="flex items-center gap-4 flex-wrap">
          <div className="w-12 h-12 rounded-full flex items-center justify-center font-bold"
            style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', color: '#fff', fontSize: 16 }}>
            MJ
          </div>
          <div className="flex-1">
            <div className="font-semibold" style={{ color: '#F1F5F9', fontSize: 15 }}>Marcus J. Williams</div>
            <div className="text-xs mt-0.5" style={{ color: '#64748B' }}>DOB: Mar 12, 1990 · SSN: ***-**-8821 · ID: CUST-00284921</div>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {[
              { label: 'FICO Score', val: '682', color: '#F59E0B' },
              { label: 'Risk Tier', val: 'MEDIUM-HIGH', color: '#EF4444' },
              { label: 'Total Debt', val: '$142.8K', color: '#94A3B8' },
              { label: 'Member Since', val: '2019', color: '#3B82F6' },
            ].map((m, i) => (
              <div key={i} className="text-center">
                <div className="text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{m.label}</div>
                <div className="text-sm font-bold mt-0.5" style={{ color: m.color, fontFamily: 'JetBrains Mono, monospace' }}>{m.val}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Credit Score History */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Credit Score History</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>18-month FICO trend</p>
          </div>
          <ResponsiveContainer width="100%" height={180}>
            <AreaChart data={creditScoreHistory}>
              <defs>
                <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#F59E0B" stopOpacity={0.25} />
                  <stop offset="100%" stopColor="#F59E0B" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="month" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <YAxis domain={[640, 720]} tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Area type="monotone" dataKey="score" stroke="#F59E0B" strokeWidth={2} fill="url(#scoreGrad)" name="FICO" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Payment Behavior */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Payment Behaviour (12mo)</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>On-time, late, and missed payments</p>
          </div>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={paymentHistory} barSize={12} barGap={1}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
              <XAxis dataKey="month" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="paid" fill="#10B981" stackId="a" radius={[0, 0, 0, 0]} name="paid" />
              <Bar dataKey="late" fill="#F59E0B" stackId="a" name="late" />
              <Bar dataKey="missed" fill="#EF4444" stackId="a" radius={[2, 2, 0, 0]} name="missed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Debt Analysis */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Debt & Utilization Analysis</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                {['Account', 'Balance', 'Limit', 'Utilization', 'Status'].map(h => (
                  <th key={h} className="text-left py-2 px-3 text-[10px] uppercase tracking-wider font-semibold" style={{ color: '#475569' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {debtBreakdown.filter(d => d.balance > 0 || d.limit > 0).map((d, i) => {
                const utilColor = d.util > 80 ? '#EF4444' : d.util > 60 ? '#F59E0B' : '#10B981'
                return (
                  <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}
                    onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.02)')}
                    onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                    <td className="py-2.5 px-3 text-xs" style={{ color: '#CBD5E1' }}>{d.type}</td>
                    <td className="py-2.5 px-3 text-xs font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>${d.balance.toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-xs" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>{d.limit > 0 ? `$${d.limit.toLocaleString()}` : '—'}</td>
                    <td className="py-2.5 px-3">
                      <div className="flex items-center gap-2">
                        <div className="w-20 h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
                          <div className="h-full rounded-full" style={{ width: `${d.util}%`, background: utilColor }} />
                        </div>
                        <span className="text-[10px] font-semibold" style={{ color: utilColor, fontFamily: 'JetBrains Mono, monospace' }}>{d.util}%</span>
                      </div>
                    </td>
                    <td className="py-2.5 px-3">
                      <span className="text-[10px] px-2 py-0.5 rounded"
                        style={{ background: d.util > 80 ? 'rgba(239,68,68,0.1)' : 'rgba(245,158,11,0.1)', color: d.util > 80 ? '#EF4444' : '#F59E0B' }}>
                        {d.util > 80 ? 'Critical' : 'Warning'}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Timeline */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <h3 className="text-sm font-semibold mb-4" style={{ color: '#F1F5F9' }}>Applicant Credit Timeline</h3>
        <div className="relative pl-4">
          <div className="absolute left-4 top-0 bottom-0 w-px" style={{ background: 'rgba(255,255,255,0.08)' }} />
          <div className="space-y-4">
            {timeline.map((ev, i) => {
              const colors = { high: '#EF4444', medium: '#F59E0B', positive: '#10B981', neutral: '#64748B' }
              const c = colors[ev.severity as keyof typeof colors]
              return (
                <div key={i} className="relative flex items-start gap-4 pl-4">
                  <div className="absolute left-0 top-1.5 w-2 h-2 rounded-full -translate-x-1/2" style={{ background: c, boxShadow: `0 0 6px ${c}` }} />
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-semibold" style={{ color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>{ev.date}</span>
                      {ev.severity !== 'neutral' && (
                        <span className="text-[9px] px-1.5 py-0.5 rounded capitalize"
                          style={{ background: `${c}15`, color: c }}>
                          {ev.severity}
                        </span>
                      )}
                    </div>
                    <p className="text-xs mt-0.5" style={{ color: '#CBD5E1' }}>{ev.event}</p>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
