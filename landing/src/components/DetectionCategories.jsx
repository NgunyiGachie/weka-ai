import { motion } from 'framer-motion'
import { CheckCircle2, Clock } from 'lucide-react'

const CATEGORIES = [
  {
    id: 'model_overkill',
    title: 'Model Overkill',
    status: 'live',
    description: 'Flagship model on low-complexity tasks — classification, tagging, sentiment labeling, intent routing.',
    signals: ['task_type ∈ LOW_COMPLEXITY', 'avg_output ≤ 150 tokens', 'avg_input ≤ 500 tokens'],
    savings: '70–97%',
    file: 'heuristic.py',
  },
  {
    id: 'context_inflation',
    title: 'Context Window Inflation',
    status: 'planned',
    description: 'Context window significantly larger than tokens actually consumed. Over-generous truncation limits.',
    signals: ['utilization < 15%', 'context_window >> tokens_used', 'padded truncation limits'],
    savings: '10–40%',
    file: 'context_inflation.py',
  },
  {
    id: 'prompt_cache_miss',
    title: 'Prompt Cache Misses',
    status: 'planned',
    description: 'Repetitive shared system prompts not using provider prompt caching (Anthropic, OpenAI).',
    signals: ['identical system_prompts', 'no cache_control headers', 'high call frequency'],
    savings: '40–90%',
    file: 'prompt_cache_miss.py',
  },
  {
    id: 'batch_mismatch',
    title: 'Batch vs Real-Time',
    status: 'planned',
    description: 'Synchronous API for work that could run cheaper as async batch — OpenAI Batch, Anthropic Message Batches.',
    signals: ['non-latency-sensitive patterns', 'bulk classification', 'off-hours workloads'],
    savings: '40–50%',
    file: 'batch_mismatch.py',
  },
  {
    id: 'retry_amplification',
    title: 'Retry Amplification',
    status: 'planned',
    description: 'Aggressive retry logic multiplying API calls on transient failures, creating cost spikes.',
    signals: ['high call variance', 'duplicate timestamps', 'exponential cost spikes'],
    savings: '5–30%',
    file: 'retry_amplification.py',
  },
  {
    id: 'embedding_redundancy',
    title: 'Embedding Redundancy',
    status: 'planned',
    description: 'Repeated embedding calls on identical or near-identical inputs where caching would eliminate the spend.',
    signals: ['identical text inputs', 'high embedding volume', 'no caching layer detected'],
    savings: '30–80%',
    file: 'embedding_redundancy.py',
  },
  {
    id: 'agent_ceiling',
    title: 'Agent Spend Ceiling',
    status: 'planned',
    description: 'Agentic loops without token budgets or iteration limits accumulating unbounded cost.',
    signals: ['unbounded tool call chains', 'no max_iterations set', 'cost variance > 10×'],
    savings: 'Variable',
    file: 'agent_ceiling.py',
  },
]

const STATUS = {
  live:    { icon: CheckCircle2, label: 'Live',    badge: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' },
  planned: { icon: Clock,        label: 'Planned', badge: 'text-blue-400 bg-blue-500/10 border-blue-500/20' },
}

export default function DetectionCategories() {
  return (
    <section className="py-20 px-6 section-divider" id="detection-categories">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-10"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Detection Categories</p>
          <h2 className="text-2xl font-semibold text-zinc-100 mb-3 tracking-tight">
            Seven waste patterns. One pipeline.
          </h2>
          <p className="text-sm text-zinc-500 max-w-xl leading-relaxed">
            Model overkill is the most visible waste pattern — but rarely the only one.
            Each detection routine is a self-contained module; new categories plug in without modifying existing ones.
          </p>
        </motion.div>

        {/* Category summary strip */}
        <div className="flex items-center gap-4 px-4 py-3 mb-6 bg-zinc-900 border border-zinc-800 rounded-lg font-mono text-xs">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
            <span className="text-zinc-400">1 live</span>
          </div>
          <span className="text-zinc-800">·</span>
          <div className="flex items-center gap-2">
            <Clock className="w-3.5 h-3.5 text-blue-400" />
            <span className="text-zinc-400">6 planned</span>
          </div>
          <span className="text-zinc-800">·</span>
          <span className="text-zinc-600">Each routine: <span className="text-zinc-400">detect() → FindingRecord[]</span></span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {CATEGORIES.map((cat, i) => {
            const { icon: Icon, label, badge } = STATUS[cat.status]
            return (
              <motion.div
                key={cat.id}
                initial={{ opacity: 0, y: 10 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.3, delay: i * 0.04 }}
                className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 hover:border-zinc-700 transition-colors flex flex-col"
              >
                {/* Header */}
                <div className="flex items-center justify-between mb-4">
                  <Icon className={`w-3.5 h-3.5 ${cat.status === 'live' ? 'text-emerald-500' : 'text-blue-400'}`} />
                  <span className={`font-mono text-[9px] font-medium px-1.5 py-0.5 rounded border ${badge}`}>
                    {label}
                  </span>
                </div>

                <h3 className="text-sm font-semibold text-zinc-200 mb-2 leading-snug">{cat.title}</h3>
                <p className="text-[12px] text-zinc-500 leading-relaxed mb-4 flex-1">{cat.description}</p>

                {/* Signals */}
                <div className="space-y-1 mb-4">
                  {cat.signals.map(s => (
                    <div key={s} className="flex items-start gap-1.5">
                      <span className="font-mono text-[10px] text-zinc-700 mt-0.5 flex-shrink-0">›</span>
                      <span className="font-mono text-[10px] text-zinc-600 leading-snug">{s}</span>
                    </div>
                  ))}
                </div>

                {/* Footer */}
                <div className="pt-3 border-t border-zinc-800 flex items-center justify-between">
                  <code className="font-mono text-[10px] text-zinc-600 bg-zinc-950 border border-zinc-800 px-2 py-0.5 rounded">
                    {cat.file}
                  </code>
                  <span className="font-mono text-[10px] text-zinc-700">{cat.savings}</span>
                </div>
              </motion.div>
            )
          })}

          {/* Placeholder for 8th slot */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.3, delay: 0.28 }}
            className="bg-zinc-900/40 border border-dashed border-zinc-800 rounded-xl p-5 flex flex-col items-center justify-center text-center"
          >
            <div className="font-mono text-[10px] text-zinc-700 mb-2">+ More patterns</div>
            <div className="text-[11px] text-zinc-700 leading-snug">
              Each new routine plugs into the pipeline without changing existing modules.
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  )
}
