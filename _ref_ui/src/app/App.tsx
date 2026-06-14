import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Sidebar } from './components/Sidebar'
import { TopNav } from './components/TopNav'
import { CommandPalette } from './components/CommandPalette'
import { AICopilot } from './components/AICopilot'
import ExecutiveCommandCenter from './pages/ExecutiveCommandCenter'
import CreditDecisionEngine from './pages/CreditDecisionEngine'
import ApplicantIntelligence from './pages/ApplicantIntelligence'
import ExplainableAI from './pages/ExplainableAI'
import PortfolioAnalytics from './pages/PortfolioAnalytics'
import MonitoringCenter from './pages/MonitoringCenter'
import ChampionChallenger from './pages/ChampionChallenger'
import ModelGovernance from './pages/ModelGovernance'
import AuditCompliance from './pages/AuditCompliance'

export type PageId =
  | 'executive' | 'credit-decision' | 'applicant' | 'portfolio'
  | 'explainable-ai' | 'monitoring' | 'champion-challenger'
  | 'governance' | 'audit' | 'reports' | 'settings'

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="p-6 flex items-center justify-center h-64">
      <div className="text-center">
        <div className="text-lg font-semibold mb-2" style={{ color: '#F1F5F9' }}>{title}</div>
        <div className="text-sm" style={{ color: '#475569' }}>Coming soon</div>
      </div>
    </div>
  )
}

export default function App() {
  const [activePage, setActivePage] = useState<PageId>('executive')
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [commandOpen, setCommandOpen] = useState(false)
  const [copilotOpen, setCopilotOpen] = useState(false)

  useEffect(() => {
    document.documentElement.classList.add('dark')
    document.documentElement.style.colorScheme = 'dark'
    document.body.style.background = '#0B1220'
  }, [])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        setCommandOpen(prev => !prev)
      }
      if (e.key === 'Escape') {
        setCommandOpen(false)
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  const renderPage = () => {
    switch (activePage) {
      case 'executive': return <ExecutiveCommandCenter />
      case 'credit-decision': return <CreditDecisionEngine />
      case 'applicant': return <ApplicantIntelligence />
      case 'portfolio': return <PortfolioAnalytics />
      case 'explainable-ai': return <ExplainableAI />
      case 'monitoring': return <MonitoringCenter />
      case 'champion-challenger': return <ChampionChallenger />
      case 'governance': return <ModelGovernance />
      case 'audit': return <AuditCompliance />
      case 'reports': return <PlaceholderPage title="Reports" />
      case 'settings': return <PlaceholderPage title="Settings" />
      default: return <ExecutiveCommandCenter />
    }
  }

  return (
    <div
      className="flex h-screen overflow-hidden"
      style={{ background: '#0B1220', color: '#F1F5F9', fontFamily: "'Inter', sans-serif" }}
    >
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        collapsed={sidebarCollapsed}
        setCollapsed={setSidebarCollapsed}
      />

      <div className="flex flex-col flex-1 min-w-0 overflow-hidden">
        <TopNav
          onCommandOpen={() => setCommandOpen(true)}
          onCopilotOpen={() => setCopilotOpen(prev => !prev)}
          copilotOpen={copilotOpen}
        />
        <main
          className="flex-1 overflow-y-auto"
          style={{ background: '#0B1220', scrollbarWidth: 'none' }}
        >
          <AnimatePresence mode="wait">
            <motion.div
              key={activePage}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.22, ease: 'easeOut' }}
            >
              {renderPage()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      <AnimatePresence>
        {commandOpen && (
          <CommandPalette
            key="cmd"
            onClose={() => setCommandOpen(false)}
            setActivePage={(page) => {
              setActivePage(page)
              setCommandOpen(false)
            }}
          />
        )}
      </AnimatePresence>

      <AnimatePresence>
        {copilotOpen && (
          <AICopilot key="copilot" onClose={() => setCopilotOpen(false)} />
        )}
      </AnimatePresence>
    </div>
  )
}
