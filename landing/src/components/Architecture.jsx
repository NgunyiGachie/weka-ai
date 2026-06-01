import { motion } from 'framer-motion'

const INPUT_FIELDS = [
  { field: 'model',        type: 'string',  example: '"claude-opus-4-7"' },
  { field: 'task_type',    type: 'string',  example: '"classification"' },
  { field: 'feature_tag',  type: 'string',  example: '"email-classifier"' },
  { field: 'input_tokens', type: 'integer', example: '368' },
  { field: 'output_tokens',type: 'integer', example: '32' },
  { field: 'cost_usd',     type: 'float',   example: '0.0148' },
]

const STAGES = [
  {
    id: 'stage1',
    label: 'Stage 1',
    sublabel: 'Heuristic Analysis',
    color: 'blue',
    constraint: 'No external API calls · confidence capped at 0.85',
    nodes: [
      { label: 'Ingestion', sub: 'CSV / JSON loader', file: 'src/ingestion/loader.py' },
      { label: 'Normalisation', sub: 'schema enforcement', file: 'src/normalisation/normaliser.py' },
      { label: 'Heuristic Detection', sub: 'waste candidate flagging', file: 'src/detection/heuristic.py' },
      { label: 'Savings Estimation', sub: 'projected cost delta', file: 'src/detection/model_overkill.py' },
    ],
  },
  {
    id: 'boundary',
    label: 'Findings Layer',
    sublabel: 'Schema Boundary',
    color: 'emerald',
    constraint: 'Report writer never imports from detection modules',
    nodes: [
      { label: 'FindingRecord', sub: 'normalized output schema', file: 'src/reporting/findings.py' },
      { label: 'Report Generation', sub: 'Markdown + JSON output', file: 'src/reporting/report_writer.py' },
    ],
  },
  {
    id: 'stage2',
    label: 'Stage 2',
    sublabel: 'Quality Validation',
    color: 'violet',
    constraint: 'Designed for LLM-as-judge upgrade without interface changes',
    nodes: [
      { label: 'Quality Evaluation', sub: 'output equivalence scoring', file: 'src/evaluation/quality_evaluator.py' },
    ],
  },
]

const COLOR = {
  blue:    { border: 'border-blue-900/50',    bg: 'bg-blue-950/20',    label: 'text-blue-400',    badge: 'bg-blue-500/10 border-blue-500/20',    dot: 'bg-blue-500',    nodeBorder: 'border-blue-900/40',    nodeBg: 'bg-blue-950/15',    nodeLabel: 'text-blue-300', nodeSub: 'text-blue-800/80' },
  emerald: { border: 'border-emerald-900/50', bg: 'bg-emerald-950/20', label: 'text-emerald-400', badge: 'bg-emerald-500/10 border-emerald-500/20', dot: 'bg-emerald-500', nodeBorder: 'border-emerald-900/40', nodeBg: 'bg-emerald-950/15', nodeLabel: 'text-emerald-300', nodeSub: 'text-emerald-800/80' },
  violet:  { border: 'border-violet-900/50',  bg: 'bg-violet-950/20',  label: 'text-violet-400',  badge: 'bg-violet-500/10 border-violet-500/20',  dot: 'bg-violet-500',  nodeBorder: 'border-violet-900/40',  nodeBg: 'bg-violet-950/15',  nodeLabel: 'text-violet-300',  nodeSub: 'text-violet-800/80' },
}

function Arrow() {
  return (
    <div className="flex justify-center py-2">
      <div className="flex flex-col items-center gap-0.5">
        <div className="w-px h-4 bg-zinc-800" />
        <div className="w-0 h-0 border-l-[5px] border-l-transparent border-r-[5px] border-r-transparent border-t-[6px] border-t-zinc-700" />
      </div>
    </div>
  )
}

export default function Architecture() {
  return (
    <section className="py-20 px-6 section-divider" id="architecture">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mb-10"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Architecture</p>
          <h2 className="text-2xl font-semibold text-zinc-100 mb-3 tracking-tight">
            Modular pipeline with enforced stage boundaries.
          </h2>
          <p className="text-sm text-zinc-500 max-w-xl leading-relaxed">
            Typed input → typed output at each stage. The report writer only receives{' '}
            <code className="font-mono text-zinc-400 bg-zinc-900 px-1.5 py-0.5 rounded text-xs border border-zinc-800">FindingRecord</code>{' '}
            objects. Detection never calls external APIs.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-[1fr_320px] gap-6">

          {/* Pipeline column */}
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
          >
            {/* Input block */}
            <div className="border border-zinc-800 rounded-xl overflow-hidden mb-0">
              <div className="px-4 py-2.5 bg-zinc-900 border-b border-zinc-800 flex items-center justify-between">
                <span className="font-mono text-[10px] text-zinc-500 uppercase tracking-wider">Input</span>
                <span className="font-mono text-[10px] text-zinc-700">CSV · JSON</span>
              </div>
              <div className="p-4 bg-zinc-950">
                <div className="flex flex-wrap gap-2">
                  {INPUT_FIELDS.map(({ field, type, example }) => (
                    <div key={field} className="flex items-center gap-1.5 px-2.5 py-1.5 bg-zinc-900 border border-zinc-800 rounded-lg">
                      <span className="font-mono text-[11px] text-zinc-300">{field}</span>
                      <span className="font-mono text-[10px] text-zinc-700">{type}</span>
                    </div>
                  ))}
                </div>
                <div className="mt-3 font-mono text-[10px] text-zinc-700">
                  example: {'{'}model: "claude-opus-4-7", task_type: "classification", input_tokens: 368, output_tokens: 32, cost_usd: 0.0148{'}'}
                </div>
              </div>
            </div>

            {/* Stage blocks */}
            {STAGES.map((stage, si) => {
              const c = COLOR[stage.color]
              return (
                <div key={stage.id}>
                  <Arrow />
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.35, delay: si * 0.07 }}
                    className={`border ${c.border} ${c.bg} rounded-xl overflow-hidden`}
                  >
                    <div className="px-4 py-2.5 border-b border-zinc-800/60 flex items-center justify-between">
                      <div className="flex items-center gap-2.5">
                        <span className={`font-mono text-[10px] font-semibold px-2 py-0.5 rounded border ${c.badge} ${c.label}`}>
                          {stage.label}
                        </span>
                        <span className="text-xs text-zinc-400 font-medium">{stage.sublabel}</span>
                      </div>
                      <span className="font-mono text-[10px] text-zinc-700 hidden md:block">{stage.constraint}</span>
                    </div>

                    <div className="p-4">
                      <div className="flex flex-wrap gap-2">
                        {stage.nodes.map((node, ni) => (
                          <div key={node.label} className="flex items-center gap-0">
                            <div className={`rounded-lg border ${c.nodeBorder} ${c.nodeBg} px-3 py-2.5`}>
                              <div className={`font-mono text-[11px] font-semibold ${c.nodeLabel}`}>{node.label}</div>
                              <div className={`font-mono text-[10px] mt-0.5 ${c.nodeSub}`}>{node.sub}</div>
                            </div>
                            {ni < stage.nodes.length - 1 && (
                              <div className="px-1.5 text-zinc-700 text-xs font-mono">→</div>
                            )}
                          </div>
                        ))}
                      </div>

                      {/* Constraint on mobile */}
                      <div className="mt-3 font-mono text-[10px] text-zinc-700 md:hidden">
                        {stage.constraint}
                      </div>
                    </div>
                  </motion.div>
                </div>
              )
            })}
          </motion.div>

          {/* Module map sidebar */}
          <motion.div
            initial={{ opacity: 0, x: 12 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: 0.1 }}
            className="space-y-3"
          >
            <div className="font-mono text-[10px] text-zinc-600 uppercase tracking-wider mb-4 px-1">Module Map</div>

            {[
              { file: 'src/detection/heuristic.py',          label: 'Heuristic candidate detection',   tag: 'Stage 1',    color: 'text-blue-400 bg-blue-500/10 border-blue-500/20' },
              { file: 'src/detection/model_overkill.py',     label: 'Savings estimation logic',        tag: 'Stage 1.5',  color: 'text-blue-400 bg-blue-500/10 border-blue-500/20' },
              { file: 'src/reporting/findings.py',           label: 'FindingRecord schema',            tag: 'Boundary',   color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' },
              { file: 'src/reporting/report_writer.py',      label: 'Markdown + JSON report output',   tag: 'Boundary',   color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' },
              { file: 'src/evaluation/quality_evaluator.py', label: 'Output equivalence scoring',      tag: 'Stage 2',    color: 'text-violet-400 bg-violet-500/10 border-violet-500/20' },
              { file: 'src/ingestion/loader.py',             label: 'CSV / JSON log ingestion',        tag: 'Ingest',     color: 'text-zinc-400 bg-zinc-800 border-zinc-700' },
              { file: 'src/normalisation/normaliser.py',     label: 'Schema normalisation layer',      tag: 'Ingest',     color: 'text-zinc-400 bg-zinc-800 border-zinc-700' },
            ].map(({ file, label, tag, color }) => (
              <div key={file} className="bg-zinc-900 border border-zinc-800 rounded-lg px-4 py-3">
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <code className="font-mono text-[10px] text-zinc-500 truncate block">{file}</code>
                  <span className={`font-mono text-[9px] font-medium px-1.5 py-0.5 rounded border flex-shrink-0 ${color}`}>
                    {tag}
                  </span>
                </div>
                <div className="text-xs text-zinc-500">{label}</div>
              </div>
            ))}

            {/* Invariants */}
            <div className="mt-4 pt-4 border-t border-zinc-800 space-y-2">
              <div className="font-mono text-[10px] text-zinc-600 uppercase tracking-wider mb-3">Pipeline Invariants</div>
              {[
                'Detection modules never call external APIs',
                'Report writer only receives FindingRecord objects',
                'Savings are skipped if pricing is unknown',
                'Stage 1 confidence is capped at 0.85',
              ].map(inv => (
                <div key={inv} className="flex items-start gap-2">
                  <span className="font-mono text-[10px] text-zinc-700 mt-0.5 flex-shrink-0">›</span>
                  <span className="font-mono text-[10px] text-zinc-600 leading-snug">{inv}</span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  )
}
