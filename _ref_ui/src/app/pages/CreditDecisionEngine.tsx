import { useState } from 'react'
import { CheckCircle, XCircle, Clock, ChevronRight, Info, TrendingUp, TrendingDown } from 'lucide-react'

function RiskGauge({ score }: { score: number }) {
  const pct = Math.min(Math.max(score, 0), 100)
  const angle = -135 + (pct / 100) * 270
  const cx = 120, cy = 110, r = 80
  const toRad = (deg: number) => (deg * Math.PI) / 180
  const arcPath = (startDeg: number, endDeg: number, radius: number) => {
    const x1 = cx + radius * Math.cos(toRad(startDeg))
    const y1 = cy + radius * Math.sin(toRad(startDeg))
    const x2 = cx + radius * Math.cos(toRad(endDeg))
    const y2 = cy + radius * Math.sin(toRad(endDeg))
    const large = endDeg - startDeg > 180 ? 1 : 0
    return `M ${x1} ${y1} A ${radius} ${radius} 0 ${large} 1 ${x2} ${y2}`
  }

  const needleX = cx + (r - 10) * Math.cos(toRad(angle))
  const needleY = cy + (r - 10) * Math.sin(toRad(angle))

  const riskColor = pct > 75 ? '#EF4444' : pct > 50 ? '#F59E0B' : pct > 25 ? '#3B82F6' : '#10B981'
  const riskLabel = pct > 75 ? 'HIGH RISK' : pct > 50 ? 'MEDIUM-HIGH' : pct > 25 ? 'MEDIUM' : 'LOW RISK'

  return (
    <div className="flex flex-col items-center">
      <svg width={240} height={160} viewBox="0 0 240 160">
        {/* Background arc segments */}
        <path d={arcPath(-135, -67.5, r)} stroke="#10B981" strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.3} />
        <path d={arcPath(-67.5, 0, r)} stroke="#3B82F6" strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.3} />
        <path d={arcPath(0, 67.5, r)} stroke="#F59E0B" strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.3} />
        <path d={arcPath(67.5, 135, r)} stroke="#EF4444" strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.3} />
        {/* Active arc */}
        <path d={arcPath(-135, angle, r)} stroke={riskColor} strokeWidth={12} fill="none" strokeLinecap="round" />
        {/* Center display */}
        <circle cx={cx} cy={cy} r={30} fill="rgba(255,255,255,0.05)" stroke="rgba(255,255,255,0.1)" strokeWidth={1} />
        <text x={cx} y={cy - 4} textAnchor="middle" fill="#F1F5F9" fontSize={14} fontWeight={700} fontFamily="JetBrains Mono, monospace">{pct}</text>
        <text x={cx} y={cy + 10} textAnchor="middle" fill="#64748B" fontSize={8} fontFamily="JetBrains Mono, monospace">PD SCORE</text>
        {/* Needle */}
        <line x1={cx} y1={cy} x2={needleX} y2={needleY} stroke={riskColor} strokeWidth={2.5} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={4} fill={riskColor} />
        {/* Labels */}
        <text x={50} y={145} textAnchor="middle" fill="#10B981" fontSize={8} fontFamily="JetBrains Mono, monospace">LOW</text>
        <text x={190} y={145} textAnchor="middle" fill="#EF4444" fontSize={8} fontFamily="JetBrains Mono, monospace">HIGH</text>
      </svg>
      <div className="px-4 py-1.5 rounded-full text-[11px] font-bold tracking-widest"
        style={{ background: `${riskColor}18`, color: riskColor, border: `1px solid ${riskColor}40` }}>
        {riskLabel}
      </div>
    </div>
  )
}

const applicant = {
  name: 'Marcus J. Williams',
  age: 34,
  ssn: '***-**-8821',
  income: 78400,
  employment: 'Software Engineer · 6.2 yrs',
  employer: 'Accenture Federal',
  creditScore: 682,
  pd: 8.4,
  el: 4218,
  fico: 682,
  dti: 38.2,
  utilization: 64,
  derogatory: 1,
  inquiries: 3,
  openAccounts: 7,
  totalDebt: 142800,
  loanAmount: 28000,
  loanPurpose: 'Auto Purchase',
  ltvRatio: 88,
  term: 60,
  rate: 8.75,
}

const factors = [
  { label: 'High credit utilization', impact: -12, sign: 'neg' },
  { label: 'Recent hard inquiries (3)', impact: -8, sign: 'neg' },
  { label: 'Derogatory mark (1)', impact: -6, sign: 'neg' },
  { label: 'Stable employment 6+ yrs', impact: +11, sign: 'pos' },
  { label: 'No missed payments (12mo)', impact: +9, sign: 'pos' },
  { label: 'Debt-to-income within range', impact: +4, sign: 'pos' },
]

export default function CreditDecisionEngine() {
  const [decision, setDecision] = useState<'approve' | 'review' | 'reject' | null>(null)
  const [confidence] = useState(74)

  return (
    <div className="p-6 h-full" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between mb-5">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Credit Decision Engine
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Underwriting Workspace · Application #APP-2024-084921</p>
        </div>
        <div className="flex items-center gap-2 text-[11px]" style={{ color: '#64748B' }}>
          <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: '#10B981' }} />
          XGB v2.4.1 · 12ms
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 h-full">
        {/* Left: Applicant Profile */}
        <div className="xl:col-span-3 rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center gap-3 mb-4 pb-4" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm"
              style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', color: '#fff' }}>
              MJ
            </div>
            <div>
              <div className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>{applicant.name}</div>
              <div className="text-[10px]" style={{ color: '#64748B' }}>Age {applicant.age} · SSN {applicant.ssn}</div>
            </div>
          </div>

          <div className="space-y-1">
            {[
              ['Annual Income', `$${applicant.income.toLocaleString()}`, '#10B981'],
              ['Employment', applicant.employment, '#F1F5F9'],
              ['Employer', applicant.employer, '#94A3B8'],
              ['Credit Score', applicant.creditScore, '#F59E0B'],
              ['DTI Ratio', `${applicant.dti}%`, applicant.dti > 43 ? '#EF4444' : '#F59E0B'],
              ['Utilization', `${applicant.utilization}%`, applicant.utilization > 60 ? '#EF4444' : '#F59E0B'],
              ['Open Accounts', applicant.openAccounts, '#94A3B8'],
              ['Total Debt', `$${applicant.totalDebt.toLocaleString()}`, '#94A3B8'],
              ['Derogatory Marks', applicant.derogatory, applicant.derogatory > 0 ? '#EF4444' : '#10B981'],
              ['Hard Inquiries', applicant.inquiries, applicant.inquiries > 2 ? '#F59E0B' : '#10B981'],
            ].map(([label, val, color], i) => (
              <div key={i} className="flex items-center justify-between py-1.5 px-2 rounded"
                onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.03)')}
                onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                <span className="text-[10px]" style={{ color: '#64748B' }}>{label}</span>
                <span className="text-[11px] font-semibold" style={{ color: color as string, fontFamily: 'JetBrains Mono, monospace' }}>{val}</span>
              </div>
            ))}
          </div>

          <div className="mt-4 pt-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="text-[10px] font-semibold uppercase tracking-wider mb-2" style={{ color: '#475569' }}>Loan Details</div>
            {[
              ['Amount', `$${applicant.loanAmount.toLocaleString()}`],
              ['Purpose', applicant.loanPurpose],
              ['Term', `${applicant.term} months`],
              ['Rate (proposed)', `${applicant.rate}%`],
              ['LTV Ratio', `${applicant.ltvRatio}%`],
            ].map(([l, v], i) => (
              <div key={i} className="flex items-center justify-between py-1">
                <span className="text-[10px]" style={{ color: '#64748B' }}>{l}</span>
                <span className="text-[11px] font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{v}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Center: Decision Intelligence */}
        <div className="xl:col-span-6 space-y-4">
          <div className="rounded-xl p-5" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
            <div className="text-center mb-2">
              <div className="text-[10px] font-semibold tracking-widest uppercase" style={{ color: '#475569' }}>Risk Assessment</div>
            </div>
            <RiskGauge score={applicant.pd * 5} />
            <div className="grid grid-cols-4 gap-2 mt-4">
              {[
                { label: 'FICO Score', val: applicant.fico, unit: '', color: '#F59E0B' },
                { label: 'PD Score', val: `${applicant.pd}%`, unit: '', color: '#EF4444' },
                { label: 'Exp. Loss', val: `$${applicant.el.toLocaleString()}`, unit: '', color: '#F59E0B' },
                { label: 'Confidence', val: `${confidence}%`, unit: '', color: '#3B82F6' },
              ].map((m, i) => (
                <div key={i} className="rounded-lg p-2.5 text-center" style={{ background: 'rgba(255,255,255,0.04)' }}>
                  <div className="text-[9px] uppercase tracking-wider mb-1" style={{ color: '#475569' }}>{m.label}</div>
                  <div className="text-sm font-bold" style={{ color: m.color, fontFamily: 'JetBrains Mono, monospace' }}>{m.val}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Risk Factors */}
          <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
            <h3 className="text-xs font-semibold mb-3" style={{ color: '#F1F5F9' }}>Key Risk Factors</h3>
            <div className="space-y-2">
              {factors.map((f, i) => (
                <div key={i} className="flex items-center gap-3">
                  <div className="flex items-center gap-1.5 flex-1">
                    {f.sign === 'pos' ? (
                      <TrendingUp size={11} style={{ color: '#10B981', flexShrink: 0 }} />
                    ) : (
                      <TrendingDown size={11} style={{ color: '#EF4444', flexShrink: 0 }} />
                    )}
                    <span className="text-[11px]" style={{ color: '#94A3B8' }}>{f.label}</span>
                  </div>
                  <div className="w-20 h-1.5 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div
                      className="h-full rounded-full"
                      style={{
                        width: `${Math.abs(f.impact)}%`,
                        background: f.sign === 'pos' ? '#10B981' : '#EF4444',
                        marginLeft: f.sign === 'neg' ? 'auto' : 0,
                      }}
                    />
                  </div>
                  <span className="text-[10px] w-8 text-right font-semibold"
                    style={{ color: f.sign === 'pos' ? '#10B981' : '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>
                    {f.impact > 0 ? '+' : ''}{f.impact}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right: Decision Actions */}
        <div className="xl:col-span-3 rounded-xl p-4 flex flex-col" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="text-xs font-semibold mb-4" style={{ color: '#F1F5F9' }}>Decision Actions</div>

          {/* Recommendation */}
          <div className="rounded-lg p-3 mb-4" style={{ background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.2)' }}>
            <div className="flex items-center gap-2 mb-1">
              <Info size={12} style={{ color: '#F59E0B' }} />
              <span className="text-[11px] font-semibold" style={{ color: '#F59E0B' }}>AI Recommendation</span>
            </div>
            <p className="text-[10px] leading-relaxed" style={{ color: '#94A3B8' }}>
              Manual review suggested. High utilization (64%) and 3 recent inquiries offset stable income. Risk score borderline for standard approval.
            </p>
          </div>

          {/* Confidence bar */}
          <div className="mb-4">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-[10px]" style={{ color: '#64748B' }}>Model Confidence</span>
              <span className="text-[11px] font-semibold" style={{ color: '#3B82F6', fontFamily: 'JetBrains Mono, monospace' }}>{confidence}%</span>
            </div>
            <div className="h-2 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
              <div className="h-full rounded-full" style={{ width: `${confidence}%`, background: 'linear-gradient(90deg, #3B82F6, #60A5FA)' }} />
            </div>
            <p className="text-[9px] mt-1" style={{ color: '#475569' }}>Moderate confidence — human review advised</p>
          </div>

          {/* Action Buttons */}
          <div className="space-y-2.5 flex-1">
            {[
              { action: 'approve', label: 'Approve', icon: CheckCircle, color: '#10B981', bg: 'rgba(16,185,129,0.1)', border: 'rgba(16,185,129,0.25)', desc: 'Standard terms · 8.75% APR' },
              { action: 'review', label: 'Manual Review', icon: Clock, color: '#F59E0B', bg: 'rgba(245,158,11,0.1)', border: 'rgba(245,158,11,0.25)', desc: 'Route to underwriting team' },
              { action: 'reject', label: 'Reject', icon: XCircle, color: '#EF4444', bg: 'rgba(239,68,68,0.1)', border: 'rgba(239,68,68,0.25)', desc: 'Generate adverse action notice' },
            ].map(btn => {
              const Icon = btn.icon
              const isSelected = decision === btn.action
              return (
                <button
                  key={btn.action}
                  onClick={() => setDecision(btn.action as any)}
                  className="w-full rounded-lg px-3 py-2.5 text-left transition-all duration-150"
                  style={{
                    background: isSelected ? btn.bg : 'rgba(255,255,255,0.03)',
                    border: `1px solid ${isSelected ? btn.border : 'rgba(255,255,255,0.08)'}`,
                    transform: isSelected ? 'scale(1.01)' : 'scale(1)',
                  }}
                >
                  <div className="flex items-center gap-2 mb-0.5">
                    <Icon size={13} style={{ color: btn.color }} />
                    <span className="text-xs font-semibold" style={{ color: btn.color }}>{btn.label}</span>
                    {isSelected && <ChevronRight size={11} style={{ color: btn.color, marginLeft: 'auto' }} />}
                  </div>
                  <p className="text-[10px] ml-5" style={{ color: '#64748B' }}>{btn.desc}</p>
                </button>
              )
            })}
          </div>

          {decision && (
            <button
              className="mt-4 w-full py-2.5 rounded-lg text-xs font-semibold transition-all duration-150"
              style={{
                background: decision === 'approve' ? '#10B981' : decision === 'reject' ? '#EF4444' : '#F59E0B',
                color: '#fff',
              }}
              onMouseEnter={e => (e.currentTarget.style.opacity = '0.9')}
              onMouseLeave={e => (e.currentTarget.style.opacity = '1')}
            >
              Confirm & Submit Decision
            </button>
          )}

          {/* Audit trail */}
          <div className="mt-4 pt-3 space-y-1" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="text-[9px] uppercase tracking-wider mb-2" style={{ color: '#475569' }}>Audit Trail</div>
            {[
              ['Model scored', '09:42:17', '#10B981'],
              ['Risk flags reviewed', '09:42:19', '#10B981'],
              ['Awaiting decision', '09:42:20', '#F59E0B'],
            ].map(([ev, t, c], i) => (
              <div key={i} className="flex items-center gap-2">
                <div className="w-1 h-1 rounded-full" style={{ background: c as string }} />
                <span className="text-[10px] flex-1" style={{ color: '#475569' }}>{ev}</span>
                <span className="text-[9px]" style={{ color: '#334155', fontFamily: 'JetBrains Mono, monospace' }}>{t}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
