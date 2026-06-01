import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { ArrowRight, FileText, ChevronRight } from 'lucide-react'

const LINES = [
  { t: '$ getweka analyze --input usage_logs.csv --day-span 30', c: 'text-zinc-300' },
  { t: '', c: '' },
  { t: 'Ingesting events...', c: 'text-zinc-600' },
  { t: '──────────────────────────────────────────────────', c: 'text-zinc-800' },
  { t: '  Events loaded:             5,000', c: 'text-zinc-400' },
  { t: '  Providers detected:        3  (Anthropic · OpenAI · Google)', c: 'text-zinc-400' },
  { t: '  Candidates detected:       8', c: 'text-zinc-400' },
  { t: '  Findings generated:        8', c: 'text-zinc-400' },
  { t: '  Est. monthly savings:      $39.92', c: 'text-emerald-400' },
  { t: '  Est. annual  savings:      $479.08', c: 'text-emerald-400' },
  { t: '', c: '' },
  { t: 'Findings by projected savings:', c: 'text-zinc-500' },
  { t: '  1  email-classifier   classification    claude-opus-4-7 → claude-sonnet   $11.69/mo', c: 'text-amber-400' },
  { t: '  2  entity-tagger      entity_extract    claude-opus-4-7 → claude-sonnet   $10.11/mo', c: 'text-amber-400' },
  { t: '  3  review-sentiment   sentiment_anal    claude-opus-4-7 → claude-sonnet    $8.53/mo', c: 'text-amber-400' },
  { t: '  4  fraud-review       classification    gpt-4o          → gpt-4o-mini      $3.01/mo', c: 'text-amber-400' },
  { t: '  5  content-tagger     tagging           claude-opus-4-7 → claude-sonnet    $2.74/mo', c: 'text-amber-400' },
  { t: '', c: '' },
  { t: '  Report : outputs/report.md', c: 'text-zinc-600' },
  { t: '  JSON   : outputs/findings.json', c: 'text-zinc-600' },
]

function Terminal() {
  const [count, setCount] = useState(0)
  const done = count >= LINES.length

  useEffect(() => {
    let i = 0
    const id = setInterval(() => {
      if (i < LINES.length) { setCount(++i) } else clearInterval(id)
    }, 48)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="rounded-xl border border-zinc-800 overflow-hidden shadow-xl shadow-black/30">
      {/* Window chrome */}
      <div className="flex items-center gap-1.5 px-4 py-3 bg-zinc-900 border-b border-zinc-800">
        <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
        <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
        <div className="w-2.5 h-2.5 rounded-full bg-zinc-700" />
        <span className="ml-3 text-xs font-mono text-zinc-600">getweka · terminal</span>
        <span className="ml-auto font-mono text-[10px] text-zinc-700">~/projects/myapp</span>
      </div>

      {/* Output */}
      <div className="bg-zinc-950 p-5 font-mono text-[11.5px] leading-[1.75] overflow-x-auto">
        {LINES.slice(0, count).map((line, i) => (
          <div key={i} className={line.c || 'text-transparent select-none'}>
            {line.t || ' '}
          </div>
        ))}
        {!done && (
          <span className="inline-block w-[7px] h-[13px] bg-blue-500/80 animate-pulse" />
        )}
      </div>

      {/* Metrics strip — appears after animation completes */}
      {done && (
        <div className="grid grid-cols-4 border-t border-zinc-800">
          {[
            { label: 'events', value: '5,000', color: 'text-zinc-300' },
            { label: 'findings', value: '8', color: 'text-zinc-300' },
            { label: 'monthly', value: '$39.92', color: 'text-emerald-400' },
            { label: 'annual', value: '$479.08', color: 'text-emerald-400' },
          ].map(({ label, value, color }, i) => (
            <div key={label} className={`px-4 py-3 ${i < 3 ? 'border-r border-zinc-800' : ''}`}>
              <div className="font-mono text-[10px] text-zinc-600 mb-1">{label}</div>
              <div className={`font-mono text-[13px] font-medium tabular-nums ${color}`}>{value}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function Hero() {
  return (
    <section className="pt-28 pb-14 px-6 bg-grid-subtle">
      <div className="max-w-6xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_1.15fr] gap-12 items-start">

          {/* Left column */}
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
          >
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-zinc-800 bg-zinc-900/80 text-xs text-zinc-500 font-mono mb-6">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              AI Workload Intelligence · LLM FinOps
            </div>

            <h1 className="text-[2rem] lg:text-[2.5rem] font-semibold text-zinc-50 leading-[1.12] tracking-tight mb-5">
              Understand exactly where<br />your LLM API spend<br />is going.
            </h1>

            <p className="text-sm text-zinc-400 leading-relaxed mb-8 max-w-[380px]">
              GetWeka analyzes production API usage logs to surface model waste,
              estimate optimization savings, and validate routing changes —
              before they're made.
            </p>

            <div className="flex flex-wrap gap-2.5 mb-10">
              <a
                href="#architecture"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium transition-colors"
              >
                View Architecture <ArrowRight className="w-3.5 h-3.5" />
              </a>
              <a
                href="#report-preview"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-zinc-700 bg-zinc-900 hover:bg-zinc-800 text-zinc-200 text-sm font-medium transition-colors"
              >
                <FileText className="w-3.5 h-3.5" /> Sample Report
              </a>
              <a
                href="#cta"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-zinc-700 bg-zinc-900 hover:bg-zinc-800 text-zinc-200 text-sm font-medium transition-colors"
              >
                Request Audit <ChevronRight className="w-3.5 h-3.5" />
              </a>
            </div>

            <div className="grid grid-cols-3 gap-4 pt-6 border-t border-zinc-800/80">
              <div>
                <div className="font-mono text-lg font-semibold text-zinc-100 tabular-nums">3</div>
                <div className="text-xs text-zinc-600 mt-1 leading-snug">detection stages</div>
              </div>
              <div>
                <div className="font-mono text-lg font-semibold text-emerald-400 tabular-nums">80%</div>
                <div className="text-xs text-zinc-600 mt-1 leading-snug">typical savings on overkill routes</div>
              </div>
              <div>
                <div className="font-mono text-lg font-semibold text-zinc-100 tabular-nums">0</div>
                <div className="text-xs text-zinc-600 mt-1 leading-snug">external APIs required</div>
              </div>
            </div>
          </motion.div>

          {/* Right column */}
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.12 }}
          >
            <Terminal />
          </motion.div>
        </div>
      </div>
    </section>
  )
}
