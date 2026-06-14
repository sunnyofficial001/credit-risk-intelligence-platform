import { useState } from 'react'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from 'recharts'
import { Trophy, Zap, TrendingUp, TrendingDown, CheckCircle, Clock, ArrowRight } from 'lucide-react'

const metrics = [
  { name: 'AUC ROC', champion: 0.847, challenger: 0.871, better: 'challenger', higherBetter: true },
  { name: 'KS Statistic', champion: 52.3, challenger: 56.8, better: 'challenger', higherBetter: true },
  { name: 'Gini', champion: 0.694, challenger: 0.742, better: 'challenger', higherBetter: true },
  { name: 'Precision', champion: 0.783, challenger: 0.801, better: 'challenger', higherBetter: true },
  { name: 'Recall', champion: 0.712, challenger: 0.698, better: 'champion', higherBetter: true },
  { name: 'F1 Score', champion: 0.746, challenger: 0.748, better: 'challenger', higherBetter: true },
  { name: 'Latency p50', champion: 12, challenger: 18, better: 'champion', higherBetter: false, unit: 'ms' },
  { name: 'Stability', champion: 0.91, challenger: 0.87, better: 'champion', higherBetter: true },
]

const radarData = [
  { metric: 'AUC', champion: 84.7, challenger: 87.1 },
  { metric: 'KS', champion: 52.3, challenger: 56.8 },
  { metric: 'Gini', champion: 69.4, challenger: 74.2 },
  { metric: 'Precision', champion: 78.3, challenger: 80.1 },
  { metric: 'F1', champion: 74.6, challenger: 74.8 },
  { metric: 'Stability', champion: 91, challenger: 87 },
]

const trafficSplit = [
  { week: 'W1', champion: 90, challenger: 10 },
  { week: 'W2', champion: 80, challenger: 20 },
  { week: 'W3', champion: 70, challenger: 30 },
  { week: 'W4', champion: 60, challenger: 40 },
  { week: 'W5', champion: 50, challenger: 50 },
  { week: 'W6', champion: 40, challenger: 60 },
]

const readinessChecks = [
  { check: 'Statistical significance (p<0.05)', status: 'pass' },
  { check: 'Minimum sample size (n=50,000)', status: 'pass' },
  { check: 'AUC improvement >2%', status: 'pass' },
  { check: 'Latency within SLA (<50ms)', status: 'pass' },
  { check: 'No regulatory adverse impact', status: 'pass' },
  { check: 'Bias/fairness audit complete', status: 'pending' },
  { check: 'Stress test scenarios passed', status: 'pending' },
  { check: 'CRO sign-off received', status: 'pending' },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload) return null
  return (
    <div className="rounded-lg px-3 py-2" style={{ background: '#1E293B', border: '1px solid rgba(255,255,255,0.1)' }}>
      <p className="text-[10px] mb-1" style={{ color: '#64748B' }}>{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} className="text-xs" style={{ color: p.color }}>{p.name}: {p.value}%</p>
      ))}
    </div>
  )
}

export default function ChampionChallenger() {
  const [deployReady, setDeployReady] = useState(false)

  return (
    <div className="p-6 space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold" style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", fontSize: 20 }}>
            Champion-Challenger Lab
          </h1>
          <p className="text-xs mt-0.5" style={{ color: '#64748B' }}>Model comparison & deployment decision · A/B Test Week 6</p>
        </div>
        <button
          onClick={() => setDeployReady(!deployReady)}
          className="px-4 h-8 rounded-lg text-xs font-semibold transition-all"
          style={{
            background: deployReady ? '#10B981' : 'rgba(59,130,246,0.1)',
            border: `1px solid ${deployReady ? '#10B981' : 'rgba(59,130,246,0.25)'}`,
            color: deployReady ? '#fff' : '#60A5FA',
          }}>
          {deployReady ? '✓ Promote Challenger' : 'Initiate Promotion'}
        </button>
      </div>

      {/* Model cards */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        {/* Champion */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '2px solid rgba(59,130,246,0.3)' }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ background: 'rgba(59,130,246,0.15)' }}>
              <Trophy size={16} style={{ color: '#3B82F6' }} />
            </div>
            <div>
              <div className="text-sm font-bold" style={{ color: '#3B82F6' }}>CHAMPION MODEL</div>
              <div className="text-[10px]" style={{ color: '#64748B' }}>XGBoost v2.4.1 · Production since Sep 2024</div>
            </div>
            <div className="ml-auto px-2.5 py-1 rounded text-[10px] font-semibold"
              style={{ background: 'rgba(59,130,246,0.12)', color: '#3B82F6' }}>
              60% Traffic
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {[
              { label: 'AUC ROC', val: '0.847' },
              { label: 'KS Stat', val: '52.3' },
              { label: 'Gini', val: '0.694' },
              { label: 'Latency p50', val: '12ms' },
            ].map((m, i) => (
              <div key={i} className="rounded-lg p-2.5" style={{ background: 'rgba(59,130,246,0.06)' }}>
                <div className="text-[9px] uppercase" style={{ color: '#475569' }}>{m.label}</div>
                <div className="text-sm font-bold mt-0.5" style={{ color: '#F1F5F9', fontFamily: 'JetBrains Mono, monospace' }}>{m.val}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Challenger */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '2px solid rgba(16,185,129,0.3)' }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ background: 'rgba(16,185,129,0.15)' }}>
              <Zap size={16} style={{ color: '#10B981' }} />
            </div>
            <div>
              <div className="text-sm font-bold" style={{ color: '#10B981' }}>CHALLENGER MODEL</div>
              <div className="text-[10px]" style={{ color: '#64748B' }}>LightGBM v3.1.0 · Test since Nov 2024</div>
            </div>
            <div className="ml-auto px-2.5 py-1 rounded text-[10px] font-semibold"
              style={{ background: 'rgba(16,185,129,0.12)', color: '#10B981' }}>
              40% Traffic
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {[
              { label: 'AUC ROC', val: '0.871', better: true },
              { label: 'KS Stat', val: '56.8', better: true },
              { label: 'Gini', val: '0.742', better: true },
              { label: 'Latency p50', val: '18ms', better: false },
            ].map((m, i) => (
              <div key={i} className="rounded-lg p-2.5" style={{ background: m.better ? 'rgba(16,185,129,0.06)' : 'rgba(239,68,68,0.06)' }}>
                <div className="text-[9px] uppercase flex items-center gap-1" style={{ color: '#475569' }}>
                  {m.label}
                  {m.better ? <TrendingUp size={9} style={{ color: '#10B981' }} /> : <TrendingDown size={9} style={{ color: '#EF4444' }} />}
                </div>
                <div className="text-sm font-bold mt-0.5" style={{ color: m.better ? '#10B981' : '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>{m.val}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Metrics comparison + Radar */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Full metrics table */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Performance Metrics Comparison</h3>
          <table className="w-full">
            <thead>
              <tr>
                {['Metric', 'Champion', 'Challenger', 'Δ', 'Winner'].map(h => (
                  <th key={h} className="text-left py-1.5 px-2 text-[9px] uppercase tracking-wider" style={{ color: '#475569' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {metrics.map((m, i) => {
                const delta = m.challenger - m.champion
                const challengerBetter = m.higherBetter ? delta > 0 : delta < 0
                const winner = challengerBetter ? 'challenger' : 'champion'
                return (
                  <tr key={i} style={{ borderTop: '1px solid rgba(255,255,255,0.04)' }}>
                    <td className="py-2 px-2 text-xs" style={{ color: '#CBD5E1', fontFamily: 'JetBrains Mono, monospace' }}>{m.name}</td>
                    <td className="py-2 px-2 text-xs" style={{ color: winner === 'champion' ? '#3B82F6' : '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>
                      {m.champion}{m.unit || ''}
                    </td>
                    <td className="py-2 px-2 text-xs" style={{ color: winner === 'challenger' ? '#10B981' : '#64748B', fontFamily: 'JetBrains Mono, monospace' }}>
                      {m.challenger}{m.unit || ''}
                    </td>
                    <td className="py-2 px-2 text-xs" style={{ color: challengerBetter ? '#10B981' : '#EF4444', fontFamily: 'JetBrains Mono, monospace' }}>
                      {delta > 0 ? '+' : ''}{delta.toFixed(delta > 1 ? 1 : 3)}
                    </td>
                    <td className="py-2 px-2">
                      <span className="text-[9px] px-1.5 py-0.5 rounded capitalize"
                        style={{
                          background: winner === 'challenger' ? 'rgba(16,185,129,0.12)' : 'rgba(59,130,246,0.12)',
                          color: winner === 'challenger' ? '#10B981' : '#3B82F6',
                        }}>
                        {winner}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        {/* Radar */}
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-1" style={{ color: '#F1F5F9' }}>Performance Radar</h3>
          <p className="text-[11px] mb-2" style={{ color: '#64748B' }}>Normalized metric comparison</p>
          <ResponsiveContainer width="100%" height={240}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="rgba(255,255,255,0.08)" />
              <PolarAngleAxis dataKey="metric" tick={{ fill: '#64748B', fontSize: 10 }} />
              <Radar name="Champion" dataKey="champion" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.15} strokeWidth={2} />
              <Radar name="Challenger" dataKey="challenger" stroke="#10B981" fill="#10B981" fillOpacity={0.15} strokeWidth={2} />
              <Tooltip content={<CustomTooltip />} />
            </RadarChart>
          </ResponsiveContainer>
          <div className="flex items-center justify-center gap-6 text-[10px]">
            <div className="flex items-center gap-1.5"><div className="w-3 h-0.5" style={{ background: '#3B82F6' }} /><span style={{ color: '#64748B' }}>Champion</span></div>
            <div className="flex items-center gap-1.5"><div className="w-3 h-0.5" style={{ background: '#10B981' }} /><span style={{ color: '#64748B' }}>Challenger</span></div>
          </div>
        </div>
      </div>

      {/* Traffic split + Readiness */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: '#F1F5F9' }}>Traffic Split History</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={trafficSplit} barSize={28}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
              <XAxis dataKey="week" tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#475569', fontSize: 10 }} axisLine={false} tickLine={false} unit="%" />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="champion" fill="#3B82F6" stackId="a" radius={[0, 0, 0, 0]} name="champion" />
              <Bar dataKey="challenger" fill="#10B981" stackId="a" radius={[3, 3, 0, 0]} name="challenger" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl p-4" style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.07)' }}>
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold" style={{ color: '#F1F5F9' }}>Deployment Readiness</h3>
            <span className="text-[10px] px-2 py-0.5 rounded" style={{ background: 'rgba(245,158,11,0.1)', color: '#F59E0B' }}>
              5/8 Complete
            </span>
          </div>
          <div className="space-y-2">
            {readinessChecks.map((c, i) => {
              const isPassed = c.status === 'pass'
              return (
                <div key={i} className="flex items-center gap-2.5 px-2 py-1.5 rounded"
                  style={{ background: 'rgba(255,255,255,0.02)' }}>
                  {isPassed ? (
                    <CheckCircle size={12} style={{ color: '#10B981', flexShrink: 0 }} />
                  ) : (
                    <Clock size={12} style={{ color: '#F59E0B', flexShrink: 0 }} />
                  )}
                  <span className="text-[11px]" style={{ color: isPassed ? '#94A3B8' : '#CBD5E1' }}>{c.check}</span>
                  {!isPassed && (
                    <span className="ml-auto text-[9px] px-1.5 py-0.5 rounded" style={{ background: 'rgba(245,158,11,0.1)', color: '#F59E0B' }}>
                      Pending
                    </span>
                  )}
                </div>
              )
            })}
          </div>
          <div className="mt-3 pt-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="h-2 rounded-full" style={{ background: 'rgba(255,255,255,0.06)' }}>
              <div className="h-full rounded-full" style={{ width: '62.5%', background: 'linear-gradient(90deg, #10B981, #3B82F6)' }} />
            </div>
            <div className="flex justify-between mt-1">
              <span className="text-[9px]" style={{ color: '#64748B' }}>Readiness Score</span>
              <span className="text-[9px] font-semibold" style={{ color: '#10B981', fontFamily: 'JetBrains Mono, monospace' }}>62.5%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
