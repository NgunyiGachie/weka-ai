import { motion } from 'framer-motion'
import { AlertTriangle, TrendingDown, ArrowRight } from 'lucide-react'

const PROVIDERS = [
  { name: 'Anthropic', pct: 90.3, spend: '$44.28', color: 'bg-blue-500' },
  { name: 'OpenAI',    pct: 8.1,  spend: '$3.97',  color: 'bg-violet-500' },
  { name: 'Google',   pct: 1.6,  spend: '$0.78',  color: 'bg-teal-500' },
]

const FINDINGS = [
  { feature: 'email-classifier',  task: 'classification',    current: 'claude-opus-4-7',    rec: 'claude-sonnet', saving: '$11.69', pct: '80.0%', conf: 0.85 },
  { feature: 'entity-tagger',     task: 'entity_extraction', current: 'claude-opus-4-7',    rec: 'claude-sonnet', saving: '$10.11', pct: '80.0%', conf: 0.85 },
  { feature: 'review-sentiment',  task: 'sentiment_analysis',current: 'claude-opus-4-7',    rec: 'claude-sonnet', saving: '$8.53',  pct: '80.0%', conf: 0.85 },
  { feature: 'fraud-review',      task: 'classification',    current: 'gpt-4o',             rec: 'gpt-4o-mini',   saving: '$3.01',  pct: '96.8%', conf: 0.80 },
  { feature: 'content-tagger',    task: 'tagging',           current: 'claude-opus-4-7',    rec: 'claude-sonnet', saving: '$2.74',  pct: '80.0%', conf: 0.80 },
]

export default function DashboardPreview() {
  return (
    <section className="py-14 px-6 section-divider" id="dashboard">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-8"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Analysis Output</p>
          <h2 className="text-2xl font-semibold text-zinc-100 mb-2.5 tracking-tight">
            Operational findings. Not a summary.
          </h2>
          <p className="text-sm text-zinc-500 max-w-lg leading-relaxed">
            Structured output from your actual usage logs — provider distribution, optimization candidates, confidence-scored routing recommendations.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.45, delay: 0.08 }}
          className="border border-zinc-800 rounded-xl overflow-hidden"
        >
          {/* Dashboard header bar */}
          <div className="flex items-center justify-between px-5 py-3 bg-zinc-900 border-b border-zinc-800">
            <div className="flex items-center gap-3">
              <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              <span className="font-mono text-xs text-zinc-400">GetWeka · Workload Analysis</span>
              <span className="font-mono text-[10px] text-zinc-700 border-l border-zinc-800 pl-3 hidden sm:block">outputs/report.md</span>
            </div>
            <div className="flex items-center gap-4">
              <span className="font-mono text-[10px] text-zinc-600 hidden md:block">5,000 events · 30-day span</span>
              <span className="font-mono text-[10px] text-zinc-600">2026-05-26 11:39 UTC</span>
            </div>
          </div>

          {/* KPI strip */}
          <div className="grid grid-cols-2 md:grid-cols-4 border-b border-zinc-800 bg-zinc-950">
            {[
              { label: 'Spend Analyzed',  value: '$49.06', sub: 'projected / month',          color: 'text-zinc-200' },
              { label: 'Est. Savings',    value: '$39.92', sub: '81.4% recoverable',           color: 'text-emerald-400' },
              { label: 'Findings',        value: '8',      sub: '5 optimize · 3 legitimate',   color: 'text-zinc-200' },
              { label: 'Providers',       value: '3',      sub: 'Anthropic · OpenAI · Google', color: 'text-zinc-200' },
            ].map(({ label, value, sub, color }, i) => (
              <div key={label} className={`px-5 py-4 ${i < 3 ? 'border-r border-zinc-800' : ''}`}>
                <div className="font-mono text-[10px] text-zinc-600 uppercase tracking-wider mb-2">{label}</div>
                <div className={`font-mono text-xl font-medium tabular-nums ${color}`}>{value}</div>
                <div className="font-mono text-[10px] text-zinc-600 mt-1">{sub}</div>
              </div>
            ))}
          </div>

          {/* Two-column body */}
          <div className="grid grid-cols-1 lg:grid-cols-[300px_1fr] border-b border-zinc-800">

            {/* Provider distribution */}
            <div className="px-5 py-5 border-b lg:border-b-0 lg:border-r border-zinc-800 bg-zinc-950">
              <div className="font-mono text-[10px] text-zinc-600 uppercase tracking-wider mb-5">Provider Distribution</div>

              <div className="space-y-4 mb-5">
                {PROVIDERS.map(({ name, pct, spend, color }) => (
                  <div key={name}>
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="font-mono text-xs text-zinc-300">{name}</span>
                      <div className="flex items-center gap-3">
                        <span className="font-mono text-[11px] text-zinc-500">{spend}</span>
                        <span className="font-mono text-[11px] text-zinc-600 w-9 text-right">{pct}%</span>
                      </div>
                    </div>
                    <div className="h-1 bg-zinc-800 rounded-full overflow-hidden">
                      <div
                        className={`h-full ${color} opacity-55 rounded-full`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex items-start gap-2 px-3 py-2.5 bg-amber-950/20 border border-amber-900/30 rounded-lg">
                <AlertTriangle className="w-3 h-3 text-amber-500 flex-shrink-0 mt-0.5" />
                <span className="font-mono text-[10px] text-amber-700 leading-snug">
                  High Anthropic concentration — provider diversification may reduce vendor risk
                </span>
              </div>

              <div className="mt-5 pt-4 border-t border-zinc-800">
                <div className="font-mono text-[10px] text-zinc-600 mb-1.5">Annual projection</div>
                <div className="font-mono text-sm text-emerald-400">
                  $479.08 <span className="text-zinc-600">recoverable / year</span>
                </div>
              </div>
            </div>

            {/* Findings table */}
            <div className="bg-zinc-950">
              <div className="px-5 py-3 border-b border-zinc-800 flex items-center justify-between">
                <div className="font-mono text-[10px] text-zinc-600 uppercase tracking-wider">Optimization Candidates</div>
                <div className="flex items-center gap-1.5">
                  <TrendingDown className="w-3 h-3 text-emerald-600" />
                  <span className="font-mono text-[10px] text-zinc-700">sorted by savings</span>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full font-mono text-[11px]">
                  <thead>
                    <tr className="border-b border-zinc-800/80">
                      <th className="text-left px-5 py-2.5 text-zinc-700 font-medium">feature</th>
                      <th className="text-left px-3 py-2.5 text-zinc-700 font-medium hidden md:table-cell">task</th>
                      <th className="text-left px-3 py-2.5 text-zinc-700 font-medium">current → recommended</th>
                      <th className="text-right px-5 py-2.5 text-zinc-700 font-medium">savings</th>
                      <th className="text-right px-4 py-2.5 text-zinc-700 font-medium hidden lg:table-cell">conf</th>
                    </tr>
                  </thead>
                  <tbody>
                    {FINDINGS.map((row, i) => (
                      <tr
                        key={row.feature}
                        className={`border-b border-zinc-800/50 ${i % 2 === 0 ? 'bg-zinc-950' : 'bg-zinc-900/20'}`}
                      >
                        <td className="px-5 py-2.5">
                          <div className="flex items-center gap-2">
                            <span className="w-1.5 h-1.5 rounded-full bg-amber-500/70 flex-shrink-0" />
                            <span className="text-zinc-300">{row.feature}</span>
                          </div>
                        </td>
                        <td className="px-3 py-2.5 text-zinc-600 hidden md:table-cell">{row.task}</td>
                        <td className="px-3 py-2.5">
                          <div className="flex items-center gap-1.5">
                            <span className="text-zinc-600">{row.current.split('-').slice(0, 2).join('-')}</span>
                            <ArrowRight className="w-2.5 h-2.5 text-zinc-700 flex-shrink-0" />
                            <span className="text-emerald-500">{row.rec}</span>
                          </div>
                        </td>
                        <td className="px-5 py-2.5 text-right text-emerald-400 font-medium">{row.saving}/mo</td>
                        <td className="px-4 py-2.5 text-right hidden lg:table-cell">
                          <span className="text-blue-400 bg-blue-950/40 border border-blue-900/40 px-1.5 py-0.5 rounded text-[10px]">
                            {row.conf.toFixed(2)}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Footer */}
          <div className="px-5 py-2.5 bg-zinc-900/50 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="font-mono text-[10px] text-zinc-700">Stage 1 complete</span>
              <span className="text-zinc-800 mx-1">·</span>
              <span className="font-mono text-[10px] text-blue-800">Stage 2 validation pending</span>
            </div>
            <div className="flex items-center gap-4">
              <span className="font-mono text-[10px] text-zinc-700">outputs/findings.json</span>
              <span className="font-mono text-[10px] text-zinc-700 hidden sm:block">MIT · offline</span>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}
