import { useState, useEffect, useRef } from 'react'
import { motion } from 'motion/react'
import { Search, LayoutDashboard, Cpu, Users, BarChart3, Brain, Activity, GitCompare, Shield, FileCheck, ArrowRight } from 'lucide-react'

type PageId = 'executive' | 'credit-decision' | 'applicant' | 'portfolio' | 'explainable-ai' | 'monitoring' | 'champion-challenger' | 'governance' | 'audit' | 'reports' | 'settings'

interface CommandPaletteProps {
  onClose: () => void
  setActivePage: (page: PageId) => void
}

const commands = [
  { id: 'executive', label: 'Executive Command Center', desc: 'Portfolio overview & KPIs', icon: LayoutDashboard, group: 'Pages' },
  { id: 'credit-decision', label: 'Credit Decision Engine', desc: 'Real-time underwriting workspace', icon: Cpu, group: 'Pages' },
  { id: 'applicant', label: 'Applicant Intelligence', desc: 'Customer risk profile analysis', icon: Users, group: 'Pages' },
  { id: 'portfolio', label: 'Portfolio Analytics', desc: 'Exposure, loss & concentration', icon: BarChart3, group: 'Pages' },
  { id: 'explainable-ai', label: 'Explainable AI Center', desc: 'SHAP values & feature importance', icon: Brain, group: 'Pages' },
  { id: 'monitoring', label: 'Monitoring Center', desc: 'PSI/CSI & drift detection', icon: Activity, group: 'Pages' },
  { id: 'champion-challenger', label: 'Champion-Challenger Lab', desc: 'Model comparison & deployment', icon: GitCompare, group: 'Pages' },
  { id: 'governance', label: 'Model Governance', desc: 'Approval workflows & inventory', icon: Shield, group: 'Pages' },
  { id: 'audit', label: 'Audit & Compliance', desc: 'Logs, decisions & regulatory', icon: FileCheck, group: 'Pages' },
]

export function CommandPalette({ onClose, setActivePage }: CommandPaletteProps) {
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => { inputRef.current?.focus() }, [])

  const filtered = commands.filter(c =>
    c.label.toLowerCase().includes(query.toLowerCase()) ||
    c.desc.toLowerCase().includes(query.toLowerCase())
  )

  useEffect(() => { setSelected(0) }, [query])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); setSelected(s => Math.min(s + 1, filtered.length - 1)) }
      if (e.key === 'ArrowUp') { e.preventDefault(); setSelected(s => Math.max(s - 1, 0)) }
      if (e.key === 'Enter' && filtered[selected]) {
        setActivePage(filtered[selected].id as PageId)
        onClose()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [filtered, selected, setActivePage, onClose])

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-24" style={{ background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(4px)' }}
      onClick={e => { if (e.target === e.currentTarget) onClose() }}>
      <motion.div
        initial={{ opacity: 0, scale: 0.96, y: -10 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.96, y: -10 }}
        transition={{ duration: 0.15 }}
        className="w-full max-w-lg rounded-xl overflow-hidden"
        style={{ background: '#111827', border: '1px solid rgba(255,255,255,0.12)', boxShadow: '0 30px 80px rgba(0,0,0,0.6)' }}
      >
        {/* Search input */}
        <div className="flex items-center gap-3 px-4 py-3.5" style={{ borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
          <Search size={15} style={{ color: '#64748B' }} />
          <input
            ref={inputRef}
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search pages, actions, models..."
            className="flex-1 bg-transparent text-sm outline-none"
            style={{ color: '#F1F5F9' }}
          />
          <kbd className="text-[10px] px-1.5 py-0.5 rounded" style={{ background: 'rgba(255,255,255,0.06)', color: '#475569', fontFamily: 'JetBrains Mono, monospace' }}>ESC</kbd>
        </div>

        {/* Results */}
        <div className="max-h-80 overflow-y-auto py-2">
          {filtered.length === 0 ? (
            <div className="px-4 py-8 text-center text-sm" style={{ color: '#475569' }}>No results found</div>
          ) : (
            filtered.map((cmd, i) => {
              const Icon = cmd.icon
              return (
                <button
                  key={cmd.id}
                  onClick={() => { setActivePage(cmd.id as PageId); onClose() }}
                  className="w-full flex items-center gap-3 px-4 py-2.5 transition-colors"
                  style={{ background: i === selected ? 'rgba(59,130,246,0.1)' : 'transparent' }}
                  onMouseEnter={() => setSelected(i)}
                >
                  <div className="w-7 h-7 rounded-md flex items-center justify-center flex-shrink-0"
                    style={{ background: i === selected ? 'rgba(59,130,246,0.15)' : 'rgba(255,255,255,0.04)' }}>
                    <Icon size={13} style={{ color: i === selected ? '#60A5FA' : '#64748B' }} />
                  </div>
                  <div className="flex-1 text-left">
                    <div className="text-xs font-medium" style={{ color: i === selected ? '#F1F5F9' : '#CBD5E1' }}>{cmd.label}</div>
                    <div className="text-[10px]" style={{ color: '#475569' }}>{cmd.desc}</div>
                  </div>
                  {i === selected && <ArrowRight size={12} style={{ color: '#3B82F6' }} />}
                </button>
              )
            })
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center gap-4 px-4 py-2.5" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
          {[['↑↓', 'navigate'], ['↵', 'select'], ['esc', 'close']].map(([key, label]) => (
            <div key={key} className="flex items-center gap-1.5">
              <kbd className="text-[9px] px-1.5 py-0.5 rounded" style={{ background: 'rgba(255,255,255,0.06)', color: '#94A3B8', fontFamily: 'JetBrains Mono, monospace' }}>{key}</kbd>
              <span className="text-[10px]" style={{ color: '#475569' }}>{label}</span>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
