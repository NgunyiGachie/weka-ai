import { motion } from 'framer-motion'
import { TrendingUp, EyeOff, ShieldAlert, Layers } from 'lucide-react'

const PROBLEMS = [
  {
    icon: Layers,
    title: 'Flagship models on mechanical tasks',
    body: 'Classification, sentiment labeling, entity tagging, and intent routing produce short, deterministic outputs. A flagship model adds latency and cost without improving the result.',
  },
  {
    icon: EyeOff,
    title: 'No visibility into routing economics',
    body: 'Usage logs tell you what you spent. They don\'t tell you what you could have spent, where the gap is, or which routes are the highest-leverage targets.',
  },
  {
    icon: TrendingUp,
    title: 'Spend compounds quietly',
    body: 'A product at $2k/month in LLM spend can reach $40k/month within a year — not because the product grew 20×, but because routing decisions made during prototyping were never revisited.',
  },
  {
    icon: ShieldAlert,
    title: 'Optimization without validation is risky',
    body: 'Switching models without testing output equivalence is a reliability risk. Some tasks genuinely need flagship models. Treating every route as interchangeable causes incidents.',
  },
]

const WASTEFUL_EXAMPLES = [
  {
    feature: 'email-classifier',
    task: 'classification',
    model: 'claude-opus-4-7',
    tokens: '368 avg input · 32 avg output',
    note: 'Flagship reasoning on a binary label task.',
  },
  {
    feature: 'content-tagger',
    task: 'tagging',
    model: 'claude-opus-4-7',
    tokens: '210 avg input · 20 avg output',
    note: 'Structured tag extraction. Output rarely exceeds 30 tokens.',
  },
  {
    feature: 'fraud-review',
    task: 'classification',
    model: 'gpt-4o-2024-05-13',
    tokens: '600 avg input · 34 avg output',
    note: '97% cost reduction possible with gpt-4o-mini.',
  },
]

export default function Problem() {
  return (
    <section className="py-24 px-6 section-divider" id="problem">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-14"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">The Problem</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            AI routing decisions made during prototyping<br className="hidden md:block" /> don't get revisited.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Engineering teams pick a powerful model because it's reliable. The product ships. The routing
            never gets optimized. The bill grows.
          </p>
        </motion.div>

        {/* Problem cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-14">
          {PROBLEMS.map(({ icon: Icon, title, body }) => (
            <div key={title} className="bg-zinc-900 border border-zinc-800 rounded-xl p-6 hover:border-zinc-700 transition-colors">
              <Icon className="w-5 h-5 text-zinc-500 mb-4" />
              <h3 className="text-sm font-semibold text-zinc-200 mb-2">{title}</h3>
              <p className="text-sm text-zinc-500 leading-relaxed">{body}</p>
            </div>
          ))}
        </div>

        {/* Wasteful routing examples */}
        <div>
          <p className="text-xs font-mono text-zinc-600 uppercase tracking-widest mb-4">Observed wasteful routes</p>
          <div className="space-y-2">
            {WASTEFUL_EXAMPLES.map(({ feature, task, model, tokens, note }) => (
              <div
                key={feature}
                className="flex flex-col sm:flex-row sm:items-center gap-3 sm:gap-6 bg-zinc-900/60 border border-zinc-800 rounded-lg px-5 py-4"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span className="font-mono text-xs text-amber-400 bg-amber-400/10 px-2 py-0.5 rounded border border-amber-400/20 whitespace-nowrap">
                    {task}
                  </span>
                  <span className="font-mono text-xs text-zinc-300 truncate">{feature}</span>
                </div>
                <div className="font-mono text-xs text-zinc-500 whitespace-nowrap">
                  model: <span className="text-zinc-400">{model}</span>
                </div>
                <div className="font-mono text-xs text-zinc-600 hidden lg:block whitespace-nowrap">{tokens}</div>
                <div className="text-xs text-zinc-600 sm:ml-auto italic">{note}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
