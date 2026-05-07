import { motion } from 'framer-motion'

const REPORT_LINES = [
  { t: '# GetWeka AI Spend Intelligence Report', c: 'text-zinc-100 text-sm font-semibold' },
  { t: '', c: '' },
  { t: '_Generated: 2026-05-06 11:39 UTC_', c: 'text-zinc-600 text-xs italic' },
  { t: '', c: '' },
  { t: '## Executive Summary', c: 'text-zinc-200 text-xs font-semibold mt-2' },
  { t: '', c: '' },
  { t: '- **Findings detected:** 8', c: 'text-zinc-400 text-xs' },
  { t: '- **Total projected monthly spend analyzed:** $49.06', c: 'text-zinc-400 text-xs' },
  { t: '- **Total estimated monthly savings:** $39.92', c: 'text-emerald-400 text-xs font-medium' },
  { t: '- **Total estimated annual savings:** $479.08', c: 'text-emerald-400 text-xs font-medium' },
  { t: '- **Highest-value finding:** `email-classifier` — $11.69/month', c: 'text-zinc-400 text-xs' },
  { t: '', c: '' },
  { t: '**Provider spend distribution (analyzed findings):**', c: 'text-zinc-400 text-xs font-medium' },
  { t: '', c: '' },
  { t: '- Anthropic: 90.3%', c: 'text-zinc-500 text-xs' },
  { t: '- OpenAI: 8.1%', c: 'text-zinc-500 text-xs' },
  { t: '- Google: 1.6%', c: 'text-zinc-500 text-xs' },
  { t: '', c: '' },
  { t: '> **Note:** Findings are statistical estimates derived from token usage patterns', c: 'text-zinc-600 text-xs italic border-l-2 border-zinc-700 pl-3' },
  { t: '> and published model pricing. Stage 2 quality evaluation must confirm model', c: 'text-zinc-600 text-xs italic border-l-2 border-zinc-700 pl-3' },
  { t: '> equivalence before any routing changes are made.', c: 'text-zinc-600 text-xs italic border-l-2 border-zinc-700 pl-3' },
]

const TABLE_ROWS = [
  { feature: 'email-classifier', task: 'classification', current: 'claude-opus-4-7', rec: 'claude-sonnet', savings: '$11.69', pct: '80.0%', conf: 'High (0.85)' },
  { feature: 'entity-tagger', task: 'entity_extraction', current: 'claude-opus-4-7', rec: 'claude-sonnet', savings: '$10.11', pct: '80.0%', conf: 'High (0.85)' },
  { feature: 'review-sentiment', task: 'sentiment_analysis', current: 'claude-opus-4-7', rec: 'claude-sonnet', savings: '$8.53', pct: '80.0%', conf: 'High (0.85)' },
  { feature: 'fraud-review', task: 'classification', current: 'gpt-4o-2024-05-13', rec: 'gpt-4o-mini', savings: '$3.01', pct: '96.8%', conf: 'High (0.80)' },
]

export default function ReportPreview() {
  return (
    <section className="py-24 px-6 section-divider" id="report-preview">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-12"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Report Output</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            The output is an engineering audit,<br className="hidden md:block" /> not a dashboard.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Weka writes a Markdown report and structured JSON findings file. Both are designed
            to be read by engineers, fed into CI pipelines, or reviewed in pull request comments.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Markdown report preview */}
          <motion.div
            initial={{ opacity: 0, x: -12 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4 }}
            className="rounded-xl border border-zinc-800 overflow-hidden"
          >
            <div className="flex items-center gap-2 px-4 py-3 bg-zinc-900 border-b border-zinc-800">
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <span className="ml-3 text-xs font-mono text-zinc-600">outputs/report.md</span>
            </div>
            <div className="bg-zinc-950 p-5 font-mono space-y-0.5 overflow-x-auto">
              {REPORT_LINES.map((line, i) => (
                <div key={i} className={`leading-relaxed ${line.c}`}>
                  {line.t || ' '}
                </div>
              ))}
            </div>
          </motion.div>

          {/* Findings table preview */}
          <motion.div
            initial={{ opacity: 0, x: 12 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4 }}
            className="rounded-xl border border-zinc-800 overflow-hidden"
          >
            <div className="flex items-center gap-2 px-4 py-3 bg-zinc-900 border-b border-zinc-800">
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
              <span className="ml-3 text-xs font-mono text-zinc-600">Findings Summary</span>
            </div>
            <div className="bg-zinc-950 overflow-x-auto">
              <table className="w-full font-mono text-[11px]">
                <thead>
                  <tr className="border-b border-zinc-800">
                    <th className="text-left px-4 py-3 text-zinc-600 font-medium whitespace-nowrap">Feature</th>
                    <th className="text-left px-3 py-3 text-zinc-600 font-medium whitespace-nowrap hidden sm:table-cell">Task</th>
                    <th className="text-left px-3 py-3 text-zinc-600 font-medium whitespace-nowrap">Current → Recommended</th>
                    <th className="text-right px-4 py-3 text-zinc-600 font-medium whitespace-nowrap">Savings</th>
                    <th className="text-right px-4 py-3 text-zinc-600 font-medium whitespace-nowrap">%</th>
                  </tr>
                </thead>
                <tbody>
                  {TABLE_ROWS.map((row, i) => (
                    <tr key={row.feature} className={`border-b border-zinc-800/60 ${i % 2 === 0 ? '' : 'bg-zinc-900/30'}`}>
                      <td className="px-4 py-2.5 text-zinc-300 whitespace-nowrap">{row.feature}</td>
                      <td className="px-3 py-2.5 text-zinc-600 whitespace-nowrap hidden sm:table-cell">{row.task}</td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <span className="text-zinc-500">{row.current.split('-').slice(0, 2).join('-')}</span>
                        <span className="text-zinc-700 mx-1">→</span>
                        <span className="text-emerald-500">{row.rec}</span>
                      </td>
                      <td className="px-4 py-2.5 text-right text-emerald-400 font-medium whitespace-nowrap">{row.savings}</td>
                      <td className="px-4 py-2.5 text-right text-zinc-400 whitespace-nowrap">{row.pct}</td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {/* Detail block excerpt */}
              <div className="px-5 py-4 border-t border-zinc-800 space-y-1">
                <div className="text-[11px] font-mono text-zinc-500 font-medium">Finding 1 · Detailed</div>
                <div className="text-[11px] font-mono text-zinc-700">Confidence drivers (Stage 1 signals):</div>
                <div className="text-[11px] font-mono text-zinc-600">› task_type 'classification' is low-complexity</div>
                <div className="text-[11px] font-mono text-zinc-600">› avg output is 32 tokens (≤150 threshold)</div>
                <div className="text-[11px] font-mono text-zinc-600">› avg input is 368 tokens (≤500 threshold)</div>
                <div className="text-[11px] font-mono text-zinc-700 mt-2">Next step:</div>
                <div className="text-[11px] font-mono text-zinc-600 leading-snug">
                  Run Stage 2 quality evaluation to verify the recommended<br />
                  model produces equivalent output on a representative sample.
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  )
}
