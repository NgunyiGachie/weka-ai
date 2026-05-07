import { motion } from 'framer-motion'
import { X, Check } from 'lucide-react'

const WITHOUT = [
  'Cost reduction is the only signal',
  'Routing changes are applied based on pricing ratios alone',
  'Output quality regressions are discovered after deployment',
  'Some tasks genuinely need flagship reasoning — no way to distinguish',
  'Teams lose trust in optimization tooling after one incident',
]

const WITH = [
  'Stage 1 identifies the cost opportunity',
  'Stage 2 scores output equivalence before any change is made',
  'Label tasks require exact match — partial credit not accepted',
  'Legitimate flagship usage is confirmed and excluded from findings',
  'Confidence capped at 0.85 until quality validation passes',
]

const THRESHOLDS = [
  { task: 'classification', type: 'Label task', threshold: '1.0', note: 'Exact match required. Any label mismatch is a failure.' },
  { task: 'sentiment_analysis', type: 'Label task', threshold: '1.0', note: 'Binary or categorical — output divergence is unambiguous.' },
  { task: 'entity_extraction', type: 'Label task', threshold: '1.0', note: 'Structured extraction — field-level equivalence required.' },
  { task: 'summarization', type: 'Soft task', threshold: '0.85', note: 'Paraphrase is acceptable. Near-match threshold.' },
  { task: 'reasoning', type: 'Complex', threshold: 'Not flagged', note: 'Not in LOW_COMPLEXITY_TASK_TYPES. Flagship model justified.' },
]

export default function StagedValidation() {
  return (
    <section className="py-24 px-6 section-divider" id="staged-validation">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-12"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Why Staged Validation</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            Cost reduction without quality validation<br className="hidden md:block" /> is an incident waiting to happen.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            GetWeka separates cost opportunity from optimization safety. Stage 1 tells you where
            savings exist. Stage 2 confirms the cheaper model produces acceptable output before
            any routing change is recommended.
          </p>
        </motion.div>

        {/* Comparison */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-10">
          <motion.div
            initial={{ opacity: 0, x: -12 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.38 }}
            className="bg-zinc-900 border border-zinc-800 rounded-xl p-6"
          >
            <div className="flex items-center gap-2 mb-5">
              <div className="w-5 h-5 rounded-full bg-red-900/50 border border-red-800/60 flex items-center justify-center flex-shrink-0">
                <X className="w-3 h-3 text-red-500" />
              </div>
              <span className="text-sm font-medium text-zinc-300">Without quality validation</span>
            </div>
            <ul className="space-y-3">
              {WITHOUT.map(item => (
                <li key={item} className="flex items-start gap-3">
                  <X className="w-3.5 h-3.5 text-red-600 flex-shrink-0 mt-0.5" />
                  <span className="text-sm text-zinc-500">{item}</span>
                </li>
              ))}
            </ul>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 12 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.38 }}
            className="bg-zinc-900 border border-zinc-800 rounded-xl p-6"
          >
            <div className="flex items-center gap-2 mb-5">
              <div className="w-5 h-5 rounded-full bg-emerald-900/50 border border-emerald-800/60 flex items-center justify-center flex-shrink-0">
                <Check className="w-3 h-3 text-emerald-500" />
              </div>
              <span className="text-sm font-medium text-zinc-300">GetWeka's staged approach</span>
            </div>
            <ul className="space-y-3">
              {WITH.map(item => (
                <li key={item} className="flex items-start gap-3">
                  <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0 mt-0.5" />
                  <span className="text-sm text-zinc-500">{item}</span>
                </li>
              ))}
            </ul>
          </motion.div>
        </div>

        {/* Threshold table */}
        <div className="rounded-xl border border-zinc-800 overflow-hidden">
          <div className="px-5 py-3 border-b border-zinc-800 bg-zinc-900">
            <span className="text-xs font-mono text-zinc-500">Stage 2 equivalence thresholds by task type</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full font-mono text-[12px]">
              <thead>
                <tr className="border-b border-zinc-800 bg-zinc-900/40">
                  <th className="text-left px-5 py-3 text-zinc-600 font-medium">task_type</th>
                  <th className="text-left px-5 py-3 text-zinc-600 font-medium">category</th>
                  <th className="text-left px-5 py-3 text-zinc-600 font-medium">threshold</th>
                  <th className="text-left px-5 py-3 text-zinc-600 font-medium hidden md:table-cell">rationale</th>
                </tr>
              </thead>
              <tbody>
                {THRESHOLDS.map((row, i) => (
                  <tr key={row.task} className={`border-b border-zinc-800/60 ${i % 2 === 0 ? 'bg-zinc-950' : 'bg-zinc-900/20'}`}>
                    <td className="px-5 py-3 text-zinc-300">{row.task}</td>
                    <td className="px-5 py-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] ${
                        row.type === 'Label task' ? 'bg-blue-950/50 text-blue-400 border border-blue-900/40' :
                        row.type === 'Soft task' ? 'bg-emerald-950/50 text-emerald-400 border border-emerald-900/40' :
                        'bg-zinc-800 text-zinc-500 border border-zinc-700'
                      }`}>
                        {row.type}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-zinc-400 font-semibold">{row.threshold}</td>
                    <td className="px-5 py-3 text-zinc-600 hidden md:table-cell">{row.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  )
}
