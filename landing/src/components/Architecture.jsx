import { motion } from 'framer-motion'
import { ChevronRight } from 'lucide-react'

const NODES = [
  {
    id: 'input',
    label: 'Synthetic Logs',
    sub: 'test data generator',
    stage: 'input',
    color: 'zinc',
  },
  {
    id: 'ingestion',
    label: 'Ingestion',
    sub: 'CSV/JSON usage logs',
    stage: '1',
    color: 'teal',
  },
  {
    id: 'heuristic',
    label: 'Heuristic Detection',
    sub: 'statistical waste detection',
    stage: '1',
    color: 'blue',
  },
  {
    id: 'savings',
    label: 'Savings Estimation',
    sub: 'projected cost optimization',
    stage: '1',
    color: 'blue',
  },
  {
    id: 'findings',
    label: 'Findings',
    sub: 'normalized schema layer',
    stage: 'boundary',
    color: 'emerald',
  },
  {
    id: 'report',
    label: 'Report Generation',
    sub: 'Markdown + JSON output',
    stage: 'boundary',
    color: 'emerald',
  },
  {
    id: 'quality',
    label: 'Quality Evaluation',
    sub: 'output equivalence scoring',
    stage: '2',
    color: 'violet',
  },
]

const NODE_COLORS = {
  zinc: {
    border: 'border-zinc-700',
    bg: 'bg-zinc-900',
    label: 'text-zinc-300',
    sub: 'text-zinc-600',
  },
  teal: {
    border: 'border-teal-800/70',
    bg: 'bg-teal-950/30',
    label: 'text-teal-300',
    sub: 'text-teal-700',
  },
  blue: {
    border: 'border-blue-800/70',
    bg: 'bg-blue-950/30',
    label: 'text-blue-300',
    sub: 'text-blue-800',
  },
  emerald: {
    border: 'border-emerald-800/70',
    bg: 'bg-emerald-950/30',
    label: 'text-emerald-300',
    sub: 'text-emerald-800',
  },
  violet: {
    border: 'border-violet-800/70',
    bg: 'bg-violet-950/30',
    label: 'text-violet-300',
    sub: 'text-violet-800',
  },
}

function PipelineNode({ node }) {
  const c = NODE_COLORS[node.color]
  return (
    <div className={`flex-shrink-0 w-36 rounded-lg border ${c.border} ${c.bg} px-3 py-3`}>
      <div className={`text-[11px] font-semibold leading-snug ${c.label}`}>{node.label}</div>
      <div className={`text-[10px] mt-1 leading-snug ${c.sub}`}>{node.sub}</div>
    </div>
  )
}

export default function Architecture() {
  return (
    <section className="py-24 px-6 section-divider" id="architecture">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-12"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Architecture</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            A modular pipeline with enforced stage boundaries.
          </h2>
          <p className="text-zinc-400 text-[15px] max-w-2xl leading-relaxed">
            Each stage receives typed input and returns typed output. The report writer only receives{' '}
            <code className="font-mono text-zinc-300 bg-zinc-900 px-1.5 py-0.5 rounded text-xs border border-zinc-800">FindingRecord</code>{' '}
            objects — it never imports from detection modules. Detection never calls external APIs.
          </p>
        </motion.div>

        {/* Pipeline flow */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="relative"
        >
          {/* Scrollable pipeline */}
          <div className="overflow-x-auto pb-4">
            <div className="flex items-center min-w-max gap-0 py-2">
              {NODES.map((node, i) => (
                <div key={node.id} className="flex items-center">
                  <PipelineNode node={node} />
                  {i < NODES.length - 1 && (
                    <ChevronRight className="w-4 h-4 text-zinc-700 flex-shrink-0 mx-1" />
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Stage labels */}
          <div className="mt-6 flex flex-col sm:flex-row gap-3">
            <div className="flex items-start gap-3 flex-1 bg-blue-950/20 border border-blue-900/40 rounded-lg px-4 py-3">
              <div className="flex-shrink-0 mt-0.5 w-2 h-2 rounded-full bg-blue-500 ring-4 ring-blue-500/10" />
              <div>
                <div className="text-xs font-mono font-medium text-blue-400 mb-1">Stage 1 · Heuristic Analysis</div>
                <div className="text-xs text-zinc-600 leading-relaxed">
                  Ingestion → Heuristic Detection → Savings Estimation.
                  Purely statistical — no external API calls. Confidence capped at 0.85.
                </div>
              </div>
            </div>
            <div className="flex items-start gap-3 flex-1 bg-zinc-900/60 border border-zinc-800 rounded-lg px-4 py-3">
              <div className="flex-shrink-0 mt-0.5 w-2 h-2 rounded-full bg-emerald-500 ring-4 ring-emerald-500/10" />
              <div>
                <div className="text-xs font-mono font-medium text-emerald-400 mb-1">Findings Layer · Reporting</div>
                <div className="text-xs text-zinc-600 leading-relaxed">
                  Normalized <code className="font-mono">FindingRecord</code> schema.
                  Report writer has no knowledge of how findings were produced.
                </div>
              </div>
            </div>
            <div className="flex items-start gap-3 flex-1 bg-violet-950/20 border border-violet-900/40 rounded-lg px-4 py-3">
              <div className="flex-shrink-0 mt-0.5 w-2 h-2 rounded-full bg-violet-500 ring-4 ring-violet-500/10" />
              <div>
                <div className="text-xs font-mono font-medium text-violet-400 mb-1">Stage 2 · Quality Validation</div>
                <div className="text-xs text-zinc-600 leading-relaxed">
                  Confirms optimization is safe, not just cheap.
                  Designed for LLM-as-judge upgrade without interface changes.
                </div>
              </div>
            </div>
          </div>

          {/* Architecture image */}
          <div className="mt-8">
            <img
              src="/assets/pipeline.png"
              alt="GetWeka pipeline architecture diagram"
              className="w-full rounded-xl border border-zinc-800 opacity-90"
              onError={e => { e.currentTarget.style.display = 'none' }}
            />
          </div>
        </motion.div>

        {/* Module map */}
        <div className="mt-10 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {[
            { file: 'src/detection/heuristic.py', label: 'Stage 1 heuristic detection', tag: 'Stage 1' },
            { file: 'src/detection/model_overkill.py', label: 'Savings estimation', tag: 'Stage 1.5' },
            { file: 'src/reporting/findings.py', label: 'Normalized output schema', tag: 'Boundary' },
            { file: 'src/evaluation/quality_evaluator.py', label: 'Output equivalence scoring', tag: 'Stage 2' },
          ].map(({ file, label, tag }) => (
            <div key={file} className="bg-zinc-900 border border-zinc-800 rounded-lg px-4 py-3">
              <div className="font-mono text-[10px] text-zinc-500 mb-1.5 truncate">{file}</div>
              <div className="text-xs text-zinc-400">{label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
