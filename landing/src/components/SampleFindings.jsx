import { motion } from 'framer-motion'
import { ArrowRight, CheckCircle, AlertTriangle, Lock } from 'lucide-react'

const FINDINGS = [
  {
    status: 'optimize',
    feature: 'email-classifier',
    task: 'classification',
    currentModel: 'claude-opus-4-7',
    recommendedModel: 'claude-sonnet',
    monthlySavings: '$11.69',
    annualSavings: '$140.28',
    savingsPct: '80%',
    confidence: 'High (0.85)',
    events: '430 events analyzed',
    signals: [
      "task_type 'classification' is low-complexity",
      'avg output 32 tokens (≤150 threshold)',
      'avg input 368 tokens (≤500 threshold)',
    ],
    note: 'Pending Stage 2 quality validation before routing change.',
  },
  {
    status: 'optimize',
    feature: 'fraud-review',
    task: 'classification',
    currentModel: 'gpt-4o-2024-05-13',
    recommendedModel: 'gpt-4o-mini',
    monthlySavings: '$3.01',
    annualSavings: '$36.13',
    savingsPct: '96.8%',
    confidence: 'High (0.80)',
    events: '229 events analyzed',
    signals: [
      "task_type 'classification' is low-complexity",
      'avg output 34 tokens (≤150 threshold)',
    ],
    note: 'GPT-4o → GPT-4o-mini: 97% cost reduction on this route.',
  },
  {
    status: 'legitimate',
    feature: 'legal-summarizer',
    task: 'summarization',
    currentModel: 'claude-opus-4-7',
    recommendedModel: null,
    monthlySavings: null,
    annualSavings: null,
    savingsPct: null,
    confidence: null,
    events: '~180 events · 8k–20k input tokens',
    signals: [
      "task_type 'summarization' not in LOW_COMPLEXITY_TASK_TYPES",
      'High input token volume consistent with long-document ingestion',
      'Output depth justifies flagship model cost',
    ],
    note: 'Legitimate enterprise workload. No optimization recommended.',
  },
]

const STATUS_CONFIG = {
  optimize: {
    icon: AlertTriangle,
    label: 'Optimize',
    labelColor: 'text-amber-400',
    badgeBg: 'bg-amber-400/10 border-amber-400/20',
    border: 'border-zinc-800 hover:border-amber-900/60',
  },
  legitimate: {
    icon: Lock,
    label: 'Legitimate usage',
    labelColor: 'text-emerald-400',
    badgeBg: 'bg-emerald-400/10 border-emerald-400/20',
    border: 'border-zinc-800 hover:border-emerald-900/60',
  },
}

export default function SampleFindings() {
  return (
    <section className="py-24 px-6 section-divider" id="sample-findings">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-12"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Sample Findings</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            Not everything should be downgraded.<br className="hidden md:block" /> GetWeka tells you which is which.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Findings include both optimization candidates and confirmed legitimate usage.
            The signal that something is{' '}
            <span className="text-zinc-300">not</span> wasteful is as useful as the signal that something is.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {FINDINGS.map((f, i) => {
            const config = STATUS_CONFIG[f.status]
            const Icon = config.icon
            return (
              <motion.div
                key={f.feature}
                initial={{ opacity: 0, y: 12 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.35, delay: i * 0.07 }}
                className={`bg-zinc-900 border ${config.border} rounded-xl p-5 transition-colors flex flex-col`}
              >
                {/* Header */}
                <div className="flex items-center justify-between mb-4">
                  <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-[10px] font-mono font-medium ${config.badgeBg} ${config.labelColor}`}>
                    <Icon className="w-3 h-3" />
                    {config.label}
                  </span>
                  <span className="font-mono text-[10px] text-zinc-600">{f.events}</span>
                </div>

                {/* Feature + task */}
                <div className="mb-4">
                  <div className="font-mono text-sm text-zinc-200 font-medium">{f.feature}</div>
                  <div className="font-mono text-xs text-zinc-600 mt-0.5">{f.task}</div>
                </div>

                {/* Model routing */}
                <div className="flex items-center gap-2 mb-4 font-mono text-xs">
                  <span className="px-2 py-1 rounded bg-zinc-800 text-zinc-400 border border-zinc-700 truncate">
                    {f.currentModel}
                  </span>
                  {f.recommendedModel && (
                    <>
                      <ArrowRight className="w-3 h-3 text-zinc-600 flex-shrink-0" />
                      <span className="px-2 py-1 rounded bg-emerald-950/50 text-emerald-400 border border-emerald-900/60 truncate">
                        {f.recommendedModel}
                      </span>
                    </>
                  )}
                  {!f.recommendedModel && (
                    <span className="text-zinc-600 italic text-[11px]">no change recommended</span>
                  )}
                </div>

                {/* Savings */}
                {f.monthlySavings && (
                  <div className="grid grid-cols-3 gap-2 mb-4 p-3 bg-zinc-950/60 rounded-lg border border-zinc-800">
                    <div>
                      <div className="text-xs font-semibold text-emerald-400 tabular-nums">{f.monthlySavings}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">per month</div>
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-emerald-400 tabular-nums">{f.annualSavings}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">per year</div>
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-zinc-300 tabular-nums">{f.savingsPct}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">reduction</div>
                    </div>
                  </div>
                )}

                {/* Signals */}
                <div className="space-y-1.5 mb-4 flex-1">
                  {f.signals.map(s => (
                    <div key={s} className="flex items-start gap-2">
                      <span className="text-zinc-700 font-mono text-xs mt-0.5 flex-shrink-0">›</span>
                      <span className="text-xs text-zinc-600 font-mono leading-snug">{s}</span>
                    </div>
                  ))}
                </div>

                {/* Footer note */}
                <div className="pt-3 border-t border-zinc-800 text-[11px] text-zinc-600 italic">
                  {f.note}
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
