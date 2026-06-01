import { motion } from 'framer-motion'
import { ArrowRight, AlertTriangle, Lock, Layers, Zap } from 'lucide-react'

const FINDINGS = [
  {
    status: 'optimize',
    category: 'model_overkill',
    categoryLabel: 'Model Overkill',
    feature: 'email-classifier',
    task: 'classification',
    currentModel: 'claude-opus-4-7',
    recommendedModel: 'claude-sonnet',
    monthlySavings: '$11.69',
    annualSavings: '$140.28',
    savingsPct: '80%',
    confidence: 0.85,
    events: '430 events',
    signals: [
      "task_type 'classification' ∈ LOW_COMPLEXITY",
      'avg output 32 tokens  (≤150 threshold)',
      'avg input 368 tokens  (≤500 threshold)',
    ],
    action: 'Route to claude-sonnet. Run Stage 2 quality validation first.',
  },
  {
    status: 'optimize',
    category: 'model_overkill',
    categoryLabel: 'Model Overkill',
    feature: 'fraud-review',
    task: 'classification',
    currentModel: 'gpt-4o-2024-05-13',
    recommendedModel: 'gpt-4o-mini',
    monthlySavings: '$3.01',
    annualSavings: '$36.13',
    savingsPct: '96.8%',
    confidence: 0.80,
    events: '229 events',
    signals: [
      "task_type 'classification' ∈ LOW_COMPLEXITY",
      'avg output 34 tokens  (≤150 threshold)',
      '97% cost reduction available on this route',
    ],
    action: 'Route to gpt-4o-mini. Validate label equivalence at threshold 1.0.',
  },
  {
    status: 'optimize',
    category: 'context_inflation',
    categoryLabel: 'Context Inflation',
    feature: 'doc-processor',
    task: 'summarization',
    currentModel: 'claude-sonnet',
    recommendedModel: null,
    monthlySavings: '$7.20',
    annualSavings: '$86.40',
    savingsPct: '35%',
    confidence: 0.71,
    events: '210 events',
    signals: [
      'context_window: 100k tokens allocated per call',
      'avg tokens consumed: 8,400 (8.4% utilization)',
      'truncation limit set 12× higher than needed',
    ],
    action: 'Reduce max_tokens to ~12,000. No model change required.',
  },
  {
    status: 'optimize',
    category: 'prompt_cache_miss',
    categoryLabel: 'Cache Miss',
    feature: 'chat-router',
    task: 'classification',
    currentModel: 'claude-haiku',
    recommendedModel: null,
    monthlySavings: '$4.50',
    annualSavings: '$54.00',
    savingsPct: '45%',
    confidence: 0.82,
    events: '1,850 events',
    signals: [
      'system_prompt repeats identically in 94% of calls',
      'no cache_control headers present in requests',
      'eligible for Anthropic prompt caching at 10% input cost',
    ],
    action: 'Add cache_control: {"type":"ephemeral"} to system prompt.',
  },
  {
    status: 'legitimate',
    category: 'legitimate',
    categoryLabel: 'Legitimate Usage',
    feature: 'legal-summarizer',
    task: 'summarization',
    currentModel: 'claude-opus-4-7',
    recommendedModel: null,
    monthlySavings: null,
    annualSavings: null,
    savingsPct: null,
    confidence: null,
    events: '~180 events',
    signals: [
      "task_type 'summarization' not in LOW_COMPLEXITY_TASK_TYPES",
      'high input volume: 8k–20k tokens (long document ingestion)',
      'output depth justifies flagship model cost',
    ],
    action: 'Legitimate workload. No optimization recommended.',
  },
]

const STATUS_CONFIG = {
  optimize: {
    model_overkill:    { icon: AlertTriangle, label: 'Model Overkill',    badge: 'bg-amber-400/10 border-amber-400/20 text-amber-400',   border: 'border-zinc-800 hover:border-amber-900/50' },
    context_inflation: { icon: Layers,        label: 'Context Inflation', badge: 'bg-orange-400/10 border-orange-400/20 text-orange-400', border: 'border-zinc-800 hover:border-orange-900/50' },
    prompt_cache_miss: { icon: Zap,           label: 'Cache Miss',        badge: 'bg-yellow-400/10 border-yellow-400/20 text-yellow-400', border: 'border-zinc-800 hover:border-yellow-900/50' },
  },
  legitimate: {
    legitimate: { icon: Lock, label: 'Legitimate Usage', badge: 'bg-emerald-400/10 border-emerald-400/20 text-emerald-400', border: 'border-zinc-800 hover:border-emerald-900/50' },
  },
}

const totalSavings = FINDINGS
  .filter(f => f.monthlySavings)
  .reduce((sum, f) => sum + parseFloat(f.monthlySavings.replace('$', '')), 0)

export default function SampleFindings() {
  return (
    <section className="py-20 px-6 section-divider" id="sample-findings">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-10"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Sample Findings</p>
          <h2 className="text-2xl font-semibold text-zinc-100 mb-3 tracking-tight">
            Not everything should be downgraded.<br className="hidden md:block" /> GetWeka tells you which is which.
          </h2>
          <p className="text-sm text-zinc-500 max-w-xl leading-relaxed">
            Each analysis produces findings across multiple waste categories — not just model overkill. The signal that a workload is{' '}
            <span className="text-zinc-400">legitimate</span> is as useful as the signal that it isn't.
          </p>
        </motion.div>

        {/* Aggregate header bar */}
        <div className="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3 mb-5 bg-zinc-900 border border-zinc-800 rounded-lg font-mono text-xs">
          <div className="flex items-center gap-2">
            <span className="text-zinc-600">findings</span>
            <span className="text-zinc-300 font-medium">{FINDINGS.length}</span>
          </div>
          <span className="text-zinc-800 hidden sm:block">·</span>
          <div className="flex items-center gap-2">
            <span className="text-zinc-600">categories</span>
            <span className="text-zinc-300 font-medium">3</span>
            <span className="text-zinc-700">(model_overkill · context_inflation · prompt_cache_miss)</span>
          </div>
          <span className="text-zinc-800 hidden sm:block">·</span>
          <div className="flex items-center gap-2">
            <span className="text-zinc-600">total recoverable</span>
            <span className="text-emerald-400 font-medium">${totalSavings.toFixed(2)}/mo</span>
          </div>
        </div>

        {/* Finding cards — 3-col grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {FINDINGS.map((f, i) => {
            const catConfig =
              f.status === 'legitimate'
                ? STATUS_CONFIG.legitimate.legitimate
                : STATUS_CONFIG.optimize[f.category]
            const Icon = catConfig.icon

            return (
              <motion.div
                key={f.feature}
                initial={{ opacity: 0, y: 10 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.3, delay: i * 0.06 }}
                className={`bg-zinc-900 border ${catConfig.border} rounded-xl p-5 transition-colors flex flex-col`}
              >
                {/* Header */}
                <div className="flex items-center justify-between mb-4">
                  <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-[10px] font-mono font-medium ${catConfig.badge}`}>
                    <Icon className="w-3 h-3" />
                    {catConfig.label}
                  </span>
                  <span className="font-mono text-[10px] text-zinc-600">{f.events}</span>
                </div>

                {/* Feature + task */}
                <div className="mb-3">
                  <div className="font-mono text-sm text-zinc-200 font-medium">{f.feature}</div>
                  <div className="font-mono text-xs text-zinc-600 mt-0.5">{f.task}</div>
                </div>

                {/* Model routing */}
                <div className="flex items-center gap-2 mb-4 font-mono text-xs">
                  <span className="px-2 py-1 rounded bg-zinc-800 text-zinc-400 border border-zinc-700 truncate text-[11px]">
                    {f.currentModel}
                  </span>
                  {f.recommendedModel && (
                    <>
                      <ArrowRight className="w-3 h-3 text-zinc-700 flex-shrink-0" />
                      <span className="px-2 py-1 rounded bg-emerald-950/50 text-emerald-400 border border-emerald-900/50 truncate text-[11px]">
                        {f.recommendedModel}
                      </span>
                    </>
                  )}
                  {!f.recommendedModel && (
                    <span className="text-zinc-700 italic text-[11px]">no model change</span>
                  )}
                </div>

                {/* Savings metrics */}
                {f.monthlySavings && (
                  <div className="grid grid-cols-3 gap-2 mb-4 p-3 bg-zinc-950/60 rounded-lg border border-zinc-800">
                    <div>
                      <div className="text-xs font-semibold text-emerald-400 tabular-nums font-mono">{f.monthlySavings}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">per month</div>
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-emerald-400 tabular-nums font-mono">{f.annualSavings}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">per year</div>
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-zinc-300 tabular-nums font-mono">{f.savingsPct}</div>
                      <div className="text-[10px] text-zinc-600 mt-0.5">reduction</div>
                    </div>
                  </div>
                )}

                {/* Confidence */}
                {f.confidence !== null && (
                  <div className="flex items-center gap-2 mb-3">
                    <span className="font-mono text-[10px] text-zinc-600">confidence</span>
                    <span className="font-mono text-[10px] text-blue-400 bg-blue-950/40 border border-blue-900/40 px-1.5 py-0.5 rounded">
                      {f.confidence.toFixed(2)}
                    </span>
                    <span className="font-mono text-[10px] text-zinc-600">
                      {f.confidence >= 0.85 ? 'High' : f.confidence >= 0.7 ? 'Medium' : 'Low'}
                    </span>
                  </div>
                )}

                {/* Signals */}
                <div className="space-y-1.5 mb-4 flex-1">
                  {f.signals.map(s => (
                    <div key={s} className="flex items-start gap-2">
                      <span className="text-zinc-700 font-mono text-xs mt-0.5 flex-shrink-0">›</span>
                      <span className="text-[11px] text-zinc-600 font-mono leading-snug">{s}</span>
                    </div>
                  ))}
                </div>

                {/* Recommended action */}
                <div className="pt-3 border-t border-zinc-800">
                  <div className="font-mono text-[10px] text-zinc-700 mb-1">recommended action</div>
                  <div className="text-[11px] text-zinc-500 font-mono leading-snug">{f.action}</div>
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
