import { motion } from 'framer-motion'
import { Terminal, ArrowRight } from 'lucide-react'

export default function CTA() {
  return (
    <section className="py-24 px-6 section-divider" id="cta">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="max-w-2xl"
        >
          <p className="text-xs font-mono text-blue-400 uppercase tracking-widest mb-3">Get started</p>
          <h2 className="text-3xl font-semibold text-zinc-100 mb-4 tracking-tight">
            Start with your own usage logs.
          </h2>
          <p className="text-zinc-400 text-[15px] leading-relaxed mb-8">
            GetWeka runs entirely offline — no accounts, no data upload required. Point it at a CSV or JSON
            export from your provider and get a findings report in under a minute.
          </p>

          {/* CLI quickstart */}
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 mb-8 font-mono text-sm">
            <div className="text-zinc-600 text-xs mb-3">Install and run</div>
            <div className="space-y-1.5">
              <div className="text-zinc-500">
                <span className="text-zinc-700">$</span>{' '}
                <span className="text-zinc-400">git clone https://github.com/NgunyiGachie/weka-ai</span>
              </div>
              <div className="text-zinc-500">
                <span className="text-zinc-700">$</span>{' '}
                <span className="text-zinc-400">pip install -r requirements.txt</span>
              </div>
              <div className="text-zinc-500">
                <span className="text-zinc-700">$</span>{' '}
                <span className="text-emerald-400">python src/main.py --input usage_logs.csv --day-span 30</span>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            <a
              href="https://github.com/NgunyiGachie/weka-ai"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-zinc-100 text-zinc-900 text-sm font-medium hover:bg-white transition-colors"
            >
              <Terminal className="w-4 h-4" />
              View on GitHub
            </a>
            <a
              href="mailto:antogachie@gmail.com?subject=Weka AI Workload Audit"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-zinc-700 bg-zinc-900 text-zinc-200 text-sm font-medium hover:bg-zinc-800 transition-colors"
            >
              Request a workload audit
              <ArrowRight className="w-3.5 h-3.5" />
            </a>
          </div>

          <p className="mt-6 text-xs text-zinc-600">
            Input schema:{' '}
            <code className="font-mono text-zinc-500">model, task_type, feature_tag, input_tokens, output_tokens, cost_usd</code>
            {' '}— CSV or JSON. No account required.
          </p>
        </motion.div>
      </div>
    </section>
  )
}
