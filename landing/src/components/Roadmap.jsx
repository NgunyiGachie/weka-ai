import { motion } from 'framer-motion'
import { CheckCircle2, Circle, Clock } from 'lucide-react'

const ITEMS = [
  {
    status: 'done',
    label: 'Model Overkill Detection',
    sub: 'Stage 1 + 1.5',
    desc: 'Statistical heuristics identify flagship models on low-complexity tasks. Savings estimated from token counts and published pricing.',
    tags: ['heuristic.py', 'model_overkill.py'],
  },
  {
    status: 'done',
    label: 'Quality Equivalence Evaluation',
    sub: 'Stage 2',
    desc: 'Deterministic text similarity evaluator. Per-task thresholds. Designed for LLM-as-judge upgrade without interface changes.',
    tags: ['quality_evaluator.py'],
  },
  {
    status: 'planned',
    label: 'Prompt Cache Miss Detection',
    sub: 'Near-term',
    desc: 'Flag call groups where repetitive shared prefixes are not using provider prompt caching. High ROI for RAG pipelines and system-prompt-heavy applications.',
    tags: ['prompt_cache_miss.py'],
  },
  {
    status: 'planned',
    label: 'Context Window Inflation',
    sub: 'Near-term',
    desc: 'Detect calls where the context window is significantly larger than the tokens actually consumed. Indicates over-generous truncation limits.',
    tags: ['context_inflation.py'],
  },
  {
    status: 'planned',
    label: 'Batch vs Real-Time Mismatch',
    sub: 'Medium-term',
    desc: 'Identify workloads using synchronous APIs for work that could run cheaper as async batch jobs — OpenAI Batch API, Anthropic Message Batches.',
    tags: ['batch_mismatch.py'],
  },
  {
    status: 'planned',
    label: 'Embedding Redundancy',
    sub: 'Medium-term',
    desc: 'Detect repeated embedding calls on identical or near-identical inputs where caching would eliminate the spend.',
    tags: ['embedding_redundancy.py'],
  },
  {
    status: 'planned',
    label: 'Agent Spend Ceiling Absence',
    sub: 'Medium-term',
    desc: 'Flag agentic loops without token budgets or iteration limits accumulating unbounded cost.',
    tags: ['agent_ceiling.py'],
  },
  {
    status: 'future',
    label: 'LLM-as-Judge Stage 2',
    sub: 'Future',
    desc: 'Replace deterministic text similarity with Claude-scored output rubrics. Same public interface — evaluate_output_pair() → QualityEvaluationResult.',
    tags: ['quality_evaluator.py', 'upgrade'],
  },
]

const STATUS = {
  done: { icon: CheckCircle2, color: 'text-emerald-500', bg: 'bg-emerald-500/10 border-emerald-500/20', label: 'Live' },
  planned: { icon: Clock, color: 'text-blue-400', bg: 'bg-blue-500/10 border-blue-500/20', label: 'Planned' },
  future: { icon: Circle, color: 'text-zinc-600', bg: 'bg-zinc-800 border-zinc-700', label: 'Future' },
}

export default function Roadmap() {
  return (
    <section className="py-24 px-6 section-divider" id="roadmap">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-12"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Roadmap</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            Model overkill is one waste pattern.<br className="hidden md:block" /> Six more are planned.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Each waste detection routine is a self-contained module. The pipeline
            architecture supports adding new routines without modifying existing ones.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {ITEMS.map((item, i) => {
            const { icon: Icon, color, bg, label } = STATUS[item.status]
            return (
              <motion.div
                key={item.label}
                initial={{ opacity: 0, y: 10 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.3, delay: i * 0.04 }}
                className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 hover:border-zinc-700 transition-colors flex flex-col"
              >
                <div className="flex items-center justify-between mb-4">
                  <Icon className={`w-4 h-4 ${color}`} />
                  <span className={`text-[10px] font-mono font-medium px-2 py-0.5 rounded border ${bg} ${color}`}>
                    {label}
                  </span>
                </div>

                <h3 className="text-sm font-semibold text-zinc-200 mb-1.5 leading-snug">{item.label}</h3>
                <p className="text-[12px] text-zinc-500 leading-relaxed flex-1">{item.desc}</p>

                <div className="flex flex-wrap gap-1.5 mt-4 pt-3 border-t border-zinc-800">
                  {item.tags.map(tag => (
                    <span key={tag} className="font-mono text-[10px] text-zinc-600 bg-zinc-950 border border-zinc-800 px-2 py-0.5 rounded">
                      {tag}
                    </span>
                  ))}
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
