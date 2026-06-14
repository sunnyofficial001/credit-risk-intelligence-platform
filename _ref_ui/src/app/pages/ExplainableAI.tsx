import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine
} from 'recharts'
import { Brain, TrendingUp, TrendingDown, AlertTriangle, CheckCircle } from 'lucide-react'

const shapValues = [
  { feature: 'Base value', value: 0, cumulative: 0.12, type: 'base' },
  { feature: 'credit_utilization', value: 0.14, cumulative: 0.26, type: 'neg' },
  { feature: 'num_inquiries', value: 0.08, cumulative: 0.34, type: 'neg' },
  { feature: 'dti_ratio', value: 0.07, cumulative: 0.41, type: 'neg' },
  { feature: 'derogatory_marks', value: 0.05, cumulative: 0.46, type: 'neg' },
  { feature: 'employment_length', value: -0.09, cumulative: 0.37, type: 'pos' },
  { feature: 'payment_history_12m', value: -0.08, cumulative: 0.29, type: 'pos' },
  { feature: 'annual_income', value: -0.05, cumulative: 0.24, type: 'pos' },
  { feature: 'account_age_avg', value: -0.04, cumulative: 0.20, type: 'pos' },
]

const featureImportance = [
  { feature: 'credit_utilization', importance: 0.187 },
  { feature: 'payment_history', importance: 0.162 },
  { feature: 'dti_ratio', importance: 0.143 },
  { feature: 'num_inquiries', importance: 0.121 },
  { feature: 'employment_length', importance: 0.108 },
  { feature: 'annual_income', importance: 0.094 },
  { feature: 'account_age_avg', importance: 0.079 },
  { feature: 'total_debt', importance: 0.068 },
  { feature: 'derogatory_marks', importance: 0.038 },
].reverse()

const waterfall = [
  { name: 'Base PD', value: 0.12, isBase: true },
  { name: '+ utilization', value: 0.14, isNeg: true },
  { name: '+ inquiries', value: 0.08, isNeg: true },
  { name: '+ dti_ratio', value: 0.07, isNeg: true },
  { name: '+ derog', value: 0.05, isNeg: true },
  { name: '- empl_len', value: -0.09, isPos: true },
  { name: '- pay_hist', value: -0.08, isPos: true },
  { name: '- income', value: -0.05, isPos: true },
  { name: 'Final PD', value: 0.084, isFinal: true },
]

const adverseReasons = [
  { code: 'U01', reason: 'Proportion of balances to credit limits is too high', weight: 'High' },
  { code: 'I03', reason: 'Too many inquiries in last 12 months', weight: 'High' },
  { code: 'D02', reason: 'Debt-to-income ratio exceeds threshold', weight: 'Medium' },
  { code: 'P04', reason: 'Derogatory public record or collection filed', weight: 'Medium' },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.[0]) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      <p className="text-xs font-semibold" style={{ color: '#F1F5F9' }}>{payload[0].value?.toFixed(3)}</p>
    </div>
  )
}

export default function ExplainableAI() {
  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Explainable AI Center
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>
            SHAP Analysis · Application #APP-2024-084921 · XGBoost v2.4.1
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className="px-3 h-7 rounded-md flex items-center gap-2 text-[11px]"
            style={{ background: 'rgba(139,92,246,0.1)', border: '1px solid rgba(139,92,246,0.2)', color: '#A78BFA' }}>
            <Brain size={11} />
            SHAP Active
          </div>
        </div>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
        {[
          { label: 'Final PD Score', value: '8.4%', change: 'High vs 3.8% avg', color: '#EF4444', icon: AlertTriangle },
          { label: 'Risk Category', value: 'MEDIUM-HIGH', change: 'Borderline approval', color: '#F59E0B', icon: AlertTriangle },
          { label: 'Positive Factors', value: '4', change: '+22pp total benefit', color: '#10B981', icon: CheckCircle },
          { label: 'Negative Factors', value: '4', change: '-34pp total drag', color: '#EF4444', icon: TrendingDown },
        ].map((c, i) => {
          const Icon = c.icon
          return (
            <div key={i} className="rounded-xl p-3.5" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
              <div className="flex items-center justify-between mb-2">
                <span className="text-[10px] uppercase tracking-wider" style={{ color: '#64748B' }}>{c.label}</span>
                <Icon size={12} style={{ color: c.color }} />
              </div>
              <div className="text-lg font-bold" style={{ color: c.color, fontFamily: 'JetBrains Mono, monospace' }}>{c.value}</div>
              <div className="text-[10px] mt-0.5" style={{ color: '#64748B' }}>{c.change}</div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Feature Importance */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-4">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Global Feature Importance</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Mean |SHAP| across all predictions</p>
          </div>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={featureImportance} layout="vertical" margin={{ left: 0, right: 20 }}>
              <XAxis type="number" tick={{ fill: '#475569', fontSize: 9 }} axisLine={false} tickLine={false} />
              <YAxis type="category" dataKey="feature" tick={{ fill: '#94A3B8', fontSize: 9 }} axisLine={false} tickLine={false} width={110} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="importance" radius={[0, 3, 3, 0]} maxBarSize={14}>
                {featureImportance.map((_, i) => (
                  <Cell key={i} fill={`rgba(59,130,246,${0.4 + (i / featureImportance.length) * 0.6})`} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* SHAP Waterfall */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="mb-4">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>SHAP Waterfall Analysis</h3>
            <p className="text-[11px]" style={{ color: '#64748B' }}>Individual prediction breakdown for APP-084921</p>
          </div>
          <div className="space-y-2">
            {shapValues.map((s, i) => {
              const barWidth = Math.abs(s.value) * 400
              const isNeg = s.type === 'neg'
              const color = s.type === 'base' ? '#64748B' : isNeg ? '#EF4444' : '#10B981'
              return (
                <div key={i} className="flex items-center gap-2">
                  <span className="text-[9px] w-32 text-right truncate" style={{ color: '#94A3B8', fontFamily: 'JetBrains Mono, monospace' }}>
                    {s.feature}
                  </span>
                  <div className="flex-1 h-5 relative flex items-center">
                    {isNeg ? (
                      <div className="h-4 rounded-r-sm ml-auto" style={{ width: `${barWidth}px`, background: `${color}30`, border: `1px solid ${color}60` }}>
                        <div className="h-full rounded-r-sm" style={{ width: '100%', background: color, opacity: 0.7 }} />
                      </div>
                    ) : s.type === 'base' ? (
                      <div className="h-4 w-16 rounded-sm" style={{ background: `${color}20`, border: `1px solid ${color}40` }} />
                    ) : (
                      <div className="h-4 rounded-l-sm" style={{ width: `${barWidth}px`, background: `${color}70`, border: `1px solid ${color}60` }} />
                    )}
                  </div>
                  <span className="text-[9px] w-10 text-right font-semibold"
                    style={{ color, fontFamily: 'JetBrains Mono, monospace' }}>
                    {s.value > 0 ? '+' : ''}{s.value.toFixed(2)}
                  </span>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Risk Drivers */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Risk Driver Analysis</h3>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="flex items-center gap-1.5 mb-2">
                <TrendingDown size={12} style={{ color: '#EF4444' }} />
                <span className="text-[11px] font-semibold" style={{ color: '#EF4444' }}>Negative Contributors</span>
              </div>
              {shapValues.filter(s => s.type === 'neg').map((s, i) => (
                <div key={i} className="flex items-center justify-between py-1.5 px-2 rounded mb-1"
                  style={{ background: 'rgba(239,68,68,0.06)', border: '1px solid rgba(239,68,68,0.12)' }}>
                  <span className="text-[10px]" style={{ color: '#94A3B8' }}>{s.feature.replace(/_/g, ' ')}</span>
                  <span className="text-[10px] font-bold" style={{ color: '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>+{s.value.toFixed(2)}</span>
                </div>
              ))}
            </div>
            <div>
              <div className="flex items-center gap-1.5 mb-2">
                <TrendingUp size={12} style={{ color: '#10B981' }} />
                <span className="text-[11px] font-semibold" style={{ color: '#10B981' }}>Positive Contributors</span>
              </div>
              {shapValues.filter(s => s.type === 'pos').map((s, i) => (
                <div key={i} className="flex items-center justify-between py-1.5 px-2 rounded mb-1"
                  style={{ background: 'rgba(16,185,129,0.06)', border: '1px solid rgba(16,185,129,0.12)' }}>
                  <span className="text-[10px]" style={{ color: '#94A3B8' }}>{s.feature.replace(/_/g, ' ')}</span>
                  <span className="text-[10px] font-bold" style={{ color: '#10B981', fontFamily: 'JetBrains Mono, monospace' }}>{s.value.toFixed(2)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Adverse Action */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Adverse Action Generator</h3>
            <button className="text-[11px] px-2.5 py-1 rounded-md"
              style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)', color: '#60A5FA' }}>
              Export PDF
            </button>
          </div>
          <div className="rounded-lg p-3 mb-3" style={{ background: 'rgba(239,68,68,0.06)', border: '1px solid rgba(239,68,68,0.15)' }}>
            <p className="text-[10px] leading-relaxed" style={{ color: '#94A3B8' }}>
              This notice is provided pursuant to the Equal Credit Opportunity Act and the Fair Credit Reporting Act.
              The following factors most significantly affected the credit decision for Application #APP-2024-084921.
            </p>
          </div>
          <div className="space-y-2">
            {adverseReasons.map((r, i) => (
              <div key={i} className="flex items-start gap-3 py-2 px-2 rounded"
                style={{ background: 'rgba(255,255,255,0.03)' }}>
                <span className="text-[9px] px-1.5 py-0.5 rounded mt-0.5 flex-shrink-0"
                  style={{ background: 'rgba(239,68,68,0.12)', color: '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>
                  {r.code}
                </span>
                <span className="text-[11px] flex-1" style={{ color: '#CBD5E1' }}>{r.reason}</span>
                <span className="text-[9px] px-1.5 py-0.5 rounded flex-shrink-0"
                  style={{
                    background: r.weight === 'High' ? 'rgba(239,68,68,0.1)' : 'rgba(245,158,11,0.1)',
                    color: r.weight === 'High' ? '#EF4444' : '#F59E0B',
                  }}>
                  {r.weight}
                </span>
              </div>
            ))}
          </div>
          <div className="mt-3 pt-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <p className="text-[9px]" style={{ color: '#475569' }}>
              ECOA/FCRA Compliant · Generated by CreditIQ v2.4 · {new Date().toLocaleDateString()} · Auto-logged to audit trail
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
