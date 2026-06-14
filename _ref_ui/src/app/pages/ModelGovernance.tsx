import { CheckCircle, Clock, AlertTriangle, FileText, Shield, Users, ChevronRight } from 'lucide-react'

const models = [
  { id: 'XGB-2.4.1', name: 'XGBoost Credit Scorer', version: '2.4.1', status: 'production', owner: 'Risk Analytics', validated: true, lastReview: 'Sep 2024', nextReview: 'Mar 2025', auc: 0.847, tier: 'High' },
  { id: 'LGB-3.1.0', name: 'LightGBM Challenger', version: '3.1.0', status: 'testing', owner: 'ML Engineering', validated: false, lastReview: 'Nov 2024', nextReview: 'Jan 2025', auc: 0.871, tier: 'High' },
  { id: 'LR-1.8.2', name: 'Logistic Reg Scorecard', version: '1.8.2', status: 'staging', owner: 'Risk Analytics', validated: true, lastReview: 'Oct 2024', nextReview: 'Apr 2025', auc: 0.792, tier: 'Medium' },
  { id: 'RF-4.2.0', name: 'Random Forest Ensemble', version: '4.2.0', status: 'retired', owner: 'Data Science', validated: true, lastReview: 'Jun 2024', nextReview: '—', auc: 0.831, tier: 'High' },
  { id: 'NN-1.0.1', name: 'Neural Net Early Warning', version: '1.0.1', status: 'development', owner: 'ML Engineering', validated: false, lastReview: '—', nextReview: 'Feb 2025', auc: null, tier: 'Low' },
]

const workflows = [
  { id: 'WF-001', name: 'LightGBM v3.1.0 Validation', stage: 'Bias & Fairness Audit', progress: 75, assignee: 'Dr. Priya S.', due: 'Dec 28', status: 'in-progress' },
  { id: 'WF-002', name: 'Q4 Model Risk Assessment', stage: 'CRO Review', progress: 90, assignee: 'James L.', due: 'Dec 31', status: 'in-progress' },
  { id: 'WF-003', name: 'Basel III SR 11-7 Audit', stage: 'Documentation', progress: 40, assignee: 'Compliance Team', due: 'Jan 15', status: 'pending' },
  { id: 'WF-004', name: 'NN v1.0.1 Initial Review', stage: 'Design Review', progress: 20, assignee: 'ML Engineering', due: 'Feb 10', status: 'pending' },
]

const baselCompliance = [
  { requirement: 'Model inventory maintained', status: 'compliant', evidence: 'MR-Registry-2024' },
  { requirement: 'Annual validation performed', status: 'compliant', evidence: 'VAL-2024-Q3' },
  { requirement: 'Board approved risk appetite', status: 'compliant', evidence: 'BOD-2024-09' },
  { requirement: 'Independent validation function', status: 'compliant', evidence: 'IVF-Charter-2023' },
  { requirement: 'Ongoing monitoring in place', status: 'compliant', evidence: 'MON-Framework-v4' },
  { requirement: 'Challenger model testing', status: 'partial', evidence: 'CHG-2024-LGB' },
  { requirement: 'Concentration risk limits', status: 'partial', evidence: 'CRL-Review-Pending' },
]

const statusColors: Record<string, string> = {
  production: '#10B981',
  testing: '#3B82F6',
  staging: '#F59E0B',
  retired: '#64748B',
  development: '#8B5CF6',
}

export default function ModelGovernance() {
  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Model Governance Center
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Enterprise governance · SR 11-7 / SS 1/23 Compliant</p>
        </div>
        <button className="px-4 h-8 rounded-lg text-xs font-semibold"
          style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.25)', color: '#60A5FA' }}>
          + Register Model
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 xl:grid-cols-5 gap-3">
        {[
          { label: 'Total Models', val: '5', icon: FileText, color: '#3B82F6' },
          { label: 'In Production', val: '1', icon: CheckCircle, color: '#10B981' },
          { label: 'Pending Validation', val: '2', icon: Clock, color: '#F59E0B' },
          { label: 'Basel Compliant', val: '5/7', icon: Shield, color: '#10B981' },
          { label: 'Open Workflows', val: '4', icon: Users, color: '#8B5CF6' },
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

      {/* Model Inventory */}
      <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Model Inventory</h3>
          <div className="flex items-center gap-1.5 text-[11px]" style={{ color: '#64748B' }}>
            <Shield size={11} />
            SR 11-7 Registry
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.07)' }}>
                {['Model ID', 'Name', 'Version', 'Status', 'Owner', 'AUC', 'Tier', 'Last Review', 'Next Review', 'Validated', ''].map(h => (
                  <th key={h} className="text-left py-2 px-2 text-[9px] uppercase tracking-wider font-semibold" style={{ color: '#475569' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {models.map((m, i) => (
                <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'rgba(255,255,255,0.02)')}
                  onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                  <td className="py-2.5 px-2 text-[10px] font-semibold" style={{ color: '#3B82F6', fontFamily: 'JetBrains Mono, monospace' }}>{m.id}</td>
                  <td className="py-2.5 px-2 text-xs" style={{ color: '#F1F5F9' }}>{m.name}</td>
                  <td className="py-2.5 px-2 text-[10px]" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>v{m.version}</td>
                  <td className="py-2.5 px-2">
                    <div className="flex items-center gap-1.5">
                      <div className="w-1.5 h-1.5 rounded-full" style={{ background: statusColors[m.status], boxShadow: m.status === 'production' ? `0 0 5px ${statusColors[m.status]}` : 'none' }} />
                      <span className="text-[10px] capitalize" style={{ color: statusColors[m.status] }}>{m.status}</span>
                    </div>
                  </td>
                  <td className="py-2.5 px-2 text-[10px]" style={{ color: '#94A3B8' }}>{m.owner}</td>
                  <td className="py-2.5 px-2 text-[10px] font-semibold" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{m.auc ?? '—'}</td>
                  <td className="py-2.5 px-2">
                    <span className="text-[9px] px-1.5 py-0.5 rounded" style={{
                      background: m.tier === 'High' ? 'rgba(239,68,68,0.1)' : m.tier === 'Medium' ? 'rgba(245,158,11,0.1)' : 'rgba(100,116,139,0.1)',
                      color: m.tier === 'High' ? '#EF4444' : m.tier === 'Medium' ? '#F59E0B' : '#64748B',
                    }}>{m.tier}</span>
                  </td>
                  <td className="py-2.5 px-2 text-[10px]" style={{ color: '#64748B' }}>{m.lastReview}</td>
                  <td className="py-2.5 px-2 text-[10px]" style={{ color: '#64748B' }}>{m.nextReview}</td>
                  <td className="py-2.5 px-2">
                    {m.validated ? (
                      <CheckCircle size={12} style={{ color: '#10B981' }} />
                    ) : (
                      <Clock size={12} style={{ color: '#F59E0B' }} />
                    )}
                  </td>
                  <td className="py-2.5 px-2">
                    <ChevronRight size={12} style={{ color: '#334155' }} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Workflows + Basel */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Workflows */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Approval Workflows</h3>
          <div className="space-y-3">
            {workflows.map((wf, i) => (
              <div key={i} className="rounded-lg p-3" style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.06)' }}>
                <div className="flex items-center justify-between mb-1.5">
                  <div>
                    <span className="text-[9px] font-semibold" style={{ color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>{wf.id}</span>
                    <div className="text-xs font-medium" style={{ color: '#F1F5F9' }}>{wf.name}</div>
                  </div>
                  <span className="text-[9px] px-1.5 py-0.5 rounded" style={{
                    background: wf.status === 'in-progress' ? 'rgba(59,130,246,0.1)' : 'rgba(100,116,139,0.1)',
                    color: wf.status === 'in-progress' ? '#3B82F6' : '#64748B',
                  }}>
                    {wf.status}
                  </span>
                </div>
                <div className="text-[10px] mb-2" style={{ color: '#64748B' }}>
                  Stage: <span style={{ color: '#94A3B8' }}>{wf.stage}</span> · Assignee: <span style={{ color: '#94A3B8' }}>{wf.assignee}</span> · Due: <span style={{ color: wf.due < 'Jan' ? '#EF4444' : '#F59E0B' }}>{wf.due}</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full transition-all" style={{ width: `${wf.progress}%`, background: 'linear-gradient(90deg, #3B82F6, #10B981)' }} />
                  </div>
                  <span className="text-[9px] font-semibold" style={{ color: '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>{wf.progress}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Basel */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Basel Compliance Tracking</h3>
          <div className="space-y-2">
            {baselCompliance.map((c, i) => {
              const isCompliant = c.status === 'compliant'
              const color = isCompliant ? '#10B981' : '#F59E0B'
              return (
                <div key={i} className="flex items-start gap-3 px-3 py-2.5 rounded-lg"
                  style={{ background: `${color}06`, border: `1px solid ${color}18` }}>
                  {isCompliant ? (
                    <CheckCircle size={12} style={{ color, flexShrink: 0, marginTop: 1 }} />
                  ) : (
                    <AlertTriangle size={12} style={{ color, flexShrink: 0, marginTop: 1 }} />
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="text-[11px]" style={{ color: '#CBD5E1' }}>{c.requirement}</p>
                    <p className="text-[9px] mt-0.5" style={{ color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>Evidence: {c.evidence}</p>
                  </div>
                  <span className="text-[9px] px-1.5 py-0.5 rounded capitalize flex-shrink-0"
                    style={{ background: `${color}12`, color }}>
                    {c.status}
                  </span>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
