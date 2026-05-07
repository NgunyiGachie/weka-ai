import { motion } from 'framer-motion'
import { BarChart2, DollarSign, CheckCircle } from 'lucide-react'

const STAGES = [
  {
    number: '01',
    label: 'Stage 1',
    sublabel: 'Heuristic Detection',
    icon: BarChart2,
    color: 'blue',
    title: 'Statistical waste detection',
    body: 'Groups API calls by (feature_tag, task_type, model). Flags groups where a flagship model is handling structurally low-complexity work — short outputs, mechanical task types, low reasoning requirement.',
    signals: [
      'task_type in LOW_COMPLEXITY_TASK_TYPES',
      'avg output tokens ≤ 150',
      'avg input tokens ≤ 500',
    ],
    note: 'Confidence capped at 0.85. Stage 1 is statistical only.',
  },
  {
    number: '01.5',
    label: 'Stage 1.5',
    sublabel: 'Savings Estimation',
    icon: DollarSign,
    color: 'blue',
    title: 'Projected cost optimization',
    body: 'For each flagged candidate, computes projected monthly cost at the current model and at the recommended cheaper model. Uses a pricing ratio against the already-projected cost.',
    signals: [
      'Pricing from published rates (USD/1M tokens)',
      'Downgraded cost = current × (rec_price / cur_price)',
      'Skipped if pricing unknown — no fabricated numbers',
    ],
    note: 'Savings are estimates only. Stage 2 confirms they\'re safe.',
  },
  {
    number: '02',
    label: 'Stage 2',
    sublabel: 'Quality Validation',
    icon: CheckCircle,
    color: 'violet',
    title: 'Output equivalence scoring',
    body: 'Takes a pair of actual outputs — one from the current model, one from the recommended cheaper model — and scores whether they are functionally equivalent. This gate confirms a downgrade is safe, not just cheap.',
    signals: [
      'Label tasks: exact normalized match required',
      'Longer outputs: Jaccard token overlap + stopword filtering',
      'Per-task thresholds: 1.0 for labels, 0.85 for summarization',
    ],
    note: 'Designed to be replaced by LLM-as-judge without changing the public interface.',
  },
]

const colorMap = {
  blue: {
    badge: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    border: 'border-blue-900/60',
    icon: 'text-blue-500',
    dot: 'bg-blue-500',
    signal: 'text-blue-400/80',
  },
  violet: {
    badge: 'bg-violet-500/10 text-violet-400 border-violet-500/20',
    border: 'border-violet-900/60',
    icon: 'text-violet-500',
    dot: 'bg-violet-500',
    signal: 'text-violet-400/80',
  },
}

export default function HowItWorks() {
  return (
    <section className="py-24 px-6 section-divider" id="how-it-works">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-14"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">How it works</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            Three stages. Two phases.<br className="hidden md:block" /> One constraint: no fabricated numbers.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Stage 1 identifies the cost opportunity. Stage 2 confirms it's safe to act on.
            The phases are enforced at the module boundary — report generation never imports from detection.
          </p>
        </motion.div>

        <div className="relative">
          {/* Vertical connector line */}
          <div className="absolute left-[27px] top-10 bottom-10 w-px bg-zinc-800 hidden md:block" />

          <div className="space-y-4">
            {STAGES.map(({ number, label, sublabel, icon: Icon, color, title, body, signals, note }, i) => {
              const colors = colorMap[color]
              return (
                <motion.div
                  key={number}
                  initial={{ opacity: 0, x: -12 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.35, delay: i * 0.08 }}
                  className={`relative flex gap-6 bg-zinc-900 border ${colors.border} rounded-xl p-6`}
                >
                  {/* Step dot */}
                  <div className={`hidden md:flex flex-shrink-0 w-[14px] h-[14px] rounded-full ${colors.dot} mt-1 ring-4 ring-zinc-950`} />

                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-3 mb-3">
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-xs font-mono font-medium ${colors.badge}`}>
                        {label}
                      </span>
                      <span className="text-sm font-medium text-zinc-300">{sublabel}</span>
                    </div>

                    <h3 className="text-base font-semibold text-zinc-100 mb-2">{title}</h3>
                    <p className="text-sm text-zinc-500 leading-relaxed mb-4 max-w-2xl">{body}</p>

                    <div className="space-y-1.5 mb-4">
                      {signals.map(s => (
                        <div key={s} className="flex items-start gap-2">
                          <span className={`font-mono text-xs mt-0.5 ${colors.signal}`}>›</span>
                          <span className="font-mono text-xs text-zinc-500">{s}</span>
                        </div>
                      ))}
                    </div>

                    <p className="text-xs text-zinc-600 italic border-t border-zinc-800 pt-3">{note}</p>
                  </div>
                </motion.div>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}
