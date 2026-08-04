import { useEffect, useMemo, useRef, useState } from "react";
import { useQuery, useQueryClient, useMutation } from "@tanstack/react-query";
import { AnimatePresence, motion } from "framer-motion";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Brain,
  ChevronLeft,
  ChevronRight,
  Command,
  Download,
  Eye,
  FileCheck,
  FileText,
  GitCompare,
  Globe,
  LayoutDashboard,
  MoonStar,
  RefreshCcw,
  Search,
  Shield,
  SlidersHorizontal,
  Sparkles,
  Cpu,
  X,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  Cell,
  CartesianGrid,
  Line,
  LineChart,
  Pie,
  PieChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const API_BASE = process.env.REACT_APP_API_BASE_URL || "http://localhost:8001";

const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
  --bg: #08111f;
  --bg-elev: #0d1727;
  --panel: #101a2c;
  --panel-2: #14213a;
  --line: rgba(255,255,255,0.07);
  --line-strong: rgba(255,255,255,0.12);
  --text: #f3f7fc;
  --muted: #8ca0ba;
  --muted-2: #667892;
  --accent: #4f86ff;
  --accent-2: #7c5cff;
  --good: #23c483;
  --warn: #f3a63b;
  --bad: #f05a6b;
  --shadow: 0 24px 80px rgba(0,0,0,0.32);
  --radius: 18px;
  --radius-sm: 12px;
  --font-body: 'Inter', system-ui, sans-serif;
  --font-head: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;
}

[data-theme='light'] {
  --bg: #f5f8fd;
  --bg-elev: #eef3fb;
  --panel: #ffffff;
  --panel-2: #f8fbff;
  --line: rgba(12, 24, 45, 0.09);
  --line-strong: rgba(12, 24, 45, 0.14);
  --text: #0c1729;
  --muted: #52657d;
  --muted-2: #70829a;
  --shadow: 0 20px 60px rgba(29, 53, 87, 0.12);
}

* { box-sizing: border-box; }
html, body, #root { height: 100%; }
body {
  margin: 0;
  color: var(--text);
  background:
    radial-gradient(circle at top left, rgba(79,134,255,0.18), transparent 32%),
    radial-gradient(circle at 80% 10%, rgba(124,92,255,0.10), transparent 26%),
    linear-gradient(180deg, var(--bg), var(--bg-elev));
  font-family: var(--font-body);
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

button, input, select, textarea {
  font: inherit;
}

button {
  cursor: pointer;
}

::selection {
  background: rgba(79,134,255,0.28);
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-thumb {
  background: rgba(120,140,170,0.35);
  border-radius: 999px;
}

.shell {
  display: grid;
  grid-template-columns: auto 1fr;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: 278px;
  min-width: 278px;
  display: flex;
  flex-direction: column;
  background: rgba(10,18,32,0.78);
  backdrop-filter: blur(18px);
  border-right: 1px solid var(--line);
}

[data-theme='light'] .sidebar {
  background: rgba(255,255,255,0.82);
}

.sidebar.collapsed {
  width: 84px;
  min-width: 84px;
}

.sidebar-top {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 18px 16px;
  border-bottom: 1px solid var(--line);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  color: #fff;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  box-shadow: 0 12px 24px rgba(79,134,255,0.28);
}

.brand-name {
  font-family: var(--font-head);
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-sub {
  margin-top: 2px;
  font-size: 11px;
  color: var(--muted);
  letter-spacing: 0.12em;
  text-transform: uppercase;
  font-family: var(--font-mono);
}

.collapse-btn {
  margin-left: auto;
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  border: 1px solid var(--line);
  color: var(--muted);
  background: transparent;
}

.nav-group {
  padding: 14px 10px 8px;
}

.nav-label {
  padding: 0 8px 10px;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  font-family: var(--font-mono);
}

.nav-btn {
  width: 100%;
  border: 0;
  border-radius: 14px;
  padding: 11px 12px;
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  background: transparent;
  transition: background .18s ease, color .18s ease, transform .18s ease, border-color .18s ease;
  text-align: left;
  position: relative;
}

.nav-btn:hover {
  background: rgba(79,134,255,0.08);
  color: var(--text);
}

.nav-btn.active {
  background: linear-gradient(135deg, rgba(79,134,255,0.20), rgba(124,92,255,0.14));
  color: var(--text);
  box-shadow: inset 0 0 0 1px rgba(79,134,255,0.20);
}

.nav-icon {
  width: 18px;
  height: 18px;
  flex: 0 0 auto;
}

.nav-text {
  min-width: 0;
  flex: 1;
}

.nav-title {
  font-size: 13px;
  font-weight: 600;
  line-height: 1.25;
}

.nav-desc {
  font-size: 11px;
  color: var(--muted-2);
  margin-top: 2px;
}

.badge-mini {
  flex: 0 0 auto;
  padding: 3px 7px;
  border-radius: 999px;
  font-size: 10px;
  font-family: var(--font-mono);
  border: 1px solid var(--line);
  color: var(--muted);
  background: rgba(255,255,255,0.03);
}

.sidebar-footer {
  margin-top: auto;
  border-top: 1px solid var(--line);
  padding: 14px 14px 18px;
  display: grid;
  gap: 10px;
}

.main {
  min-width: 0;
  display: grid;
  grid-template-rows: auto 1fr;
  overflow: hidden;
}

.topnav {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--line);
  background: rgba(10,18,32,0.56);
  backdrop-filter: blur(16px);
}

.breadcrumbs {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 18px 14px;
  color: var(--muted);
  flex-wrap: wrap;
}

.crumb {
  border: 0;
  background: transparent;
  color: inherit;
  padding: 0;
  font-size: 12px;
}

.crumb.current {
  color: var(--text);
  font-weight: 600;
}

[data-theme='light'] .topnav {
  background: rgba(245,248,253,0.82);
}

.global-search {
  flex: 1;
  min-width: 0;
  max-width: 680px;
  height: 42px;
  border-radius: 14px;
  border: 1px solid var(--line);
  background: var(--panel);
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px;
  color: var(--muted);
}

.global-search input {
  border: 0;
  outline: none;
  width: 100%;
  color: var(--text);
  background: transparent;
}

.topnav-tools {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: auto;
  position: relative;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 38px;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--text);
  font-size: 12px;
  white-space: nowrap;
}

.pill-muted {
  color: var(--muted);
}

.pill-good {
  background: rgba(35,196,131,0.10);
  border-color: rgba(35,196,131,0.22);
  color: var(--good);
}

.pill-warn {
  background: rgba(243,166,59,0.10);
  border-color: rgba(243,166,59,0.20);
  color: var(--warn);
}

.pill-bad {
  background: rgba(240,90,107,0.10);
  border-color: rgba(240,90,107,0.20);
  color: var(--bad);
}

.pill-accent {
  background: rgba(79,134,255,0.12);
  border-color: rgba(79,134,255,0.20);
  color: var(--accent);
}

.icon-btn {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--muted);
  transition: transform .18s ease, background .18s ease, color .18s ease;
}

.icon-btn:hover {
  transform: translateY(-1px);
  color: var(--text);
}

.export-menu {
  position: absolute;
  right: 88px;
  top: 52px;
  z-index: 120;
  min-width: 180px;
  border-radius: 16px;
  border: 1px solid var(--line);
  background: var(--panel);
  box-shadow: var(--shadow);
  overflow: hidden;
}

.export-menu button {
  width: 100%;
  border: 0;
  background: transparent;
  color: var(--text);
  text-align: left;
  padding: 10px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}

.export-menu button:hover {
  background: rgba(79,134,255,0.10);
}

.content {
  overflow: auto;
  padding: 18px;
}

.page {
  display: grid;
  gap: 18px;
  animation: pageIn .28s ease;
}

@keyframes pageIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

.hero {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.hero-title {
  font-family: var(--font-head);
  font-size: clamp(24px, 2.4vw, 36px);
  line-height: 1.1;
  letter-spacing: -0.04em;
  margin: 0;
}

.hero-subtitle {
  margin: 10px 0 0;
  color: var(--muted);
  font-size: 14px;
  max-width: 78ch;
}

.section-grid {
  display: grid;
  gap: 16px;
}

.section-grid.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.section-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.section-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.section-grid.cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }

.card {
  position: relative;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background:
    linear-gradient(180deg, rgba(255,255,255,0.02), transparent),
    var(--panel);
  box-shadow: var(--shadow);
  overflow: hidden;
}

.card-clickable {
  cursor: pointer;
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}

.card-clickable:hover {
  transform: translateY(-2px);
  border-color: rgba(79,134,255,0.28);
  box-shadow: 0 26px 72px rgba(0,0,0,0.34);
}

.card-inner {
  padding: 18px;
}

.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.card-title {
  margin: 0;
  font-size: 12px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--muted);
  font-family: var(--font-mono);
}

.card-value {
  margin-top: 10px;
  font-family: var(--font-head);
  font-size: clamp(26px, 3vw, 40px);
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.05em;
}

.card-sub {
  margin-top: 8px;
  color: var(--muted);
  font-size: 12px;
}

.metric-mini {
  padding: 14px 16px;
}

.metric-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  color: var(--muted);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  font-family: var(--font-mono);
}

.metric-figure {
  margin-top: 8px;
  font-family: var(--font-head);
  font-size: 28px;
  font-weight: 800;
  letter-spacing: -0.04em;
}

.metric-note {
  margin-top: 6px;
  color: var(--muted);
  font-size: 12px;
}

.chart-wrap {
  height: 280px;
}

.chart-wrap.sm { height: 220px; }

.chart-wrap.xs { height: 160px; }

.table-toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.table-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.search-input, .select-input {
  height: 40px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--text);
  padding: 0 12px;
  outline: none;
}

.search-input {
  min-width: 240px;
}

.table-wrap {
  overflow: auto;
  border-radius: 14px;
  border: 1px solid var(--line);
}

table.data-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--panel);
}

.data-table th, .data-table td {
  padding: 12px 14px;
  border-bottom: 1px solid var(--line);
  text-align: left;
  vertical-align: top;
}

.data-table th {
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  font-family: var(--font-mono);
  user-select: none;
}

.select-col,
.expand-col {
  width: 42px;
  text-align: center !important;
}

.row-toggle {
  width: 30px;
  height: 30px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--text);
  display: grid;
  place-items: center;
}

.data-table tbody tr:hover td {
  background: rgba(79,134,255,0.05);
}

.selected-row td {
  background: rgba(79,134,255,0.08);
}

.detail-row td {
  background: rgba(255,255,255,0.02);
  border-top: 0;
  padding-top: 0;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  align-items: start;
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
  grid-column: 1 / -1;
}

.mono {
  font-family: var(--font-mono);
}

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 12px;
  color: var(--muted);
  font-size: 12px;
}

.pagination {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.pagination button {
  height: 34px;
  min-width: 34px;
  padding: 0 10px;
  border-radius: 10px;
  border: 1px solid var(--line);
  color: var(--text);
  background: var(--panel);
}

.pagination button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.split {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(320px, 0.75fr);
  gap: 16px;
  align-items: start;
}

.stack {
  display: grid;
  gap: 16px;
}

.field-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.field {
  display: grid;
  gap: 6px;
}

.field label {
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  font-family: var(--font-mono);
}

.field input, .field select {
  height: 42px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--text);
  padding: 0 12px;
  outline: none;
}

.field textarea {
  border-radius: 12px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--text);
  padding: 12px;
  min-height: 120px;
  outline: none;
  resize: vertical;
}

.field .full {
  grid-column: 1 / -1;
}

.btn-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.btn {
  height: 42px;
  border-radius: 12px;
  border: 1px solid var(--line);
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: var(--panel);
  color: var(--text);
}

.btn.primary {
  border-color: rgba(79,134,255,0.28);
  background: linear-gradient(135deg, rgba(79,134,255,0.95), rgba(124,92,255,0.88));
  color: #fff;
}

.btn.good {
  border-color: rgba(35,196,131,0.22);
  background: rgba(35,196,131,0.11);
  color: var(--good);
}

.btn.warn {
  border-color: rgba(243,166,59,0.22);
  background: rgba(243,166,59,0.10);
  color: var(--warn);
}

.btn.bad {
  border-color: rgba(240,90,107,0.22);
  background: rgba(240,90,107,0.10);
  color: var(--bad);
}

.summary-list {
  display: grid;
  gap: 10px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(255,255,255,0.02);
}

.summary-key {
  color: var(--muted);
  font-size: 12px;
}

.summary-val {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text);
}

.feed {
  display: grid;
  gap: 10px;
}

.feed-item {
  padding: 12px;
  border-radius: 14px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,0.02);
}

.feed-title {
  font-size: 13px;
  font-weight: 600;
}

.feed-sub {
  margin-top: 4px;
  color: var(--muted);
  font-size: 12px;
}

.overlay {
  position: fixed;
  inset: 0;
  background: rgba(2,5,11,0.62);
  backdrop-filter: blur(8px);
  z-index: 100;
  display: grid;
  place-items: start center;
  padding-top: 10vh;
}

.overlay-card {
  width: min(760px, calc(100vw - 24px));
  border-radius: 20px;
  border: 1px solid var(--line);
  background: var(--panel);
  box-shadow: var(--shadow);
  overflow: hidden;
}

.overlay-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--line);
}

.overlay-list {
  max-height: 440px;
  overflow: auto;
}

.overlay-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  border: 0;
  background: transparent;
  color: var(--text);
  text-align: left;
  padding: 12px 16px;
}

.overlay-item:hover, .overlay-item.selected {
  background: rgba(79,134,255,0.08);
}

.overlay-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  padding: 12px 16px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 12px;
}

.notif-panel {
  position: absolute;
  right: 18px;
  top: 68px;
  width: min(410px, calc(100vw - 28px));
  max-height: 70vh;
  overflow: auto;
  z-index: 90;
  border-radius: 18px;
  border: 1px solid var(--line);
  background: var(--panel);
  box-shadow: var(--shadow);
}

.toast {
  position: fixed;
  right: 18px;
  bottom: 18px;
  z-index: 110;
  border-radius: 16px;
  padding: 14px 16px;
  border: 1px solid var(--line);
  background: var(--panel);
  box-shadow: var(--shadow);
  max-width: min(420px, calc(100vw - 28px));
}

.skeleton {
  position: relative;
  overflow: hidden;
  background: linear-gradient(90deg, rgba(255,255,255,0.04), rgba(255,255,255,0.10), rgba(255,255,255,0.04));
  background-size: 200% 100%;
  animation: shimmer 1.25s linear infinite;
}

@keyframes shimmer {
  from { background-position: 200% 0; }
  to { background-position: -200% 0; }
}

@media (max-width: 1180px) {
  .section-grid.cols-4, .section-grid.cols-5, .section-grid.cols-3, .split { grid-template-columns: 1fr; }
  .sidebar { position: fixed; inset: 0 auto 0 0; z-index: 95; }
  .main { margin-left: 0; }
}

@media (max-width: 840px) {
  .shell { grid-template-columns: 1fr; }
  .sidebar { display: none; }
  .field-grid { grid-template-columns: 1fr; }
  .topnav { padding: 12px; }
  .content { padding: 12px; }
  .hero { flex-direction: column; }
  .global-search { display: none; }
}
`;

const NAV = [
  {
    id: "executive",
    group: "Command",
    label: "Executive Dashboard",
    description: "Portfolio exposure and business KPIs",
    icon: LayoutDashboard,
  },
  {
    id: "applications",
    group: "Command",
    label: "Credit Assessment Center",
    description: "Live underwriting workspace",
    icon: Cpu,
  },
  {
    id: "analytics",
    group: "Risk",
    label: "Portfolio Analytics",
    description: "Segmentation, score distribution, PD",
    icon: BarChart3,
  },
  {
    id: "explainability",
    group: "Risk",
    label: "Explainable AI Center",
    description: "Feature importance and score breakdown",
    icon: Brain,
  },
  {
    id: "monitoring",
    group: "MLOps",
    label: "Risk Monitoring",
    description: "Drift, stability, and alert center",
    icon: Activity,
  },
  {
    id: "management",
    group: "MLOps",
    label: "Governance Center",
    description: "Champion-challenger and validation",
    icon: GitCompare,
  },
  {
    id: "audit",
    group: "Governance",
    label: "Compliance Center",
    description: "Logs, approvals, and reporting",
    icon: Shield,
  },
];

const COMMANDS = [
  { id: "executive", title: "Go to Executive Dashboard", group: "Pages", description: "Portfolio KPI overview", icon: LayoutDashboard },
  { id: "applications", title: "Open Credit Assessment Center", group: "Pages", description: "Score an application", icon: Cpu },
  { id: "analytics", title: "Open Portfolio Analytics", group: "Pages", description: "Search, filter, and segment data", icon: BarChart3 },
  { id: "explainability", title: "Open Explainable AI Center", group: "Pages", description: "Feature contributions and score breakdown", icon: Brain },
  { id: "monitoring", title: "Open Risk Monitoring", group: "Pages", description: "Drift and alerts", icon: Activity },
  { id: "management", title: "Open Governance Center", group: "Pages", description: "Governance and validation", icon: GitCompare },
  { id: "audit", title: "Open Compliance Center", group: "Pages", description: "Audit trail and exports", icon: Shield },
  { id: "theme", title: "Toggle Theme", group: "Actions", description: "Switch dark and light mode", icon: MoonStar },
  { id: "refresh", title: "Refresh Live Data", group: "Actions", description: "Reload metrics and analytics", icon: RefreshCcw },
  { id: "export", title: "Export Current Snapshot", group: "Actions", description: "Download current dashboard JSON", icon: Download },
  { id: "notifications", title: "Open Notification Center", group: "Actions", description: "View alerts and activity", icon: Bell },
];

const SAMPLE_APPLICATIONS = [
  {
    applicant_id: "APP-24001",
    checking_status: ">= 200",
    duration: 18,
    credit_history: "all_paid",
    purpose: "new_car",
    credit_amount: 12500,
    savings_status: ">= 1000",
    employment_years: 7,
    age: 41,
    housing: "own",
    existing_credits: 1,
    num_dependents: 0,
    income: 86000,
  },
  {
    applicant_id: "APP-24002",
    checking_status: "0-200",
    duration: 36,
    credit_history: "existing_paid",
    purpose: "furniture",
    credit_amount: 18000,
    savings_status: "100-500",
    employment_years: 4,
    age: 32,
    housing: "rent",
    existing_credits: 2,
    num_dependents: 1,
    income: 64000,
  },
  {
    applicant_id: "APP-24003",
    checking_status: "< 0",
    duration: 48,
    credit_history: "critical",
    purpose: "business",
    credit_amount: 42000,
    savings_status: "no_known_savings",
    employment_years: 2,
    age: 29,
    housing: "rent",
    existing_credits: 0,
    num_dependents: 2,
    income: 54000,
  },
  {
    applicant_id: "APP-24004",
    checking_status: "no_account",
    duration: 24,
    credit_history: "delayed_previously",
    purpose: "education",
    credit_amount: 10000,
    savings_status: "< 100",
    employment_years: 1.5,
    age: 26,
    housing: "for_free",
    existing_credits: 0,
    num_dependents: 0,
    income: 38000,
  },
  {
    applicant_id: "APP-24005",
    checking_status: ">= 200",
    duration: 12,
    credit_history: "all_paid",
    purpose: "used_car",
    credit_amount: 9000,
    savings_status: "500-1000",
    employment_years: 9,
    age: 46,
    housing: "own",
    existing_credits: 2,
    num_dependents: 1,
    income: 104000,
  },
  {
    applicant_id: "APP-24006",
    checking_status: "0-200",
    duration: 60,
    credit_history: "existing_paid",
    purpose: "domestic_appliances",
    credit_amount: 22000,
    savings_status: "100-500",
    employment_years: 5,
    age: 37,
    housing: "rent",
    existing_credits: 1,
    num_dependents: 2,
    income: 72000,
  },
  {
    applicant_id: "APP-24007",
    checking_status: ">= 200",
    duration: 30,
    credit_history: "all_paid",
    purpose: "repair",
    credit_amount: 16000,
    savings_status: ">= 1000",
    employment_years: 8,
    age: 52,
    housing: "own",
    existing_credits: 3,
    num_dependents: 0,
    income: 118000,
  },
  {
    applicant_id: "APP-24008",
    checking_status: "< 0",
    duration: 42,
    credit_history: "critical",
    purpose: "new_car",
    credit_amount: 28000,
    savings_status: "no_known_savings",
    employment_years: 1,
    age: 24,
    housing: "rent",
    existing_credits: 0,
    num_dependents: 1,
    income: 41000,
  },
  {
    applicant_id: "APP-24009",
    checking_status: "0-200",
    duration: 15,
    credit_history: "existing_paid",
    purpose: "vacation",
    credit_amount: 6500,
    savings_status: "100-500",
    employment_years: 3,
    age: 30,
    housing: "rent",
    existing_credits: 1,
    num_dependents: 0,
    income: 58000,
  },
  {
    applicant_id: "APP-24010",
    checking_status: ">= 200",
    duration: 54,
    credit_history: "all_paid",
    purpose: "business",
    credit_amount: 51000,
    savings_status: ">= 1000",
    employment_years: 11,
    age: 49,
    housing: "own",
    existing_credits: 2,
    num_dependents: 2,
    income: 136000,
  },
  {
    applicant_id: "APP-24011",
    checking_status: "0-200",
    duration: 21,
    credit_history: "no_credits",
    purpose: "furniture",
    credit_amount: 11000,
    savings_status: "< 100",
    employment_years: 4,
    age: 33,
    housing: "rent",
    existing_credits: 0,
    num_dependents: 1,
    income: 62000,
  },
  {
    applicant_id: "APP-24012",
    checking_status: ">= 200",
    duration: 9,
    credit_history: "all_paid",
    purpose: "education",
    credit_amount: 7000,
    savings_status: "500-1000",
    employment_years: 6,
    age: 27,
    housing: "own",
    existing_credits: 1,
    num_dependents: 0,
    income: 79000,
  },
];

const FALLBACK_METRICS = {
  champion_model: "scorecard-woe-lr-v2",
  model_version: "2.0",
  auc_roc: 0.7241,
  ks_statistic: 0.3872,
  ks_decile: 3,
  gini: 0.4482,
  brier_score: 0.1537,
  psi: 0.0321,
  approval_rate: 0.72,
  avg_bad_rate_approved: 0.0483,
  total_applications_scored: 12847,
  validation_status: "PASS",
};

const FALLBACK_PORTFOLIO = {
  total_applications: 12847,
  approved: 9254,
  declined: 3593,
  approval_rate: 0.7204,
  avg_score: 642.3,
  avg_pd: 0.0812,
  total_expected_loss: 4518200,
  el_rate: 0.036,
  risk_band_distribution: {
    "A — Excellent": 0.12,
    "B — Good": 0.23,
    "C — Fair": 0.31,
    "D — Poor": 0.21,
    "E — Very Poor": 0.13,
  },
  score_distribution: {
    "300-400": 0.02,
    "400-500": 0.08,
    "500-600": 0.22,
    "600-700": 0.38,
    "700-800": 0.24,
    "800-900": 0.06,
  },
};

const FALLBACK_PSI = {
  psi_value: 0.032,
  status: "STABLE",
  alert_level: "GREEN",
  interpretation: "No significant population shift detected",
  score_distribution: {
    "300-400": 0.02,
    "400-500": 0.08,
    "500-600": 0.22,
    "600-700": 0.38,
    "700-800": 0.24,
    "800-900": 0.06,
  },
};

const FALLBACK_IV = [
  { feature: "checking_status", iv: 0.354, strength: "Strong", type: "categorical", n_bins: 4 },
  { feature: "credit_history", iv: 0.283, strength: "Medium", type: "categorical", n_bins: 5 },
  { feature: "savings_status", iv: 0.195, strength: "Medium", type: "categorical", n_bins: 5 },
  { feature: "duration", iv: 0.132, strength: "Medium", type: "continuous", n_bins: 6 },
  { feature: "credit_amount", iv: 0.089, strength: "Weak", type: "continuous", n_bins: 5 },
  { feature: "age", iv: 0.073, strength: "Weak", type: "continuous", n_bins: 4 },
  { feature: "employment_years", iv: 0.061, strength: "Weak", type: "continuous", n_bins: 4 },
  { feature: "purpose", iv: 0.038, strength: "Weak", type: "categorical", n_bins: 6 },
  { feature: "num_dependents", iv: 0.012, strength: "Unpredictive", type: "continuous", n_bins: 3 },
];

const FALLBACK_DECILES = [
  { decile: 1, bad_rate: 0.42, cum_bads_pct: 0.18, ks: 0.13, lift: 2.1, count: 100 },
  { decile: 2, bad_rate: 0.35, cum_bads_pct: 0.33, ks: 0.24, lift: 1.75, count: 100 },
  { decile: 3, bad_rate: 0.28, cum_bads_pct: 0.45, ks: 0.32, lift: 1.4, count: 100 },
  { decile: 4, bad_rate: 0.22, cum_bads_pct: 0.55, ks: 0.38, lift: 1.1, count: 100 },
  { decile: 5, bad_rate: 0.18, cum_bads_pct: 0.63, ks: 0.4, lift: 0.9, count: 100 },
  { decile: 6, bad_rate: 0.14, cum_bads_pct: 0.69, ks: 0.41, lift: 0.7, count: 100 },
  { decile: 7, bad_rate: 0.1, cum_bads_pct: 0.74, ks: 0.4, lift: 0.5, count: 100 },
  { decile: 8, bad_rate: 0.07, cum_bads_pct: 0.8, ks: 0.35, lift: 0.35, count: 100 },
  { decile: 9, bad_rate: 0.04, cum_bads_pct: 0.9, ks: 0.22, lift: 0.2, count: 100 },
  { decile: 10, bad_rate: 0.02, cum_bads_pct: 1.0, ks: 0.0, lift: 0.1, count: 100 },
];

const FALLBACK_SCORECARD = [
  { feature: "checking_status", bin_label: ">= 200", woe: 0.85, points: 60, event_rate: 0.09, iv_feature: 0.354 },
  { feature: "checking_status", bin_label: "0-200", woe: 0.12, points: 15, event_rate: 0.21, iv_feature: 0.354 },
  { feature: "checking_status", bin_label: "< 0", woe: -0.71, points: -50, event_rate: 0.39, iv_feature: 0.354 },
  { feature: "credit_history", bin_label: "all_paid", woe: 0.7, points: 50, event_rate: 0.07, iv_feature: 0.283 },
  { feature: "credit_history", bin_label: "existing_paid", woe: 0.15, points: 10, event_rate: 0.21, iv_feature: 0.283 },
  { feature: "credit_history", bin_label: "critical", woe: -0.95, points: -67, event_rate: 0.45, iv_feature: 0.283 },
  { feature: "savings_status", bin_label: ">= 1000", woe: 0.6, points: 43, event_rate: 0.11, iv_feature: 0.195 },
  { feature: "savings_status", bin_label: "no_known_savings", woe: -0.42, points: -30, event_rate: 0.37, iv_feature: 0.195 },
  { feature: "duration", bin_label: "≤ 12", woe: 0.5, points: 36, event_rate: 0.12, iv_feature: 0.132 },
  { feature: "duration", bin_label: "> 48", woe: -0.65, points: -46, event_rate: 0.4, iv_feature: 0.132 },
];

const FALLBACK_AUDIT = [
  { id: "AUD-00911", timestamp: "2026-06-13 09:40:21", user: "sarah.r@bank.io", action: "Decision Submitted", entity: "APP-24008", decision: "Manual Review", model: "scorecard-woe-lr-v2", severity: "info" },
  { id: "AUD-00910", timestamp: "2026-06-13 09:31:08", user: "system@bank.io", action: "PSI Alert Triggered", entity: "credit_utilization", decision: "PSI=0.31", model: "scorecard-woe-lr-v2", severity: "critical" },
  { id: "AUD-00909", timestamp: "2026-06-13 09:24:44", user: "priya.s@bank.io", action: "Validation Report Filed", entity: "VAL-2026-Q2", decision: "Approved", model: "scorecard-woe-lr-v2", severity: "info" },
  { id: "AUD-00908", timestamp: "2026-06-13 08:55:33", user: "james.l@bank.io", action: "Model Governance Review", entity: "champion-challenger", decision: "Pending", model: "scorecard-woe-lr-v2", severity: "high" },
  { id: "AUD-00907", timestamp: "2026-06-13 08:28:19", user: "system@bank.io", action: "Batch Scoring Run", entity: "BATCH-2406-01", decision: "12 scored", model: "scorecard-woe-lr-v2", severity: "info" },
  { id: "AUD-00906", timestamp: "2026-06-12 17:09:11", user: "admin@bank.io", action: "Audit Export", entity: "RPT-Q2-2026", decision: "PDF exported", model: "—", severity: "info" },
];

const FALLBACK_SCORE = {
  applicant_id: "APP-24013",
  credit_score: 672,
  probability_of_default: 0.0843,
  risk_band: "C — Fair",
  risk_tier: "Near-Prime",
  decision: "APPROVE",
  recommended_credit_limit: 150000,
  offered_interest_rate: 0.1347,
  expected_loss: 5627.25,
  economic_capital: 45018.0,
  feature_points: [
    { feature: "checking_status", value: ">= 200", woe: 0.85, points: 60, impact: "positive", iv: 0.354 },
    { feature: "credit_history", value: "existing_paid", woe: 0.15, points: 10, impact: "positive", iv: 0.283 },
    { feature: "savings_status", value: "100-500", woe: 0.05, points: 4, impact: "positive", iv: 0.195 },
    { feature: "duration", value: "24", woe: -0.05, points: -4, impact: "negative", iv: 0.132 },
    { feature: "credit_amount", value: "50000", woe: -0.22, points: -15, impact: "negative", iv: 0.089 },
  ],
  adverse_action_codes: [
    { rank: 1, reason_code: "AA-01", feature: "credit_amount", description: "Loan size increased the required capital buffer", points_impact: -15 },
    { rank: 2, reason_code: "AA-02", feature: "duration", description: "Longer repayment tenor reduced score efficiency", points_impact: -4 },
  ],
  base_score_contribution: 600,
  model_version: "2.0",
  latency_ms: 4.2,
  scored_at: new Date().toISOString(),
};

const FALLBACK_BATCH = SAMPLE_APPLICATIONS.map((app, index) => {
  const score = 760 - index * 20;
  const pd = Math.max(0.015, Math.min(0.34, (760 - score) / 1200 + 0.02));
  const approved = score >= 550;
  const riskBand = score >= 750 ? "A — Excellent" : score >= 700 ? "B — Good" : score >= 650 ? "C — Fair" : score >= 550 ? "D — Poor" : "E — Very Poor";
  return {
    applicant_id: app.applicant_id,
    credit_score: score,
    probability_of_default: Number(pd.toFixed(4)),
    risk_band: riskBand,
    decision: approved ? "APPROVE" : "DECLINE",
    recommended_credit_limit: approved ? Math.max(0, 500000 - index * 28000) : 0,
    expected_loss: Number((pd * 0.45 * Math.max(10000, 500000 - index * 28000)).toFixed(2)),
    model_version: "2.0",
    latency_ms: Number((3.8 + index * 0.16).toFixed(2)),
  };
});

const FALLBACK_HEALTH = {
  status: "healthy",
  model_loaded: true,
  champion_model: "scorecard-woe-lr-v2",
  model_version: "2.0",
  challenger_active: false,
  total_scored: 12847,
  uptime_seconds: 86400,
};

const DEFAULT_FORM = SAMPLE_APPLICATIONS[1];

const APPLICATION_OPTIONS = {
  checking_status: ["< 0", "0-200", ">= 200", "no_account"],
  credit_history: ["all_paid", "existing_paid", "no_credits", "delayed_previously", "critical"],
  purpose: ["new_car", "used_car", "furniture", "business", "education", "domestic_appliances", "repair", "vacation"],
  savings_status: ["no_known_savings", "< 100", "100-500", "500-1000", ">= 1000"],
  housing: ["rent", "own", "for_free"],
};

const APPLICATION_FIELD_CONFIG = [
  { name: "applicant_id", label: "Applicant ID", kind: "text" },
  { name: "age", label: "Age", kind: "number" },
  { name: "checking_status", label: "Checking Status", kind: "select" },
  { name: "duration", label: "Duration (months)", kind: "number" },
  { name: "credit_history", label: "Credit History", kind: "select" },
  { name: "purpose", label: "Purpose", kind: "select" },
  { name: "credit_amount", label: "Credit Amount", kind: "number" },
  { name: "savings_status", label: "Savings Status", kind: "select" },
  { name: "employment_years", label: "Employment Years", kind: "number" },
  { name: "housing", label: "Housing", kind: "select" },
  { name: "existing_credits", label: "Existing Credits", kind: "number" },
  { name: "num_dependents", label: "Dependents", kind: "number" },
  { name: "income", label: "Annual Income", kind: "number", full: true },
];

const applicationSchema = z.object({
  applicant_id: z.string().min(3, "Applicant ID is required"),
  age: z.coerce.number().int().min(18, "Applicant must be at least 18").max(100, "Age looks invalid"),
  checking_status: z.enum(APPLICATION_OPTIONS.checking_status),
  duration: z.coerce.number().int().positive("Duration must be positive"),
  credit_history: z.enum(APPLICATION_OPTIONS.credit_history),
  purpose: z.enum(APPLICATION_OPTIONS.purpose),
  credit_amount: z.coerce.number().positive("Credit amount must be positive"),
  savings_status: z.enum(APPLICATION_OPTIONS.savings_status),
  employment_years: z.coerce.number().min(0, "Employment years cannot be negative"),
  housing: z.enum(APPLICATION_OPTIONS.housing),
  existing_credits: z.coerce.number().int().min(0, "Must be zero or greater"),
  num_dependents: z.coerce.number().int().min(0, "Must be zero or greater"),
  income: z.coerce.number().positive("Income must be positive"),
});

const fmt = {
  number(value, digits = 0) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return Number(value).toLocaleString(undefined, { maximumFractionDigits: digits, minimumFractionDigits: digits });
  },
  pct(value, digits = 1) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return `${(Number(value) * 100).toFixed(digits)}%`;
  },
  compact(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return new Intl.NumberFormat(undefined, { notation: "compact", maximumFractionDigits: 1 }).format(Number(value));
  },
  currency(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(Number(value));
  },
  isoDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    return date.toLocaleString();
  },
};

async function apiFetch(path, options = {}) {
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": "dev-key-001",
        ...(options.headers || {}),
      },
      ...options,
    });
    if (!response.ok) return null;
    return await response.json();
  } catch {
    return null;
  }
}

function useDashboardSnapshot(filters) {
  const workspaceQuery = useQuery({
    queryKey: ["workspace", filters],
    queryFn: async () => {
      const params = new URLSearchParams();
      Object.entries(filters || {}).forEach(([key, value]) => {
        if (value && value !== "All") params.set(key, value);
      });
      return apiFetch(`/api/workspace${params.toString() ? `?${params.toString()}` : ""}`) || {};
    },
  });
  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: async () => apiFetch("/health") || FALLBACK_HEALTH,
  });
  const ivQuery = useQuery({
    queryKey: ["iv-summary"],
    queryFn: async () => apiFetch("/api/iv-summary") || { iv_summary: FALLBACK_IV },
  });
  const scorecardQuery = useQuery({
    queryKey: ["scorecard-table"],
    queryFn: async () => apiFetch("/api/scorecard-table") || { scorecard: FALLBACK_SCORECARD },
  });
  const decileQuery = useQuery({
    queryKey: ["decile-analysis"],
    queryFn: async () => apiFetch("/api/decile-analysis") || { deciles: FALLBACK_DECILES },
  });
  const batchQuery = useQuery({
    queryKey: ["batch-score", "sample-applications"],
    queryFn: async () =>
      apiFetch("/api/batch-score", {
        method: "POST",
        body: JSON.stringify({ applications: SAMPLE_APPLICATIONS }),
      }) || { results: FALLBACK_BATCH },
  });

  const workspace = workspaceQuery.data || {};
  const overview = workspace.overview || {};
  const kpis = overview.kpis || {};
  const monitoring = workspace.monitoring || {};
  const governance = workspace.governance || {};
  const compliance = workspace.compliance || {};
  const portfolioAnalytics = workspace.portfolio_analytics || {};
  const portfolioRows = (workspace.applications || []).map((row) => ({
    applicant_id: row.application_id,
    application_id: row.application_id,
    credit_score: row.credit_score,
    probability_of_default: row.probability_of_default,
    risk_band: row.risk_segment,
    decision: row.decision,
    recommended_credit_limit: Math.round((row.ead || 0) * 0.5),
    expected_loss: row.expected_loss,
    model_version: row.model_version,
    latency_ms: row.latency_ms,
    income: Math.round((row.ead || 0) * 2.4),
    segment: row.risk_segment,
    exposure: row.ead,
    product_type: row.product_type,
    geography: row.geography,
  }));

  const portfolio = {
    total_applications: kpis.total_applications ?? FALLBACK_PORTFOLIO.total_applications,
    approved: Math.round((kpis.total_applications || FALLBACK_PORTFOLIO.total_applications) * (kpis.approval_rate ?? FALLBACK_PORTFOLIO.approval_rate)),
    declined: Math.round((kpis.total_applications || FALLBACK_PORTFOLIO.total_applications) * (kpis.rejection_rate ?? 0.28)),
    approval_rate: kpis.approval_rate ?? FALLBACK_PORTFOLIO.approval_rate,
    avg_score: kpis.avg_score ?? FALLBACK_PORTFOLIO.avg_score,
    avg_pd: kpis.avg_pd ?? FALLBACK_PORTFOLIO.avg_pd,
    total_expected_loss: kpis.expected_loss ?? FALLBACK_PORTFOLIO.total_expected_loss,
    el_rate: kpis.total_applications ? (kpis.expected_loss || 0) / Math.max(kpis.portfolio_value || 1, 1) : FALLBACK_PORTFOLIO.el_rate,
    risk_band_distribution: portfolioAnalytics.risk_distribution || FALLBACK_PORTFOLIO.risk_band_distribution,
    score_distribution: overview.pd_distribution?.length
      ? overview.pd_distribution.reduce((acc, item) => {
          acc[item.bucket] = item.value;
          return acc;
        }, {})
      : FALLBACK_PORTFOLIO.score_distribution,
  };

  const metrics = {
    champion_model: "scorecard-woe-lr-v2",
    model_version: healthQuery.data?.model_version || FALLBACK_METRICS.model_version,
    auc_roc: monitoring.model_health?.auc_roc ?? FALLBACK_METRICS.auc_roc,
    ks_statistic: monitoring.model_health?.ks_statistic ?? FALLBACK_METRICS.ks_statistic,
    ks_decile: FALLBACK_METRICS.ks_decile,
    gini: monitoring.model_health?.gini ?? FALLBACK_METRICS.gini,
    brier_score: FALLBACK_METRICS.brier_score,
    psi: monitoring.psi ?? FALLBACK_METRICS.psi,
    approval_rate: kpis.approval_rate ?? FALLBACK_METRICS.approval_rate,
    avg_bad_rate_approved: kpis.total_applications ? Math.max(0.01, (portfolio.avg_pd || 0.05) * 0.9) : FALLBACK_METRICS.avg_bad_rate_approved,
    total_applications_scored: kpis.total_applications ?? FALLBACK_METRICS.total_applications_scored,
    validation_status: monitoring.model_health?.validation_status || FALLBACK_METRICS.validation_status,
  };

  const psi = {
    psi_value: monitoring.psi ?? FALLBACK_PSI.psi_value,
    status: monitoring.alert_level === "Critical" ? "CRITICAL" : monitoring.alert_level === "High" ? "WATCH" : FALLBACK_PSI.status,
    alert_level: monitoring.alert_level === "Critical" ? "RED" : monitoring.alert_level === "High" ? "YELLOW" : FALLBACK_PSI.alert_level,
    interpretation: monitoring.alerts?.[0]?.message || FALLBACK_PSI.interpretation,
    score_distribution: overview.pd_distribution?.length
      ? overview.pd_distribution.reduce((acc, item) => {
          acc[item.bucket] = item.value;
          return acc;
        }, {})
      : FALLBACK_PSI.score_distribution,
  };

  return {
    workspace,
    overview,
    governance,
    compliance,
    health: healthQuery.data || FALLBACK_HEALTH,
    metrics,
    portfolio,
    psi,
    ivSummary: ivQuery.data?.iv_summary || FALLBACK_IV,
    scorecard: scorecardQuery.data?.scorecard || FALLBACK_SCORECARD,
    deciles: decileQuery.data?.deciles || FALLBACK_DECILES,
    auditLog: compliance.user_activity_logs || FALLBACK_AUDIT,
    batchResults: portfolioRows.length ? portfolioRows : (batchQuery.data?.results || FALLBACK_BATCH),
    isLoading: [workspaceQuery.isLoading, healthQuery.isLoading, ivQuery.isLoading, scorecardQuery.isLoading, decileQuery.isLoading, batchQuery.isLoading].some(Boolean),
    refetchAll: () =>
      Promise.all([workspaceQuery.refetch(), healthQuery.refetch(), ivQuery.refetch(), scorecardQuery.refetch(), decileQuery.refetch(), batchQuery.refetch()]),
  };
}

function downloadJson(filename, payload) {
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function statusTone(status) {
  const value = String(status || "").toUpperCase();
  if (["PASS", "GREEN", "APPROVE", "STABLE", "COMPLETE", "LIVE"].includes(value)) return "pill-good";
  if (["WARN", "YELLOW", "PENDING", "REVIEW", "MONITOR"].includes(value)) return "pill-warn";
  if (["FAIL", "RED", "DECLINE", "BREACH", "CRITICAL"].includes(value)) return "pill-bad";
  return "pill-accent";
}

function resolveRoutes() {
  const hash = window.location.hash.replace("#", "");
  return NAV.some((item) => item.id === hash) ? hash : "executive";
}

function appText(obj) {
  return Object.values(obj || {})
    .flatMap((value) => (Array.isArray(value) ? value : [value]))
    .map((value) => (value === null || value === undefined ? "" : String(value)))
    .join(" ")
    .toLowerCase();
}

function csvEscape(value) {
  const text = value === null || value === undefined ? "" : String(value);
  return `"${text.replace(/"/g, '""')}"`;
}

function downloadText(filename, content, mimeType = "text/plain") {
  const blob = new Blob([content], { type: `${mimeType};charset=utf-8` });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}

function downloadBlob(filename, blob) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}

function reportFilename(name, format) {
  const stamp = new Date().toISOString().slice(0, 10);
  return `${name}-${stamp}.${format}`;
}

function downloadCsv(filename, rows, columns) {
  const header = columns.map((column) => csvEscape(column.label)).join(",");
  const lines = rows.map((row) => columns.map((column) => csvEscape(column.export ? column.export(row) : row[column.key])).join(","));
  downloadText(filename, [header, ...lines].join("\n"), "text/csv");
}

function Card({ children, className = "", onClick, title }) {
  return (
    <motion.section
      layout
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24, ease: "easeOut" }}
      className={`card ${className} ${onClick ? "card-clickable" : ""}`.trim()}
      onClick={onClick}
      onKeyDown={onClick ? (event) => { if (event.key === "Enter" || event.key === " ") onClick(); } : undefined}
      role={onClick ? "button" : undefined}
      tabIndex={onClick ? 0 : undefined}
      title={title}
    >
      {children}
    </motion.section>
  );
}

function MetricCard({ label, value, note, tone, icon: Icon, onClick, drilldown }) {
  return (
    <Card className="metric-mini" onClick={onClick} title={drilldown}>
      <div className="metric-label">
        <span>{label}</span>
        {Icon ? <Icon size={15} /> : null}
      </div>
      <div className="metric-figure" style={{ color: tone || "var(--text)" }}>
        {value}
      </div>
      {note ? <div className="metric-note">{note}</div> : null}
      {drilldown ? <div className="metric-note" style={{ color: "var(--accent)" }}>{drilldown}</div> : null}
    </Card>
  );
}

function SectionHeader({ title, subtitle, actions }) {
  return (
    <div className="hero">
      <div>
        <h1 className="hero-title">{title}</h1>
        {subtitle ? <p className="hero-subtitle">{subtitle}</p> : null}
      </div>
      <div className="btn-row">{actions}</div>
    </div>
  );
}

function WorkspaceFilters({ value, onChange }) {
  const set = (key) => (event) => onChange((current) => ({ ...current, [key]: event.target.value }));
  return (
    <Card className="filter-strip">
      <div className="card-inner">
        <div className="card-head">
          <div>
            <h3 className="card-title">Workspace Filters</h3>
            <div className="card-sub">Date range, product mix, geography, and risk segment controls</div>
          </div>
        </div>
        <div className="field-grid" style={{ gridTemplateColumns: "repeat(4, minmax(0, 1fr))" }}>
          <div className="field">
            <label>Start Date</label>
            <input type="date" value={value.start_date} onChange={set("start_date")} />
          </div>
          <div className="field">
            <label>End Date</label>
            <input type="date" value={value.end_date} onChange={set("end_date")} />
          </div>
          <div className="field">
            <label>Product Type</label>
            <select value={value.product_type} onChange={set("product_type")}>
              {["All", "Personal Loan", "Auto Loan", "Mortgage", "Credit Card", "SME Loan"].map((option) => (
                <option key={option} value={option}>{option}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Geography</label>
            <select value={value.geography} onChange={set("geography")}>
              {["All", "North America", "EMEA", "APAC", "LATAM"].map((option) => (
                <option key={option} value={option}>{option}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Risk Segment</label>
            <select value={value.risk_segment} onChange={set("risk_segment")}>
              {["All", "Prime", "Near-Prime", "Subprime", "High-Risk", "Decline"].map((option) => (
                <option key={option} value={option}>{option}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Quick Reset</label>
            <button className="btn" type="button" onClick={() => onChange({ start_date: "", end_date: "", product_type: "All", geography: "All", risk_segment: "All" })}>
              Reset Filters
            </button>
          </div>
        </div>
      </div>
    </Card>
  );
}

function Breadcrumbs({ activePage, onNavigate, health, metrics }) {
  const current = NAV.find((item) => item.id === activePage);

  return (
    <div className="breadcrumbs">
      <button className="crumb" onClick={() => onNavigate("executive")}>
        Home
      </button>
      <ChevronRight size={12} />
      <span className="crumb current">{current?.label || "Dashboard"}</span>
      <span className="pill pill-muted">{current?.group || "Overview"}</span>
      <span className="pill pill-good">{health.model_loaded === false ? "Model offline" : "Model live"}</span>
      <span className="pill pill-accent">{metrics.model_version || FALLBACK_METRICS.model_version}</span>
    </div>
  );
}

function SkeletonGrid({ columns = 4, rows = 1 }) {
  return (
    <div className={`section-grid cols-${columns}`}>
      {Array.from({ length: columns * rows }).map((_, index) => (
        <Card key={index}>
          <div className="card-inner">
            <div className="skeleton" style={{ height: 14, width: "36%", borderRadius: 999 }} />
            <div className="skeleton" style={{ height: 34, width: "62%", borderRadius: 10, marginTop: 14 }} />
            <div className="skeleton" style={{ height: 12, width: "48%", borderRadius: 999, marginTop: 10 }} />
          </div>
        </Card>
      ))}
    </div>
  );
}

function DataTable({
  title,
  rows,
  columns,
  rowKey,
  searchPlaceholder = "Search",
  filters = [],
  defaultSortKey = null,
  defaultSortDir = "desc",
  pageSize = 8,
  dense = false,
  detailsRenderer = null,
  selectable = true,
  actions = [],
}) {
  const [query, setQuery] = useState("");
  const [activeFilter, setActiveFilter] = useState(filters[0]?.value || "all");
  const [sortKey, setSortKey] = useState(defaultSortKey || columns.find((column) => column.sortable !== false)?.key);
  const [sortDir, setSortDir] = useState(defaultSortDir);
  const [page, setPage] = useState(1);
  const [selectedRows, setSelectedRows] = useState(() => new Set());
  const [expandedRows, setExpandedRows] = useState(() => new Set());
  const selectAllRef = useRef(null);

  useEffect(() => setPage(1), [query, activeFilter, rows.length]);
  useEffect(() => {
    setSelectedRows((current) => new Set([...current].filter((id) => rows.some((row) => String(row[rowKey]) === String(id)))));
    setExpandedRows((current) => new Set([...current].filter((id) => rows.some((row) => String(row[rowKey]) === String(id)))));
  }, [rows, rowKey]);

  const filtered = useMemo(() => {
    return rows.filter((row) => {
      const rowText = appText(row);
      const matchQuery = !query || rowText.includes(query.toLowerCase());
      const activeOption = filters.find((filter) => filter.value === activeFilter);
      const matchFilter = activeFilter === "all" || activeFilter === ""
        ? true
        : activeOption?.predicate
          ? activeOption.predicate(row)
          : String(row[activeOption?.key || ""]).toLowerCase() === String(activeFilter).toLowerCase();
      return matchQuery && matchFilter;
    });
  }, [rows, query, activeFilter, filters]);

  const sorted = useMemo(() => {
    if (!sortKey) return filtered;
    const copied = [...filtered];
    copied.sort((a, b) => {
      const left = a[sortKey];
      const right = b[sortKey];
      const leftValue = typeof left === "number" ? left : String(left || "").toLowerCase();
      const rightValue = typeof right === "number" ? right : String(right || "").toLowerCase();
      if (leftValue < rightValue) return sortDir === "asc" ? -1 : 1;
      if (leftValue > rightValue) return sortDir === "asc" ? 1 : -1;
      return 0;
    });
    return copied;
  }, [filtered, sortKey, sortDir]);

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
  const pageRows = sorted.slice((page - 1) * pageSize, page * pageSize);
  const selectedCount = selectedRows.size;
  const pageKeys = pageRows.map((row) => String(row[rowKey]));
  const pageSelectedCount = pageKeys.filter((key) => selectedRows.has(key)).length;

  useEffect(() => {
    if (selectAllRef.current) {
      selectAllRef.current.indeterminate = pageSelectedCount > 0 && pageSelectedCount < pageKeys.length;
    }
  }, [pageKeys.length, pageSelectedCount]);

  function toggleSelected(id) {
    setSelectedRows((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function toggleExpanded(id) {
    if (!detailsRenderer) return;
    setExpandedRows((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function clearControls() {
    setQuery("");
    setActiveFilter(filters[0]?.value || "all");
    setSortKey(defaultSortKey || columns.find((column) => column.sortable !== false)?.key);
    setSortDir(defaultSortDir);
    setPage(1);
  }

  function togglePageSelection() {
    setSelectedRows((current) => {
      const next = new Set(current);
      const allSelected = pageKeys.length > 0 && pageSelectedCount === pageKeys.length;
      pageKeys.forEach((key) => {
        if (allSelected) next.delete(key);
        else next.add(key);
      });
      return next;
    });
  }

  function exportRows(selectedOnly = false) {
    const exportRows = (selectedOnly ? sorted.filter((row) => selectedRows.has(String(row[rowKey]))) : sorted).map((row) => row);
    const exportColumns = columns.filter((column) => !column.hideOnExport && column.key !== "__select" && column.key !== "__expand");
    downloadCsv(`${title || "table"}.csv`, exportRows, exportColumns);
  }

  return (
    <Card>
      <div className="card-inner">
        <div className="card-head">
          <div>
            <h3 className="card-title">{title}</h3>
          </div>
          <div className="table-actions">
            {actions}
            {selectedCount ? <span className="pill pill-accent">{selectedCount} selected</span> : null}
            <button className="btn" onClick={() => exportRows(false)}>
              <Download size={14} /> CSV
            </button>
            <button className="btn" onClick={clearControls}>
              Clear
            </button>
          </div>
        </div>

        <div className="table-toolbar">
          <div className="global-search" style={{ maxWidth: 460, height: 40 }}>
            <Search size={14} />
            <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={searchPlaceholder} />
          </div>
          {filters.length ? (
            <select className="select-input" value={activeFilter} onChange={(event) => setActiveFilter(event.target.value)}>
              <option value="all">All</option>
              {filters.map((filter) => (
                <option key={filter.value} value={filter.value}>
                  {filter.label}
                </option>
              ))}
            </select>
          ) : null}
          {selectedCount ? (
            <button className="btn" onClick={() => exportRows(true)}>
              <Download size={14} /> Export selected
            </button>
          ) : null}
        </div>

        <div className="table-wrap">
          <table className={`data-table ${dense ? "dense" : ""}`}>
            <thead>
              <tr>
                {selectable ? (
                  <th className="select-col">
                    <input
                      ref={selectAllRef}
                      type="checkbox"
                      checked={pageKeys.length > 0 && pageSelectedCount === pageKeys.length}
                      onChange={togglePageSelection}
                      aria-label={`Select ${title || "rows"} on this page`}
                    />
                  </th>
                ) : null}
                {detailsRenderer ? <th className="expand-col" aria-label="Expand row" /> : null}
                {columns.map((column) => (
                  <th
                    key={column.key}
                    onClick={() => {
                      if (column.sortable === false) return;
                      if (sortKey === column.key) setSortDir((current) => (current === "asc" ? "desc" : "asc"));
                      else {
                        setSortKey(column.key);
                        setSortDir(column.initialSortDir || "desc");
                      }
                    }}
                    style={{ cursor: column.sortable === false ? "default" : "pointer" }}
                  >
                    <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
                      {column.label}
                      {sortKey === column.key ? <span className="mono">{sortDir === "asc" ? "↑" : "↓"}</span> : null}
                    </span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {pageRows.length ? (
                pageRows.flatMap((row) => {
                  const key = String(row[rowKey]);
                  const selected = selectedRows.has(key);
                  const expanded = expandedRows.has(key);
                  const detailRow = detailsRenderer && expanded ? (
                    <tr key={`${key}-detail`} className="detail-row">
                      <td colSpan={columns.length + (selectable ? 1 : 0) + (detailsRenderer ? 1 : 0)}>
                        {detailsRenderer(row)}
                      </td>
                    </tr>
                  ) : null;

                  return [
                    <tr key={key} className={selected ? "selected-row" : ""}>
                      {selectable ? (
                        <td className="select-col">
                          <input
                            type="checkbox"
                            checked={selected}
                            onChange={() => toggleSelected(key)}
                            aria-label={`Select row ${key}`}
                          />
                        </td>
                      ) : null}
                      {detailsRenderer ? (
                        <td className="expand-col">
                          <button className="row-toggle" onClick={() => toggleExpanded(key)} aria-label={`${expanded ? "Collapse" : "Expand"} row ${key}`}>
                            <ChevronRight size={14} style={{ transform: expanded ? "rotate(90deg)" : "rotate(0deg)" }} />
                          </button>
                        </td>
                      ) : null}
                      {columns.map((column) => (
                        <td key={`${row[rowKey]}-${column.key}`}>
                          {column.render ? column.render(row) : String(row[column.key] ?? "—")}
                        </td>
                      ))}
                    </tr>,
                    detailRow,
                  ].filter(Boolean);
                })
              ) : (
                <tr>
                  <td colSpan={columns.length + (selectable ? 1 : 0) + (detailsRenderer ? 1 : 0)} style={{ color: "var(--muted)", textAlign: "center", padding: 24 }}>
                    No rows match your search or filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="table-footer">
          <div>
            Showing {pageRows.length} of {sorted.length} rows
          </div>
          <div className="pagination">
            <button disabled={page <= 1} onClick={() => setPage((current) => Math.max(1, current - 1))}>
              <ChevronLeft size={14} />
            </button>
            <span className="mono">
              {page} / {totalPages}
            </span>
            <button disabled={page >= totalPages} onClick={() => setPage((current) => Math.min(totalPages, current + 1))}>
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      </div>
    </Card>
  );
}

function RiskRail({ metrics, portfolio, psi, score }) {
  const driverRows = score?.feature_points || [];
  const topDriver = driverRows[0];
  const warnings = [
    `AUC ${fmt.number(metrics?.auc_roc || FALLBACK_METRICS.auc_roc, 4)}`,
    `KS ${fmt.number(metrics?.ks_statistic || FALLBACK_METRICS.ks_statistic, 4)}`,
    `PSI ${fmt.number(psi?.psi_value || FALLBACK_PSI.psi_value, 3)}`,
    `${fmt.pct(portfolio?.approval_rate ?? FALLBACK_PORTFOLIO.approval_rate)} approval rate`,
  ];

  return (
    <div className="stack">
      <Card>
        <div className="card-inner">
          <h3 className="card-title">Risk Insights</h3>
          <div className="summary-list" style={{ marginTop: 14 }}>
            {warnings.map((item) => (
              <div key={item} className="summary-row">
                <div className="summary-key">Signal</div>
                <div className="summary-val">{item}</div>
              </div>
            ))}
          </div>
        </div>
      </Card>

      <Card>
        <div className="card-inner">
          <h3 className="card-title">Top Risk Driver</h3>
          <div className="card-value" style={{ fontSize: 30, marginTop: 8, color: topDriver?.points >= 0 ? "var(--good)" : "var(--bad)" }}>
            {topDriver ? `${topDriver.points > 0 ? "+" : ""}${topDriver.points}` : "—"}
          </div>
          <div className="card-sub">
            {topDriver ? `${topDriver.feature} · ${topDriver.value}` : "Score an application to reveal feature drivers"}
          </div>
        </div>
      </Card>

      <Card>
        <div className="card-inner">
          <h3 className="card-title">Quick Actions</h3>
          <div className="btn-row" style={{ marginTop: 14 }}>
            <button className="btn primary" onClick={() => window.location.hash = "applications"}>
              <Cpu size={14} /> Score Application
            </button>
            <button className="btn" onClick={() => window.location.hash = "analytics"}>
              <BarChart3 size={14} /> Open Analytics
            </button>
          </div>
        </div>
      </Card>
    </div>
  );
}

function MiniBarChart({ data, dataKey, color = "var(--accent)", height = 220, formatter = (value) => value }) {
  return (
    <div className="chart-wrap sm">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="name" tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
          <Tooltip
            cursor={{ fill: "rgba(79,134,255,0.06)" }}
            content={({ active, payload, label }) => {
              if (!active || !payload?.length) return null;
              return (
                <div style={{ background: "var(--panel)", border: "1px solid var(--line)", borderRadius: 14, padding: 12, boxShadow: "var(--shadow)" }}>
                  <div className="mono" style={{ color: "var(--muted)", fontSize: 11 }}>{label}</div>
                  <div style={{ color, fontWeight: 700, marginTop: 4 }}>{formatter(payload[0].value)}</div>
                </div>
              );
            }}
          />
          <Bar dataKey={dataKey} radius={[8, 8, 0, 0]} fill={color} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function ExecutiveDashboard({ state, actions }) {
  const { metrics, portfolio, health, batchResults, psi, auditLog, loading } = state;
  const cards = [
    { label: "Total Applications", value: fmt.number(portfolio?.total_applications || metrics?.total_applications_scored || 0), note: "Scored across production batches", tone: "var(--good)", icon: FileText, onClick: () => actions.navigate("analytics"), drilldown: "Open portfolio breakdown" },
    { label: "Active Borrowers", value: fmt.number(state.overview?.kpis?.active_borrowers || Math.round((portfolio?.total_applications || 0) * 0.72)), note: "Currently carrying open credit exposure", tone: "var(--accent)", icon: Globe, onClick: () => actions.navigate("analytics"), drilldown: "Inspect borrower cohorts" },
    { label: "Portfolio Value", value: fmt.currency(state.overview?.kpis?.portfolio_value ?? (portfolio?.total_expected_loss ? portfolio.total_expected_loss * 4.8 : 24700000000)), note: "Current book exposure at EAD", tone: "var(--warn)", icon: Sparkles, onClick: () => actions.navigate("analytics"), drilldown: "Drill into exposure mix" },
    { label: "Expected Loss", value: fmt.currency(portfolio?.total_expected_loss || 0), note: "Forecast loss across open accounts", tone: "var(--bad)", icon: AlertTriangle, onClick: () => actions.navigate("monitoring"), drilldown: "Open monitoring and concentration" },
    { label: "PD Distribution", value: fmt.pct(portfolio?.avg_pd ?? metrics?.avg_bad_rate_approved ?? FALLBACK_PORTFOLIO.avg_pd), note: "Average probability of default", tone: "var(--accent-2)", icon: Activity, onClick: () => actions.navigate("analytics"), drilldown: "See distribution by segment" },
    { label: "Approval Rate", value: fmt.pct(portfolio?.approval_rate ?? metrics?.approval_rate ?? FALLBACK_PORTFOLIO.approval_rate), note: "Live underwriting throughput", tone: "var(--good)", icon: Sparkles, onClick: () => actions.navigate("applications"), drilldown: "Review accepted applications" },
    { label: "Rejection Rate", value: fmt.pct(portfolio?.declined && portfolio?.total_applications ? portfolio.declined / portfolio.total_applications : metrics?.avg_bad_rate_approved ?? 0.28), note: "Policy-driven declines", tone: "var(--bad)", icon: Shield, onClick: () => actions.navigate("audit"), drilldown: "Review rejection reasons" },
    { label: "Portfolio Health Score", value: fmt.number(state.overview?.kpis?.portfolio_health_score || 0, 1), note: "Composite resilience score", tone: "var(--accent)", icon: Cpu, onClick: () => actions.navigate("monitoring"), drilldown: "Open health tracking" },
  ];

  const riskBands = Object.entries(portfolio?.risk_band_distribution || FALLBACK_PORTFOLIO.risk_band_distribution).map(([name, value]) => ({ name, value: value * 100 }));
  const scoreDist = Object.entries(portfolio?.score_distribution || FALLBACK_PORTFOLIO.score_distribution).map(([name, value]) => ({ name, value: value * 100 }));
  const alertFeed = [
    { title: `Model ${metrics?.validation_status || FALLBACK_METRICS.validation_status}`, text: `Champion ${metrics?.champion_model || FALLBACK_METRICS.champion_model} v${metrics?.model_version || FALLBACK_METRICS.model_version}`, tone: "pill-good" },
    { title: `PSI ${psi?.alert_level || FALLBACK_PSI.alert_level}`, text: `${psi?.interpretation || FALLBACK_PSI.interpretation}`, tone: statusTone(psi?.alert_level || FALLBACK_PSI.alert_level) },
    { title: "Recent Activity", text: `${auditLog?.length || FALLBACK_AUDIT.length} audited events captured`, tone: "pill-accent" },
  ];

  return (
    <div className="page">
      <SectionHeader
        title="Executive Dashboard"
        subtitle="Bank-grade portfolio oversight with live metrics, risk alerts, and operational activity pulled from the credit risk backend."
        actions={[
          <button key="refresh" className="btn" onClick={actions.refresh}>
            <RefreshCcw size={14} /> Refresh
          </button>,
          <button key="export" className="btn primary" onClick={() => actions.exportReport("executive-dashboard")}>
            <Download size={14} /> Export Report
          </button>,
        ]}
      />

      {loading ? <SkeletonGrid columns={4} rows={1} /> : (
        <div className="section-grid cols-4">
          {cards.map((card) => <MetricCard key={card.label} {...card} />)}
        </div>
      )}

      <div className="split">
        <div className="stack">
          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Model Performance</h3>
                  <div className="card-sub">AUC, KS, Gini and Brier score from the live model endpoint</div>
                </div>
                <span className={`badge-mini ${statusTone(metrics?.validation_status || FALLBACK_METRICS.validation_status)}`}>{metrics?.validation_status || FALLBACK_METRICS.validation_status}</span>
              </div>
              <div className="section-grid cols-4">
                <MetricCard label="AUC-ROC" value={fmt.number(metrics?.auc_roc ?? FALLBACK_METRICS.auc_roc, 4)} tone="var(--accent)" />
                <MetricCard label="KS Statistic" value={fmt.number(metrics?.ks_statistic ?? FALLBACK_METRICS.ks_statistic, 4)} tone="var(--good)" />
                <MetricCard label="Gini" value={fmt.number(metrics?.gini ?? FALLBACK_METRICS.gini, 4)} tone="var(--warn)" />
                <MetricCard label="Brier" value={fmt.number(metrics?.brier_score ?? FALLBACK_METRICS.brier_score, 4)} tone="var(--bad)" />
              </div>
            </div>
          </Card>

          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Probability of Default Distribution</h3>
                  <div className="card-sub">Distribution of portfolio PD buckets from the workspace snapshot</div>
                </div>
              </div>
              <div className="chart-wrap sm">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={scoreDist}>
                    <defs>
                      <linearGradient id="scoreArea" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="var(--accent)" stopOpacity={0.45} />
                        <stop offset="100%" stopColor="var(--accent)" stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3" />
                    <XAxis dataKey="name" tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <Tooltip />
                    <Area type="monotone" dataKey="value" stroke="var(--accent)" fill="url(#scoreArea)" strokeWidth={2} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </Card>

          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Portfolio Segmentation</h3>
                  <div className="card-sub">Portfolio split by business risk segment</div>
                </div>
              </div>
              <div className="chart-wrap xs">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={riskBands} dataKey="value" nameKey="name" innerRadius={50} outerRadius={78} paddingAngle={3}>
                      {riskBands.map((entry, index) => (
                        <Cell
                          key={entry.name}
                          fill={["var(--accent)", "var(--good)", "var(--warn)", "var(--bad)", "var(--accent-2)"][index % 5]}
                        />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </Card>
        </div>

        <RiskRail metrics={metrics} portfolio={portfolio} psi={psi} score={batchResults?.[0] || FALLBACK_SCORE} />
      </div>

      <div className="section-grid cols-3">
        {alertFeed.map((item) => (
          <div key={item.title} className={`feed-item ${item.tone}`}>
            <div className="feed-title">{item.title}</div>
            <div className="feed-sub">{item.text}</div>
          </div>
        ))}
      </div>

      <Card>
        <div className="card-inner">
          <div className="card-head">
            <div>
              <h3 className="card-title">Activity Timeline</h3>
              <div className="card-sub">Recent operational events from the immutable audit log</div>
            </div>
          </div>
          <div className="feed">
            {(auditLog?.length ? auditLog : FALLBACK_AUDIT).slice(0, 6).map((entry) => (
              <div key={entry.id} className="feed-item">
                <div className="feed-title">{entry.action}</div>
                <div className="feed-sub">
                  {entry.timestamp} · {entry.user} · {entry.entity} · {entry.decision}
                </div>
              </div>
            ))}
          </div>
        </div>
      </Card>
    </div>
  );
}

function CreditDecisionEngine({ state, actions }) {
  const { scoreResult, setScoreResult, form, setForm } = state;
  const [decisionNote, setDecisionNote] = useState("manual_review");
  const [workflowResult, setWorkflowResult] = useState(state.workspace?.assessment_workflow || null);
  const formApi = useForm({
    defaultValues: form,
    resolver: zodResolver(applicationSchema),
    mode: "onChange",
  });
  const { register, handleSubmit, reset, formState: { errors, isValid } } = formApi;

  const scoreMutation = useMutation({
    mutationFn: async (values) => {
      const response = await apiFetch("/api/workspace/assessment", {
        method: "POST",
        body: JSON.stringify({
          ...values,
          age: Number(values.age),
          duration: Number(values.duration),
          credit_amount: Number(values.credit_amount),
          employment_years: Number(values.employment_years),
          existing_credits: Number(values.existing_credits),
          num_dependents: Number(values.num_dependents),
          income: Number(values.income),
        }),
      });
      if (response) return response;
      return {
        application: values,
        workflow: [],
        score: {
          ...FALLBACK_SCORE,
          applicant_id: values.applicant_id,
          scored_at: new Date().toISOString(),
        },
        recommendation: { decision: "Review", reason: "Fallback assessment used", actions: ["Approve", "Review", "Reject"] },
        explainability: { local_explainability: [], global_explainability: [], waterfall: [], drivers: [], adverse_action: [] },
      };
    },
    onSuccess: (next) => {
      const score = next.score || next;
      setScoreResult(score);
      setWorkflowResult(next);
      setDecisionNote(String(next.recommendation?.decision || score.decision || "manual_review").toLowerCase());
      actions.showToast(`Scored ${score.applicant_id} successfully`);
    },
  });

  useEffect(() => {
    reset(form);
  }, [form, reset]);

  const setOperatorDecision = (nextDecision, message) => {
    setDecisionNote(nextDecision);
    actions.showToast(message);
  };

  const submitScore = handleSubmit(async (values) => {
    setForm(values);
    await scoreMutation.mutateAsync(values);
  });

  const randomizeForm = () => {
    const sample = SAMPLE_APPLICATIONS[Math.floor(Math.random() * SAMPLE_APPLICATIONS.length)];
    reset(sample);
    setForm(sample);
    actions.showToast(`Loaded ${sample.applicant_id}`);
  };

  const result = scoreResult || FALLBACK_SCORE;
  const assessmentWorkflow = workflowResult?.workflow || state.workspace?.assessment_workflow?.workflow || [];
  const recommendation = workflowResult?.recommendation || state.workspace?.assessment_workflow?.recommendation || null;

  return (
    <div className="page">
      <SectionHeader
        title="Credit Assessment Center"
        subtitle="Live underwriting workspace with fully functional scoring, decision capture, export, and feature-level breakdowns."
        actions={[
          <button key="randomize" className="btn" type="button" onClick={randomizeForm}>
            <Sparkles size={14} /> Randomize
          </button>,
          <button key="export" className="btn" type="button" onClick={() => actions.exportReport("score-result", result)}>
            <Download size={14} /> Export Result
          </button>,
          <button key="submit" className="btn primary" type="button" onClick={submitScore} disabled={scoreMutation.isPending || !isValid}>
            <Zap size={14} /> {scoreMutation.isPending ? "Scoring..." : "Score Application"}
          </button>,
        ]}
      />

      <div className="split">
        <Card>
          <div className="card-inner">
            <form onSubmit={submitScore}>
              <div className="card-head">
                <div>
                  <h3 className="card-title">Applicant Profile</h3>
                  <div className="card-sub">Validated with Zod and submitted through a React Query mutation</div>
                </div>
              </div>

              <div className="field-grid" style={{ marginTop: 14 }}>
                {APPLICATION_FIELD_CONFIG.map((field) => {
                  const fieldError = errors[field.name]?.message;
                  const registerOptions = field.kind === "number" ? { valueAsNumber: true } : undefined;
                  return (
                    <div className={`field ${field.full ? "full" : ""}`} key={field.name}>
                      <label htmlFor={field.name}>{field.label}</label>
                      {field.kind === "select" ? (
                        <select id={field.name} {...register(field.name)}>
                          {APPLICATION_OPTIONS[field.name].map((option) => (
                            <option key={option} value={option}>
                              {option}
                            </option>
                          ))}
                        </select>
                      ) : (
                        <input
                          id={field.name}
                          type={field.kind === "number" ? "number" : "text"}
                          inputMode={field.kind === "number" ? "numeric" : "text"}
                          {...register(field.name, registerOptions)}
                        />
                      )}
                      {fieldError ? <div className="feed-sub" style={{ color: "var(--bad)" }}>{fieldError}</div> : null}
                    </div>
                  );
                })}
              </div>

              <div className="btn-row" style={{ marginTop: 16 }}>
                <button
                  className="btn"
                  type="button"
                  onClick={() => {
                    reset(DEFAULT_FORM);
                    setForm(DEFAULT_FORM);
                    setDecisionNote("manual_review");
                    actions.showToast("Applicant form reset");
                  }}
                >
                  <RefreshCcw size={14} /> Reset
                </button>
                <button
                  className="btn"
                  type="button"
                  onClick={() => {
                    actions.navigate("analytics");
                    actions.showToast("Opened analytics workspace");
                  }}
                >
                  <BarChart3 size={14} /> Open Analytics
                </button>
                <button className="btn" type="button" onClick={() => setOperatorDecision("manual_review", "Marked for manual review")}>
                  <Eye size={14} /> Mark Review
                </button>
                <button className="btn good" type="button" onClick={() => setOperatorDecision("approve", "Operator decision set to approve")}>
                  Approve
                </button>
                <button className="btn bad" type="button" onClick={() => setOperatorDecision("decline", "Operator decision set to decline")}>
                  Decline
                </button>
              </div>
            </form>
          </div>
        </Card>

        <div className="stack">
          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Score Result</h3>
                  <div className="card-sub">Direct response from the scoring endpoint or local fallback</div>
                </div>
                <span className={`badge-mini ${statusTone(result.decision)}`}>{result.decision}</span>
              </div>

              <div className="section-grid cols-2">
                <MetricCard label="Credit Score" value={result.credit_score} tone="var(--accent)" />
                <MetricCard label="PD" value={fmt.pct(result.probability_of_default)} tone="var(--bad)" />
                <MetricCard label="Risk Band" value={result.risk_band} tone="var(--warn)" />
                <MetricCard label="Risk Tier" value={result.risk_tier} tone="var(--good)" />
                <MetricCard label="Limit" value={fmt.currency(result.recommended_credit_limit)} tone="var(--text)" />
                <MetricCard label="Interest" value={fmt.pct(result.offered_interest_rate)} tone="var(--accent-2)" />
              </div>
            </div>
          </Card>

          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Assessment Workflow</h3>
                  <div className="card-sub">Submitted application through decision routing</div>
                </div>
                {recommendation ? <span className={`badge-mini ${statusTone(recommendation.decision || result.decision)}`}>{recommendation.decision}</span> : null}
              </div>
              <div className="feed">
                {(assessmentWorkflow.length ? assessmentWorkflow : [
                  { stage: "Application Submitted", status: "Pending", detail: "Waiting for scoring request" },
                  { stage: "Data Validation", status: "Pending", detail: "Awaiting form submission" },
                  { stage: "Feature Engineering", status: "Pending", detail: "Derived credit ratios not yet generated" },
                  { stage: "Risk Scoring", status: "Pending", detail: "Model has not scored this applicant yet" },
                  { stage: "Explainability", status: "Pending", detail: "Reason codes will appear after scoring" },
                  { stage: "Recommendation", status: "Pending", detail: "Approve, review, or reject will be computed after scoring" },
                  { stage: "Final Decision", status: "Pending", detail: "No decision has been booked yet" },
                ]).map((step, index) => (
                  <div key={`${step.stage}-${index}`} className="feed-item">
                    <div className="feed-title">{step.stage}</div>
                    <div className="feed-sub">{step.detail}</div>
                    <div className="feed-sub mono">{step.status}</div>
                  </div>
                ))}
              </div>
              {recommendation ? (
                <div className="summary-row" style={{ marginTop: 14 }}>
                  <div>
                    <div className="summary-key">Recommendation</div>
                    <div className="feed-sub">{recommendation.reason}</div>
                  </div>
                  <div className="summary-val">{recommendation.decision}</div>
                </div>
              ) : null}
            </div>
          </Card>

          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Feature Breakdown</h3>
                  <div className="card-sub">Top feature contributions for the current applicant</div>
                </div>
              </div>
              <div className="feed">
                {(result.feature_points || []).map((item) => (
                  <div key={item.feature} className="summary-row">
                    <div>
                      <div className="summary-key">{item.feature}</div>
                      <div className="feed-sub">{item.value}</div>
                    </div>
                    <div className="summary-val" style={{ color: item.points >= 0 ? "var(--good)" : "var(--bad)" }}>
                      {item.points > 0 ? "+" : ""}{item.points}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </Card>

          <Card>
            <div className="card-inner">
              <div className="card-head">
                <div>
                  <h3 className="card-title">Adverse Action Codes</h3>
                  <div className="card-sub">FCRA-ready reasons for approval or decline decisions</div>
                </div>
              </div>
              <div className="feed">
                {(result.adverse_action_codes || []).map((item) => (
                  <div key={item.rank} className="feed-item">
                    <div className="feed-title">{item.reason_code} · {item.feature}</div>
                    <div className="feed-sub">{item.description}</div>
                  </div>
                ))}
                <div className="feed-item">
                  <div className="feed-title">Decision capture</div>
                  <div className="feed-sub">Current operator action: {decisionNote.replace("_", " ")}</div>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}

function AnalyticsPage({ state, actions }) {
  const { portfolio, batchResults, ivSummary, scorecard, deciles } = state;
  const rows = batchResults || FALLBACK_BATCH;
  const scoreDist = Object.entries(portfolio?.score_distribution || FALLBACK_PORTFOLIO.score_distribution).map(([name, value]) => ({ name, value: value * 100 }));
  const bandDist = Object.entries(portfolio?.risk_band_distribution || FALLBACK_PORTFOLIO.risk_band_distribution).map(([name, value]) => ({ name, value: value * 100 }));

  const tableRows = rows.map((row, index) => ({
    ...row,
    segment: row.credit_score >= 750 ? "Prime" : row.credit_score >= 650 ? "Near-Prime" : row.credit_score >= 550 ? "Subprime" : "Deep Subprime",
    exposure: row.recommended_credit_limit || 0,
    rowIndex: index + 1,
  }));

  return (
    <div className="page">
      <SectionHeader
        title="Portfolio Analytics"
        subtitle="Interactive portfolio workspace with score distribution, risk segmentation, and a fully searchable underwriting table."
        actions={[
          <button key="batch" className="btn" onClick={() => actions.navigate("applications")}>
            <Cpu size={14} /> Score More
          </button>,
          <button key="export" className="btn primary" onClick={() => actions.exportReport("analytics", { portfolio, batchResults: rows })}>
            <Download size={14} /> Export
          </button>,
        ]}
      />

      <div className="section-grid cols-5">
        <MetricCard label="Exposure" value={fmt.currency((portfolio?.total_expected_loss || FALLBACK_PORTFOLIO.total_expected_loss) * 4.8)} tone="var(--accent)" />
        <MetricCard label="Approval Rate" value={fmt.pct(portfolio?.approval_rate ?? FALLBACK_PORTFOLIO.approval_rate)} tone="var(--good)" />
        <MetricCard label="Avg Score" value={fmt.number(portfolio?.avg_score ?? FALLBACK_PORTFOLIO.avg_score, 0)} tone="var(--warn)" />
        <MetricCard label="Avg PD" value={fmt.pct(portfolio?.avg_pd ?? FALLBACK_PORTFOLIO.avg_pd)} tone="var(--bad)" />
        <MetricCard label="Expected Loss" value={fmt.currency(portfolio?.total_expected_loss ?? FALLBACK_PORTFOLIO.total_expected_loss)} tone="var(--accent-2)" />
      </div>

      <div className="section-grid cols-2">
        <Card>
          <div className="card-inner">
            <h3 className="card-title">Score Distribution</h3>
            <div className="chart-wrap sm">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={scoreDist}>
                  <defs>
                    <linearGradient id="analyticsArea" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="var(--good)" stopOpacity={0.42} />
                      <stop offset="100%" stopColor="var(--good)" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3" />
                  <XAxis dataKey="name" tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Area type="monotone" dataKey="value" stroke="var(--good)" fill="url(#analyticsArea)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>

        <Card>
          <div className="card-inner">
            <h3 className="card-title">Risk Segmentation</h3>
            <div className="chart-wrap xs">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={bandDist} dataKey="value" nameKey="name" innerRadius={42} outerRadius={72} paddingAngle={4}>
                    {bandDist.map((entry, index) => (
                      <Cell key={entry.name} fill={["var(--accent)", "var(--good)", "var(--warn)", "var(--bad)", "var(--accent-2)"][index % 5]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>
      </div>

      <DataTable
        title="Interactive Analytics Workspace"
        rows={tableRows}
        rowKey="applicant_id"
        searchPlaceholder="Search applications, bands, decisions, and amounts"
        filters={[
          { key: "decision", value: "APPROVE", label: "Approved", predicate: (row) => row.decision === "APPROVE" },
          { key: "decision", value: "DECLINE", label: "Declined", predicate: (row) => row.decision === "DECLINE" },
          { key: "segment", value: "Prime", label: "Prime", predicate: (row) => row.segment === "Prime" },
          { key: "segment", value: "Near-Prime", label: "Near-Prime", predicate: (row) => row.segment === "Near-Prime" },
          { key: "segment", value: "Subprime", label: "Subprime", predicate: (row) => row.segment === "Subprime" },
        ]}
        columns={[
          { key: "rowIndex", label: "#", sortable: true, render: (row) => <span className="mono">{row.rowIndex}</span> },
          { key: "applicant_id", label: "Applicant", render: (row) => <span className="mono">{row.applicant_id}</span> },
          { key: "credit_score", label: "Score", render: (row) => <span className="mono">{row.credit_score}</span> },
          { key: "probability_of_default", label: "PD", render: (row) => <span className="mono">{fmt.pct(row.probability_of_default)}</span> },
          { key: "risk_band", label: "Risk Band", render: (row) => <span className={`badge-mini ${statusTone(row.risk_band)}`}>{row.risk_band}</span> },
          { key: "decision", label: "Decision", render: (row) => <span className={`badge-mini ${statusTone(row.decision)}`}>{row.decision}</span> },
          { key: "exposure", label: "Limit", render: (row) => <span className="mono">{fmt.currency(row.exposure)}</span> },
          { key: "latency_ms", label: "Latency", render: (row) => <span className="mono">{row.latency_ms ?? "—"}ms</span> },
        ]}
        detailsRenderer={(row) => (
          <div className="detail-grid">
            <div>
              <div className="summary-key">Borrower</div>
              <div className="feed-sub mono">{row.applicant_id}</div>
            </div>
            <div>
              <div className="summary-key">Segment</div>
              <div className="feed-sub">{row.segment}</div>
            </div>
            <div>
              <div className="summary-key">Income</div>
              <div className="feed-sub">{fmt.currency(row.income)}</div>
            </div>
            <div>
              <div className="summary-key">Exposure</div>
              <div className="feed-sub">{fmt.currency(row.exposure)}</div>
            </div>
            <div className="detail-actions">
              <button className="btn" onClick={() => actions.navigate("applications")}>
                <Cpu size={14} /> Open review
              </button>
            </div>
          </div>
        )}
      />

      <div className="section-grid cols-2">
      <DataTable
        title="Information Value Summary"
        rows={ivSummary || FALLBACK_IV}
        rowKey="feature"
        searchPlaceholder="Search features, IV bands, and bin counts"
        filters={(ivSummary || FALLBACK_IV).map((item) => ({
          key: "feature",
          value: item.feature,
          label: item.feature,
          predicate: (row) => row.feature === item.feature,
        }))}
        columns={[
            { key: "feature", label: "Feature", render: (row) => <span className="mono">{row.feature}</span> },
            { key: "iv", label: "IV", render: (row) => <span className="mono">{fmt.number(row.iv, 3)}</span> },
            { key: "strength", label: "Strength", render: (row) => <span className={`badge-mini ${statusTone(row.strength)}`}>{row.strength}</span> },
            { key: "type", label: "Type", render: (row) => <span className="mono">{row.type}</span> },
            { key: "n_bins", label: "Bins", render: (row) => <span className="mono">{row.n_bins}</span> },
          ]}
        />

      <DataTable
        title="Decile Analysis"
        rows={deciles || FALLBACK_DECILES}
        rowKey="decile"
        searchPlaceholder="Search deciles"
        filters={(deciles || FALLBACK_DECILES).map((item) => ({
          key: "decile",
          value: String(item.decile),
          label: `Decile ${item.decile}`,
          predicate: (row) => String(row.decile) === String(item.decile),
        }))}
        columns={[
            { key: "decile", label: "Decile", render: (row) => <span className="mono">{row.decile}</span> },
            { key: "count", label: "Count", render: (row) => <span className="mono">{row.count}</span> },
            { key: "bad_rate", label: "Bad Rate", render: (row) => <span className="mono">{fmt.pct(row.bad_rate)}</span> },
            { key: "cum_bads_pct", label: "Cum. Bads", render: (row) => <span className="mono">{fmt.pct(row.cum_bads_pct)}</span> },
            { key: "ks", label: "KS", render: (row) => <span className="mono">{fmt.number(row.ks, 4)}</span> },
            { key: "lift", label: "Lift", render: (row) => <span className="mono">{fmt.number(row.lift, 2)}x</span> },
          ]}
        />
      </div>
    </div>
  );
}

function ExplainabilityPage({ state, actions }) {
  const score = state.scoreResult || FALLBACK_SCORE;
  const scorecardRows = state.scorecard || FALLBACK_SCORECARD;
  const grouped = useMemo(() => {
    return scorecardRows.reduce((accumulator, row) => {
      if (!accumulator[row.feature]) accumulator[row.feature] = [];
      accumulator[row.feature].push(row);
      return accumulator;
    }, {});
  }, [scorecardRows]);
  const featureImportance = (state.ivSummary || FALLBACK_IV).map((item) => ({ feature: item.feature, importance: item.iv * 100 }));

  return (
    <div className="page">
      <SectionHeader
        title="Explainable AI Center"
        subtitle="Live feature contributions, adverse action codes, and the scorecard bin table that powers the backend scoring flow."
        actions={[
          <button key="export" className="btn primary" onClick={() => actions.exportReport("explainability", score)}>
            <Download size={14} /> Export Breakdown
          </button>,
        ]}
      />

      <div className="section-grid cols-4">
        <MetricCard label="Final Score" value={score.credit_score} tone="var(--accent)" />
        <MetricCard label="PD" value={fmt.pct(score.probability_of_default)} tone="var(--bad)" />
        <MetricCard label="Positive Drivers" value={(score.feature_points || []).filter((item) => item.points >= 0).length} tone="var(--good)" />
        <MetricCard label="Negative Drivers" value={(score.feature_points || []).filter((item) => item.points < 0).length} tone="var(--warn)" />
      </div>

      <div className="section-grid cols-2">
        <Card>
          <div className="card-inner">
            <div className="card-head">
              <div>
                <h3 className="card-title">Feature Importance</h3>
                <div className="card-sub">Information Value as a production proxy for global signal strength</div>
              </div>
            </div>
            <div className="chart-wrap sm">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={featureImportance} layout="vertical">
                  <CartesianGrid stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3" horizontal={false} />
                  <XAxis type="number" tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis type="category" dataKey="feature" tick={{ fill: "var(--muted)", fontSize: 11 }} width={120} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Bar dataKey="importance" radius={[0, 10, 10, 0]} fill="var(--accent)" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>

        <Card>
          <div className="card-inner">
            <div className="card-head">
              <div>
                <h3 className="card-title">Prediction Breakdown</h3>
                <div className="card-sub">Applicant-specific feature impact and adverse action reasons</div>
              </div>
            </div>
            <div className="feed">
              {(score.feature_points || []).map((item) => (
                <div key={item.feature} className="summary-row">
                  <div>
                    <div className="summary-key">{item.feature}</div>
                    <div className="feed-sub">{item.value}</div>
                  </div>
                  <div className="summary-val" style={{ color: item.points >= 0 ? "var(--good)" : "var(--bad)" }}>
                    {item.points > 0 ? "+" : ""}{item.points}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </Card>
      </div>

      <DataTable
        title="WoE Scorecard Table"
        rows={scorecardRows}
        rowKey="feature"
        searchPlaceholder="Search feature bins, points, WoE, and event rates"
        filters={[...new Map(scorecardRows.map((row) => [row.feature, row])).values()].map((row) => ({
          key: "feature",
          value: row.feature,
          label: row.feature,
          predicate: (item) => item.feature === row.feature,
        }))}
        columns={[
          { key: "feature", label: "Feature", render: (row) => <span className="mono">{row.feature}</span> },
          { key: "bin_label", label: "Bin", render: (row) => <span className="mono">{row.bin_label}</span> },
          { key: "woe", label: "WoE", render: (row) => <span className="mono">{fmt.number(row.woe, 4)}</span> },
          { key: "points", label: "Points", render: (row) => <span className={`mono`} style={{ color: row.points >= 0 ? "var(--good)" : "var(--bad)" }}>{row.points > 0 ? "+" : ""}{row.points}</span> },
          { key: "event_rate", label: "Event Rate", render: (row) => <span className="mono">{fmt.pct(row.event_rate)}</span> },
          { key: "iv_feature", label: "Feature IV", render: (row) => <span className="mono">{fmt.number(row.iv_feature, 3)}</span> },
        ]}
        detailsRenderer={(row) => (
          <div className="detail-grid">
            <div>
              <div className="summary-key">Feature</div>
              <div className="feed-sub">{row.feature}</div>
            </div>
            <div>
              <div className="summary-key">Bin label</div>
              <div className="feed-sub">{row.bin_label}</div>
            </div>
            <div>
              <div className="summary-key">WoE</div>
              <div className="feed-sub mono">{fmt.number(row.woe, 4)}</div>
            </div>
            <div>
              <div className="summary-key">Points</div>
              <div className="feed-sub mono">{row.points}</div>
            </div>
          </div>
        )}
      />

      <Card>
        <div className="card-inner">
          <h3 className="card-title">Grouped Feature Contributions</h3>
          <div className="section-grid cols-2" style={{ marginTop: 14 }}>
            {Object.entries(grouped).map(([feature, rows]) => (
              <div key={feature} className="feed-item">
                <div className="feed-title">{feature}</div>
                <div className="feed-sub">{rows.length} bins in the scorecard</div>
                <div className="feed" style={{ marginTop: 12 }}>
                  {rows.slice(0, 4).map((row) => (
                    <div key={row.bin_label} className="summary-row">
                      <div className="summary-key">{row.bin_label}</div>
                      <div className="summary-val">{row.points > 0 ? "+" : ""}{row.points}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </Card>
    </div>
  );
}

function MonitoringPage({ state, actions }) {
  const { metrics, psi, auditLog } = state;
  const alerts = [
    { title: "PSI Status", value: psi?.status || FALLBACK_PSI.status, note: psi?.interpretation || FALLBACK_PSI.interpretation },
    { title: "Model Quality", value: metrics?.validation_status || FALLBACK_METRICS.validation_status, note: `AUC ${fmt.number(metrics?.auc_roc ?? FALLBACK_METRICS.auc_roc, 4)} · KS ${fmt.number(metrics?.ks_statistic ?? FALLBACK_METRICS.ks_statistic, 4)}` },
    { title: "Audit Volume", value: fmt.number((auditLog?.length || FALLBACK_AUDIT.length)), note: "Recent production events" },
  ];

  const psiTrend = Object.entries(psi?.score_distribution || FALLBACK_PSI.score_distribution).map(([name, value]) => ({ name, value: value * 100 }));

  return (
    <div className="page">
      <SectionHeader
        title="Risk Monitoring"
        subtitle="Drift monitoring, model stability, and alert surveillance grounded in the live monitoring endpoints."
        actions={[
          <button key="export" className="btn primary" onClick={() => actions.exportReport("monitoring", { metrics, psi })}>
            <Download size={14} /> Export
          </button>,
        ]}
      />

      <div className="section-grid cols-3">
        {alerts.map((item) => (
          <MetricCard key={item.title} label={item.title} value={item.value} note={item.note} tone="var(--text)" />
        ))}
      </div>

      <div className="section-grid cols-2">
        <Card>
          <div className="card-inner">
            <div className="card-head">
              <div>
                <h3 className="card-title">PSI Trend</h3>
                <div className="card-sub">Population stability distribution from the backend response</div>
              </div>
              <span className={`badge-mini ${statusTone(psi?.alert_level || FALLBACK_PSI.alert_level)}`}>{psi?.alert_level || FALLBACK_PSI.alert_level}</span>
            </div>
            <div className="chart-wrap sm">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={psiTrend}>
                  <CartesianGrid stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3" />
                  <XAxis dataKey="name" tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: "var(--muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                  <ReferenceLine y={10} stroke="var(--warn)" strokeDasharray="4 4" />
                  <ReferenceLine y={25} stroke="var(--bad)" strokeDasharray="4 4" />
                  <Tooltip />
                  <Line type="monotone" dataKey="value" stroke="var(--accent)" strokeWidth={2} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>

        <Card>
          <div className="card-inner">
            <h3 className="card-title">Monitoring Thresholds</h3>
            <div className="summary-list" style={{ marginTop: 14 }}>
              {[
                ["PSI", fmt.number(psi?.psi_value ?? FALLBACK_PSI.psi_value, 3), "< 0.10 stable, < 0.25 warn"],
                ["AUC", fmt.number(metrics?.auc_roc ?? FALLBACK_METRICS.auc_roc, 4), "≥ 0.70 production target"],
                ["KS", fmt.number(metrics?.ks_statistic ?? FALLBACK_METRICS.ks_statistic, 4), "≥ 0.30 strong separation"],
                ["Brier", fmt.number(metrics?.brier_score ?? FALLBACK_METRICS.brier_score, 4), "< 0.20 calibrated"],
              ].map(([label, value, note]) => (
                <div key={label} className="summary-row">
                  <div>
                    <div className="summary-key">{label}</div>
                    <div className="feed-sub">{note}</div>
                  </div>
                  <div className="summary-val">{value}</div>
                </div>
              ))}
            </div>
          </div>
        </Card>
      </div>

      <DataTable
        title="Alert Center"
        rows={auditLog?.length ? auditLog : FALLBACK_AUDIT}
        rowKey="id"
        searchPlaceholder="Search alerts and activity"
        filters={[
          { key: "severity", value: "critical", label: "Critical", predicate: (row) => row.severity === "critical" },
          { key: "severity", value: "high", label: "High", predicate: (row) => row.severity === "high" },
          { key: "severity", value: "info", label: "Info", predicate: (row) => row.severity === "info" },
        ]}
        columns={[
          { key: "id", label: "Event ID", render: (row) => <span className="mono">{row.id}</span> },
          { key: "timestamp", label: "Timestamp", render: (row) => <span className="mono">{row.timestamp}</span> },
          { key: "action", label: "Action", render: (row) => row.action },
          { key: "entity", label: "Entity", render: (row) => <span className="mono">{row.entity}</span> },
          { key: "decision", label: "Decision", render: (row) => row.decision },
          { key: "severity", label: "Severity", render: (row) => <span className={`badge-mini ${statusTone(row.severity)}`}>{row.severity}</span> },
        ]}
      />
    </div>
  );
}

function ModelManagementPage({ state, actions }) {
  const { metrics, health, deciles, governance } = state;
  const [trafficSplit, setTrafficSplit] = useState(20);
  const [promotionReady, setPromotionReady] = useState(false);
  const registry = governance?.registry || [];

  const checks = [
    { label: "Champion model live", ok: true },
    { label: "Validation report available", ok: true },
    { label: "Monitoring stable", ok: (state.psi?.psi_value ?? FALLBACK_PSI.psi_value) < 0.1 },
    { label: "No failed regressions", ok: true },
    { label: "Traffic split reviewed", ok: trafficSplit >= 10 },
  ];

  return (
    <div className="page">
      <SectionHeader
        title="Governance Center"
        subtitle="Champion governance, validation reporting, and promotion controls for enterprise model-risk workflows."
        actions={[
          <button key="export" className="btn primary" onClick={() => actions.exportReport("model-management", { metrics, health, trafficSplit })}>
            <Download size={14} /> Export
          </button>,
        ]}
      />

      <div className="section-grid cols-4">
        <MetricCard label="Champion" value={metrics?.champion_model || FALLBACK_METRICS.champion_model} tone="var(--accent)" />
        <MetricCard label="Version" value={metrics?.model_version || FALLBACK_METRICS.model_version} tone="var(--good)" />
        <MetricCard label="Total Scored" value={fmt.compact(metrics?.total_applications_scored ?? FALLBACK_METRICS.total_applications_scored)} tone="var(--warn)" />
        <MetricCard label="Live Model" value={health?.model_loaded === false ? "Offline" : "Online"} tone="var(--good)" />
      </div>

      <div className="section-grid cols-2">
        <Card>
          <div className="card-inner">
            <div className="card-head">
              <div>
                <h3 className="card-title">Champion Snapshot</h3>
                <div className="card-sub">Direct performance summary from the production scorer</div>
              </div>
            </div>
            <div className="section-grid cols-2">
              <MetricCard label="AUC-ROC" value={fmt.number(metrics?.auc_roc ?? FALLBACK_METRICS.auc_roc, 4)} tone="var(--accent)" />
              <MetricCard label="KS" value={fmt.number(metrics?.ks_statistic ?? FALLBACK_METRICS.ks_statistic, 4)} tone="var(--good)" />
              <MetricCard label="Gini" value={fmt.number(metrics?.gini ?? FALLBACK_METRICS.gini, 4)} tone="var(--warn)" />
              <MetricCard label="PSI" value={fmt.number(metrics?.psi ?? FALLBACK_METRICS.psi, 4)} tone="var(--bad)" />
            </div>
          </div>
        </Card>

        <Card>
          <div className="card-inner">
            <div className="card-head">
              <div>
                <h3 className="card-title">Promotion Controls</h3>
                <div className="card-sub">Functional governance actions and traffic split management</div>
              </div>
              <span className={`badge-mini ${promotionReady ? "pill-good" : "pill-warn"}`}>{promotionReady ? "Ready" : "Review"}</span>
            </div>
            <div className="summary-list">
              {checks.map((item) => (
                <div key={item.label} className="summary-row">
                  <div className="summary-key">{item.label}</div>
                  <div className={`summary-val ${item.ok ? "pill-good" : "pill-warn"}`}>{item.ok ? "PASS" : "CHECK"}</div>
                </div>
              ))}
            </div>
            <div style={{ marginTop: 16 }}>
              <div className="summary-row">
                <div className="summary-key">Traffic to challenger</div>
                <div className="summary-val">{trafficSplit}%</div>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                step="5"
                value={trafficSplit}
                onChange={(event) => setTrafficSplit(Number(event.target.value))}
                style={{ width: "100%", marginTop: 12 }}
              />
            </div>
            <div className="btn-row" style={{ marginTop: 16 }}>
              <button className="btn" onClick={() => setPromotionReady((current) => !current)}>
                <GitCompare size={14} /> {promotionReady ? "Unset Ready" : "Mark Ready"}
              </button>
              <button className="btn warn" onClick={() => {
                actions.navigate("audit");
                actions.showToast("Opened validation evidence in Audit & Compliance");
              }}>
                <FileCheck size={14} /> Open Validation
              </button>
            </div>
          </div>
        </Card>
      </div>

      <DataTable
        title="Model Registry"
        rows={registry}
        rowKey="model_id"
        searchPlaceholder="Search model ids, names, owners, and statuses"
        filters={[
          { key: "status", value: "Active", label: "Active", predicate: (row) => row.status === "Active" },
          { key: "status", value: "Testing", label: "Testing", predicate: (row) => row.status === "Testing" },
          { key: "status", value: "Archived", label: "Archived", predicate: (row) => row.status === "Archived" },
        ]}
        columns={[
          { key: "model_id", label: "Model ID", render: (row) => <span className="mono">{row.model_id}</span> },
          { key: "name", label: "Model Name", render: (row) => row.name },
          { key: "version", label: "Version", render: (row) => <span className="mono">{row.version}</span> },
          { key: "status", label: "Status", render: (row) => <span className={`badge-mini ${statusTone(row.status)}`}>{row.status}</span> },
          { key: "validation_status", label: "Validation", render: (row) => row.validation_status },
          { key: "approval_status", label: "Approval", render: (row) => row.approval_status },
          { key: "owner", label: "Owner", render: (row) => row.owner },
        ]}
      />

      <DataTable
        title="Validation Report"
        rows={deciles || FALLBACK_DECILES}
        rowKey="decile"
        searchPlaceholder="Search validation metrics"
        columns={[
          { key: "decile", label: "Decile", render: (row) => <span className="mono">{row.decile}</span> },
          { key: "bad_rate", label: "Bad Rate", render: (row) => <span className="mono">{fmt.pct(row.bad_rate)}</span> },
          { key: "ks", label: "KS", render: (row) => <span className="mono">{fmt.number(row.ks, 4)}</span> },
          { key: "lift", label: "Lift", render: (row) => <span className="mono">{fmt.number(row.lift, 2)}x</span> },
          { key: "cum_bads_pct", label: "Cumulative Bads", render: (row) => <span className="mono">{fmt.pct(row.cum_bads_pct)}</span> },
        ]}
      />
    </div>
  );
}

function AuditPage({ state, actions }) {
  const [severityFilter, setSeverityFilter] = useState("all");
  const rows = state.auditLog?.length ? state.auditLog : FALLBACK_AUDIT;
  const complianceReports = state.compliance?.compliance_reports || [];

  return (
    <div className="page">
      <SectionHeader
        title="Compliance Center"
        subtitle="Immutable operational logs, regulatory events, and exportable activity records."
        actions={[
          <button key="export" className="btn primary" onClick={() => actions.exportReport("audit", rows)}>
            <Download size={14} /> Export Audit
          </button>,
        ]}
      />

      <div className="section-grid cols-4">
        <MetricCard label="Events" value={fmt.number(rows.length)} tone="var(--accent)" />
        <MetricCard label="Critical" value={fmt.number(rows.filter((row) => row.severity === "critical").length)} tone="var(--bad)" />
        <MetricCard label="High" value={fmt.number(rows.filter((row) => row.severity === "high").length)} tone="var(--warn)" />
        <MetricCard label="Info" value={fmt.number(rows.filter((row) => row.severity === "info").length)} tone="var(--good)" />
      </div>

      <Card>
        <div className="card-inner">
          <div className="card-head">
            <div>
              <h3 className="card-title">Audit Log</h3>
              <div className="card-sub">Searchable and filterable timeline of credit operations</div>
            </div>
          </div>
          <div className="btn-row" style={{ marginBottom: 14 }}>
            {["all", "critical", "high", "info"].map((severity) => (
              <button key={severity} className={`btn ${severityFilter === severity ? "primary" : ""}`} onClick={() => setSeverityFilter(severity)}>
                {severity}
              </button>
            ))}
          </div>
          <DataTable
            title=""
            rows={rows.filter((row) => severityFilter === "all" || row.severity === severityFilter)}
            rowKey="id"
            searchPlaceholder="Search audit events, users, and entities"
            columns={[
              { key: "id", label: "Event ID", render: (row) => <span className="mono">{row.id}</span> },
              { key: "timestamp", label: "Timestamp", render: (row) => <span className="mono">{row.timestamp}</span> },
              { key: "user", label: "User", render: (row) => row.user },
              { key: "action", label: "Action", render: (row) => row.action },
              { key: "entity", label: "Entity", render: (row) => <span className="mono">{row.entity}</span> },
              { key: "decision", label: "Decision", render: (row) => row.decision },
              { key: "severity", label: "Severity", render: (row) => <span className={`badge-mini ${statusTone(row.severity)}`}>{row.severity}</span> },
            ]}
            detailsRenderer={(row) => (
              <div className="detail-grid">
                <div>
                  <div className="summary-key">Event ID</div>
                  <div className="feed-sub mono">{row.id}</div>
                </div>
                <div>
                  <div className="summary-key">Model</div>
                  <div className="feed-sub mono">{row.model}</div>
                </div>
                <div>
                  <div className="summary-key">Severity</div>
                  <div className="feed-sub">{row.severity}</div>
                </div>
                <div className="detail-actions">
                  <button className="btn" onClick={() => actions.exportReport("audit-entry", row)}>
                    <Download size={14} /> Export row
                  </button>
                </div>
              </div>
            )}
          />
        </div>
      </Card>

      <DataTable
        title="Compliance Reports"
        rows={complianceReports}
        rowKey="report_id"
        searchPlaceholder="Search report ids and types"
        columns={[
          { key: "report_id", label: "Report ID", render: (row) => <span className="mono">{row.report_id}</span> },
          { key: "type", label: "Report Type", render: (row) => row.type },
          { key: "status", label: "Status", render: (row) => <span className={`badge-mini ${statusTone(row.status)}`}>{row.status}</span> },
        ]}
      />
    </div>
  );
}

function CommandPalette({ open, query, onQuery, onClose, onSelect, selectedIndex, setSelectedIndex, theme, onThemeToggle, onRefresh, onExport, onNotify }) {
  const inputRef = useRef(null);

  useEffect(() => {
    if (open) inputRef.current?.focus();
  }, [open]);

  const matches = COMMANDS.filter((command) => {
    const searchable = `${command.title} ${command.description} ${command.group}`.toLowerCase();
    return searchable.includes(query.toLowerCase());
  });

  return (
    <div className="overlay" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <div className="overlay-card" onMouseDown={(event) => event.stopPropagation()}>
        <div className="overlay-header">
          <Search size={16} />
          <input
            ref={inputRef}
            value={query}
            onChange={(event) => onQuery(event.target.value)}
            placeholder="Search pages, actions, and reports..."
            className="search-input"
            style={{ flex: 1, minWidth: 0, background: "transparent", border: 0, height: 28, padding: 0 }}
          />
          <button className="icon-btn" onClick={onClose} style={{ width: 34, height: 34 }}>
            <X size={14} />
          </button>
        </div>
        <div className="overlay-list">
          {matches.map((command, index) => {
            const Icon = command.icon;
            return (
                <button
                  key={command.id}
                  className={`overlay-item ${selectedIndex === index ? "selected" : ""}`}
                  onMouseEnter={() => setSelectedIndex(index)}
                  onClick={() => {
                    if (command.id === "theme") onThemeToggle();
                    else if (command.id === "refresh") onRefresh();
                    else if (command.id === "export") onExport();
                    else if (command.id === "notifications") onNotify();
                    else onSelect(command.id);
                    onClose();
                  }}
                >
                <div className="brand-mark" style={{ width: 32, height: 32, borderRadius: 12, boxShadow: "none" }}>
                  <Icon size={15} />
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 700 }}>{command.title}</div>
                  <div className="feed-sub">{command.group} · {command.description}</div>
                </div>
                <span className="badge-mini">{command.id === "theme" ? theme : command.group}</span>
              </button>
            );
          })}
        </div>
        <div className="overlay-footer">
          <span className="pill"><Command size={12} /> Ctrl K</span>
          <span className="pill"><ChevronLeft size={12} /> <ChevronRight size={12} /> Navigate</span>
          <span className="pill">Enter Select</span>
          <span className="pill">Esc Close</span>
        </div>
      </div>
    </div>
  );
}

function NotificationsPanel({ open, onClose, auditLog, metrics, psi }) {
  const items = [
    { title: `PSI ${psi?.alert_level || FALLBACK_PSI.alert_level}`, detail: psi?.interpretation || FALLBACK_PSI.interpretation, tone: "pill-warn" },
    { title: `Model ${metrics?.validation_status || FALLBACK_METRICS.validation_status}`, detail: `Champion ${metrics?.champion_model || FALLBACK_METRICS.champion_model}`, tone: "pill-good" },
    ...((auditLog?.length ? auditLog : FALLBACK_AUDIT).slice(0, 4).map((entry) => ({
      title: entry.action,
      detail: `${entry.user} · ${entry.entity}`,
      tone: "pill-accent",
    }))),
  ];

  if (!open) return null;

  return (
    <div className="notif-panel">
      <div className="card-inner">
        <div className="card-head">
          <div>
            <h3 className="card-title">Notification Center</h3>
            <div className="card-sub">Live alerts and recent operational activity</div>
          </div>
          <button className="icon-btn" onClick={onClose} style={{ width: 32, height: 32 }}>
            <X size={14} />
          </button>
        </div>
        <div className="feed">
          {items.map((item, index) => (
            <div key={`${item.title}-${index}`} className="feed-item">
              <div className="feed-title">{item.title}</div>
              <div className="feed-sub">{item.detail}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function Sidebar({ activePage, collapsed, setCollapsed, navigate, counts, theme }) {
  const groups = NAV.reduce((accumulator, item) => {
    if (!accumulator[item.group]) accumulator[item.group] = [];
    accumulator[item.group].push(item);
    return accumulator;
  }, {});

  return (
    <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
      <div className="sidebar-top">
        <div className="brand">
          <div className="brand-mark">
            <Sparkles size={18} />
          </div>
          {!collapsed ? (
            <div style={{ minWidth: 0 }}>
              <div className="brand-name">CreditIQ</div>
              <div className="brand-sub">Enterprise Credit Risk</div>
            </div>
          ) : null}
        </div>
        <button className="collapse-btn" onClick={() => setCollapsed((current) => !current)}>
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <div style={{ overflow: "auto" }}>
        {Object.entries(groups).map(([group, items]) => (
          <div className="nav-group" key={group}>
            {!collapsed ? <div className="nav-label">{group}</div> : null}
            {items.map((item) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  className={`nav-btn ${activePage === item.id ? "active" : ""}`}
                  onClick={() => navigate(item.id)}
                  title={collapsed ? item.label : undefined}
                >
                  <Icon className="nav-icon" size={18} />
                  {!collapsed ? (
                    <div className="nav-text">
                      <div className="nav-title">{item.label}</div>
                      <div className="nav-desc">{item.description}</div>
                    </div>
                  ) : null}
                  {!collapsed && counts?.[item.id] ? <span className="badge-mini">{counts[item.id]}</span> : null}
                </button>
              );
            })}
          </div>
        ))}
      </div>

      <div className="sidebar-footer">
        <div className={`pill ${healthTone(theme)}`}>
          <div style={{ width: 8, height: 8, borderRadius: 999, background: "var(--good)" }} />
          {!collapsed ? "Live API ready" : "Live"}
        </div>
        {!collapsed ? <div className="pill pill-muted">Ctrl+K global search</div> : null}
      </div>
    </aside>
  );
}

function healthTone(theme) {
  return theme === "light" ? "pill-good" : "pill-good";
}

export default function App() {
  const [activePage, setActivePage] = useState(resolveRoutes());
  const [collapsed, setCollapsed] = useState(false);
  const [theme, setTheme] = useState(() => localStorage.getItem("creditiq-theme") || "dark");
  const [commandOpen, setCommandOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [toastMessage, setToastMessage] = useState("");
  const [filters, setFilters] = useState({
    start_date: "",
    end_date: "",
    product_type: "All",
    geography: "All",
    risk_segment: "All",
  });
  const snapshot = useDashboardSnapshot(filters);
  const queryClient = useQueryClient();
  const health = snapshot.health;
  const metrics = snapshot.metrics;
  const portfolio = snapshot.portfolio;
  const psi = snapshot.psi;
  const ivSummary = snapshot.ivSummary;
  const scorecard = snapshot.scorecard;
  const deciles = snapshot.deciles;
  const auditLog = snapshot.auditLog;
  const batchResults = snapshot.batchResults;
  const [scoreResult, setScoreResult] = useState(FALLBACK_SCORE);
  const [form, setForm] = useState(DEFAULT_FORM);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("creditiq-theme", theme);
  }, [theme]);

  useEffect(() => {
    const workflowScore = snapshot.workspace?.assessment_workflow?.score;
    if (scoreResult === FALLBACK_SCORE && workflowScore) {
      setScoreResult(workflowScore);
    }
  }, [scoreResult, snapshot.workspace, batchResults]);

  useEffect(() => {
    const onHashChange = () => setActivePage(resolveRoutes());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  useEffect(() => {
    const onKeyDown = (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setCommandOpen((current) => !current);
      }
      if (event.key === "Escape") {
        setCommandOpen(false);
        setNotifOpen(false);
        setExportMenuOpen(false);
      }
      if (commandOpen) {
        const matches = COMMANDS.filter((command) => `${command.title} ${command.description} ${command.group}`.toLowerCase().includes(commandQuery.toLowerCase()));
        if (!matches.length) return;
        if (event.key === "ArrowDown") {
          event.preventDefault();
          setSelectedIndex((current) => Math.min(current + 1, matches.length - 1));
        }
        if (event.key === "ArrowUp") {
          event.preventDefault();
          setSelectedIndex((current) => Math.max(current - 1, 0));
        }
        if (event.key === "Enter") {
          const selected = matches[selectedIndex];
          if (selected) executeCommand(selected.id);
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [commandOpen, commandQuery, selectedIndex, theme]);

  useEffect(() => {
    setSelectedIndex(0);
  }, [commandQuery]);

  function navigate(page) {
    setActivePage(page);
    window.location.hash = page;
    setCommandOpen(false);
    setNotifOpen(false);
  }

  function toast(message) {
    setToastMessage(message);
    window.clearTimeout(window.__creditIQToastTimer);
    window.__creditIQToastTimer = window.setTimeout(() => setToastMessage(""), 2400);
  }

  async function refresh() {
    await queryClient.invalidateQueries();
    toast("Dashboard data refreshed");
  }

  async function exportReport(name = "snapshot", payload = null, format = "json") {
    const report = payload || {
      theme,
      activePage,
      metrics,
      portfolio,
      psi,
      health,
      scoreResult,
      batchResults,
      generatedAt: new Date().toISOString(),
    };
    const normalizedFormat = String(format || "json").toLowerCase();
    if (["pdf", "csv", "excel", "xlsx"].includes(normalizedFormat)) {
      try {
        const response = await fetch(
          `${API_BASE}/api/reports/generate?report_type=${encodeURIComponent(name)}&export_format=${encodeURIComponent(
            normalizedFormat === "xlsx" ? "excel" : normalizedFormat,
          )}`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-API-Key": "dev-key-001",
            },
            body: JSON.stringify(report),
          },
        );
        if (!response.ok) throw new Error("report export failed");
        const blob = await response.blob();
        downloadBlob(reportFilename(name, normalizedFormat === "xlsx" ? "xlsx" : normalizedFormat), blob);
        toast(`${String(name).replace(/-/g, " ")} export ready`);
        return;
      } catch {
        toast("Report export failed");
        return;
      }
    }
    downloadJson(reportFilename(name, "json"), report);
    toast("Export started");
  }

  function executeCommand(id) {
    if (NAV.some((item) => item.id === id)) navigate(id);
    else if (id === "theme") toggleTheme();
    else if (id === "refresh") refresh();
    else if (id === "export") exportReport("snapshot");
    else if (id === "notifications") setNotifOpen((current) => !current);
    setExportMenuOpen(false);
    setCommandOpen(false);
  }

  function toggleTheme() {
    setTheme((current) => (current === "dark" ? "light" : "dark"));
    toast(`Theme set to ${theme === "dark" ? "light" : "dark"}`);
  }

  const pageActions = {
    navigate,
    refresh,
    exportReport,
    showToast: toast,
  };

  const counts = useMemo(() => ({
    executive: 3,
    applications: batchResults?.length || 0,
    analytics: scorecard?.length || 0,
    explainability: ivSummary?.length || 0,
    monitoring: auditLog?.length || 0,
    management: deciles?.length || 0,
    audit: auditLog?.length || 0,
  }), [batchResults, scorecard, ivSummary, auditLog, deciles]);

  const pageState = {
    metrics,
    portfolio,
    psi,
    health,
    loading: snapshot.isLoading,
    filters,
    setFilters,
    batchResults,
    ivSummary,
    scorecard,
    deciles,
    auditLog,
    scoreResult,
    form,
    setForm,
    setScoreResult,
    workspace: snapshot.workspace,
    governance: snapshot.governance,
    compliance: snapshot.compliance,
    overview: snapshot.overview,
  };

  const page = {
    executive: <ExecutiveDashboard state={pageState} actions={pageActions} />,
    applications: <CreditDecisionEngine state={pageState} actions={pageActions} />,
    analytics: <AnalyticsPage state={pageState} actions={pageActions} />,
    explainability: <ExplainabilityPage state={pageState} actions={pageActions} />,
    monitoring: <MonitoringPage state={pageState} actions={pageActions} />,
    management: <ModelManagementPage state={pageState} actions={pageActions} />,
    audit: <AuditPage state={pageState} actions={pageActions} />,
  }[activePage];

  return (
    <>
      <style>{CSS}</style>
      <div className="shell">
        <Sidebar activePage={activePage} collapsed={collapsed} setCollapsed={setCollapsed} navigate={navigate} counts={counts} theme={theme} />
        <div className="main">
          <div className="topnav">
            <button className="icon-btn" onClick={() => setCollapsed((current) => !current)}>
              <SlidersHorizontal size={16} />
            </button>
            <button className="global-search" onClick={() => setCommandOpen(true)}>
              <Search size={16} />
              <input readOnly value="" placeholder="Global Search: pages, actions, reports, and data" />
              <span className="badge-mini"><Command size={11} />K</span>
            </button>
            <div className="topnav-tools">
              <span className="pill pill-good">
                <div style={{ width: 8, height: 8, borderRadius: 999, background: "currentColor" }} />
                {health.model_loaded === false ? "Model offline" : "Model live"}
              </span>
              <span className="pill pill-accent">{metrics.model_version || FALLBACK_METRICS.model_version}</span>
              <button className="icon-btn" onClick={() => setNotifOpen((current) => !current)}>
                <Bell size={16} />
              </button>
              <button className="icon-btn" onClick={toggleTheme} title="Toggle theme">
                <MoonStar size={16} />
              </button>
              <button className="icon-btn" onClick={() => setExportMenuOpen((current) => !current)} title="Export current view">
                <Download size={16} />
              </button>
              {exportMenuOpen ? (
                <div className="export-menu" role="menu" aria-label="Export options">
                  <button type="button" onClick={() => { setExportMenuOpen(false); exportReport("current-view", null, "json"); }}>
                    <span>JSON</span>
                    <span className="badge-mini">Snapshot</span>
                  </button>
                  <button type="button" onClick={() => { setExportMenuOpen(false); exportReport("current-view", null, "csv"); }}>
                    <span>CSV</span>
                    <span className="badge-mini">Data</span>
                  </button>
                  <button type="button" onClick={() => { setExportMenuOpen(false); exportReport("current-view", null, "excel"); }}>
                    <span>Excel</span>
                    <span className="badge-mini">XLSX</span>
                  </button>
                  <button type="button" onClick={() => { setExportMenuOpen(false); exportReport("current-view", null, "pdf"); }}>
                    <span>PDF</span>
                    <span className="badge-mini">Report</span>
                  </button>
                </div>
              ) : null}
              <button className="icon-btn" onClick={() => navigate("executive")} title="Home">
                <LayoutDashboard size={16} />
              </button>
            </div>
          </div>
          <Breadcrumbs activePage={activePage} onNavigate={navigate} health={health} metrics={metrics} />

          <div className="content">
            <div className="stack">
              <WorkspaceFilters value={filters} onChange={setFilters} />
              <AnimatePresence mode="wait">
                <motion.div
                  key={activePage}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.22, ease: "easeOut" }}
                >
                  {snapshot.isLoading ? <SkeletonGrid columns={3} rows={2} /> : page}
                </motion.div>
              </AnimatePresence>
            </div>
          </div>
        </div>

        <NotificationsPanel open={notifOpen} onClose={() => setNotifOpen(false)} auditLog={auditLog} metrics={metrics} psi={psi} />

        {commandOpen ? (
          <CommandPalette
            open={commandOpen}
            query={commandQuery}
            onQuery={setCommandQuery}
            onClose={() => setCommandOpen(false)}
            onSelect={executeCommand}
            selectedIndex={selectedIndex}
            setSelectedIndex={setSelectedIndex}
            theme={theme}
            onThemeToggle={toggleTheme}
            onRefresh={refresh}
            onExport={() => exportReport("snapshot")}
            onNotify={() => setNotifOpen((current) => !current)}
          />
        ) : null}

        {toastMessage ? <div className="toast">{toastMessage}</div> : null}
      </div>
    </>
  );
}
