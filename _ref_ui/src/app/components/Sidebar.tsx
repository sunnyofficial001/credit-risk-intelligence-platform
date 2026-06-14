import { motion, AnimatePresence } from 'motion/react'
import {
  LayoutDashboard, Cpu, Users, BarChart3, Brain, Activity,
  GitCompare, Shield, FileCheck, FileText, Settings, ChevronLeft,
  ChevronRight, Zap, TrendingDown
} from 'lucide-react'

type PageId =
  | 'executive' | 'credit-decision' | 'applicant' | 'portfolio'
  | 'explainable-ai' | 'monitoring' | 'champion-challenger'
  | 'governance' | 'audit' | 'reports' | 'settings'

interface SidebarProps {
  activePage: PageId
  setActivePage: (page: PageId) => void
  collapsed: boolean
  setCollapsed: (v: boolean) => void
}

const navItems: { id: PageId; label: string; icon: React.ElementType; badge?: string }[] = [
  { id: 'executive', label: 'Command Center', icon: LayoutDashboard },
  { id: 'credit-decision', label: 'Credit Decision Engine', icon: Cpu },
  { id: 'applicant', label: 'Applicant Intelligence', icon: Users },
  { id: 'portfolio', label: 'Portfolio Analytics', icon: BarChart3 },
  { id: 'explainable-ai', label: 'Explainable AI', icon: Brain, badge: 'XAI' },
  { id: 'monitoring', label: 'Monitoring Center', icon: Activity, badge: '3' },
  { id: 'champion-challenger', label: 'Champion-Challenger Lab', icon: GitCompare },
  { id: 'governance', label: 'Model Governance', icon: Shield },
  { id: 'audit', label: 'Audit & Compliance', icon: FileCheck },
]

const bottomItems: { id: PageId; label: string; icon: React.ElementType }[] = [
  { id: 'reports', label: 'Reports', icon: FileText },
  { id: 'settings', label: 'Settings', icon: Settings },
]

export function Sidebar({ activePage, setActivePage, collapsed, setCollapsed }: SidebarProps) {
  return (
    <motion.div
      animate={{ width: collapsed ? 64 : 240 }}
      transition={{ duration: 0.25, ease: 'easeInOut' }}
      className="flex flex-col h-full flex-shrink-0 relative z-20"
      style={{
        background: '#0D1626',
        borderRight: '1px solid rgba(255,255,255,0.06)',
      }}
    >
      {/* Logo */}
      <div className="flex items-center px-4 h-14 flex-shrink-0" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-7 h-7 rounded-md flex items-center justify-center flex-shrink-0"
            style={{ background: 'linear-gradient(135deg, #3B82F6, #1D4ED8)' }}>
            <TrendingDown size={14} color="#fff" strokeWidth={2.5} />
          </div>
          <AnimatePresence>
            {!collapsed && (
              <motion.div
                initial={{ opacity: 0, width: 0 }}
                animate={{ opacity: 1, width: 'auto' }}
                exit={{ opacity: 0, width: 0 }}
                transition={{ duration: 0.2 }}
                className="overflow-hidden"
              >
                <span className="text-xs font-semibold tracking-widest uppercase whitespace-nowrap"
                  style={{ color: '#F1F5F9', fontFamily: "'Plus Jakarta Sans', sans-serif", letterSpacing: '0.1em' }}>
                  CreditIQ
                </span>
                <div className="text-[9px] tracking-wider" style={{ color: '#3B82F6', fontFamily: 'JetBrains Mono, monospace' }}>
                  ENTERPRISE
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="ml-auto flex-shrink-0 w-5 h-5 rounded flex items-center justify-center transition-colors"
          style={{ color: '#475569' }}
          onMouseEnter={e => (e.currentTarget.style.color = '#94A3B8')}
          onMouseLeave={e => (e.currentTarget.style.color = '#475569')}
        >
          {collapsed ? <ChevronRight size={12} /> : <ChevronLeft size={12} />}
        </button>
      </div>

      {/* Section label */}
      <AnimatePresence>
        {!collapsed && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="px-4 pt-5 pb-2"
          >
            <span className="text-[10px] font-semibold tracking-widest uppercase" style={{ color: '#475569' }}>
              Navigation
            </span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Nav */}
      <nav className="flex-1 px-2 space-y-0.5 overflow-y-auto py-2" style={{ scrollbarWidth: 'none' }}>
        {navItems.map(item => {
          const Icon = item.icon
          const active = activePage === item.id
          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              className="w-full flex items-center gap-3 px-2 py-2 rounded-md transition-all duration-150 relative group"
              style={{
                background: active ? 'rgba(59,130,246,0.12)' : 'transparent',
                color: active ? '#60A5FA' : '#64748B',
                borderLeft: active ? '2px solid #3B82F6' : '2px solid transparent',
              }}
              onMouseEnter={e => {
                if (!active) {
                  e.currentTarget.style.background = 'rgba(255,255,255,0.04)'
                  e.currentTarget.style.color = '#94A3B8'
                }
              }}
              onMouseLeave={e => {
                if (!active) {
                  e.currentTarget.style.background = 'transparent'
                  e.currentTarget.style.color = '#64748B'
                }
              }}
            >
              <Icon size={15} className="flex-shrink-0" />
              <AnimatePresence>
                {!collapsed && (
                  <motion.span
                    initial={{ opacity: 0, width: 0 }}
                    animate={{ opacity: 1, width: 'auto' }}
                    exit={{ opacity: 0, width: 0 }}
                    transition={{ duration: 0.2 }}
                    className="text-xs whitespace-nowrap overflow-hidden flex-1 text-left"
                    style={{ fontWeight: active ? 600 : 400 }}
                  >
                    {item.label}
                  </motion.span>
                )}
              </AnimatePresence>
              {!collapsed && item.badge && (
                <span className="text-[9px] px-1.5 py-0.5 rounded"
                  style={{
                    background: item.badge === '3' ? 'rgba(239,68,68,0.15)' : 'rgba(59,130,246,0.15)',
                    color: item.badge === '3' ? '#EF4444' : '#60A5FA',
                    fontFamily: 'JetBrains Mono, monospace',
                  }}>
                  {item.badge}
                </span>
              )}
              {collapsed && (
                <div className="absolute left-full ml-2 px-2 py-1 rounded text-xs whitespace-nowrap pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity z-50"
                  style={{ background: '#1E293B', color: '#F1F5F9', border: '1px solid rgba(255,255,255,0.1)' }}>
                  {item.label}
                </div>
              )}
            </button>
          )
        })}
      </nav>

      {/* Bottom */}
      <div className="px-2 pb-4 space-y-0.5" style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: 8 }}>
        {bottomItems.map(item => {
          const Icon = item.icon
          const active = activePage === item.id
          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              className="w-full flex items-center gap-3 px-2 py-2 rounded-md transition-all duration-150"
              style={{
                background: active ? 'rgba(59,130,246,0.12)' : 'transparent',
                color: active ? '#60A5FA' : '#475569',
              }}
              onMouseEnter={e => {
                if (!active) { e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#94A3B8' }
              }}
              onMouseLeave={e => {
                if (!active) { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = '#475569' }
              }}
            >
              <Icon size={15} className="flex-shrink-0" />
              <AnimatePresence>
                {!collapsed && (
                  <motion.span
                    initial={{ opacity: 0, width: 0 }}
                    animate={{ opacity: 1, width: 'auto' }}
                    exit={{ opacity: 0, width: 0 }}
                    className="text-xs whitespace-nowrap overflow-hidden"
                  >
                    {item.label}
                  </motion.span>
                )}
              </AnimatePresence>
            </button>
          )
        })}

        {/* Model status */}
        <AnimatePresence>
          {!collapsed && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="mt-3 mx-1 p-2.5 rounded-md"
              style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.15)' }}
            >
              <div className="flex items-center gap-2 mb-1">
                <div className="w-1.5 h-1.5 rounded-full" style={{ background: '#10B981', boxShadow: '0 0 6px #10B981' }} />
                <span className="text-[10px] font-semibold" style={{ color: '#10B981' }}>PRODUCTION LIVE</span>
              </div>
              <div className="flex items-center gap-1">
                <Zap size={9} style={{ color: '#64748B' }} />
                <span className="text-[10px]" style={{ color: '#64748B' }}>XGB v2.4.1 · 12ms p50</span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  )
}
