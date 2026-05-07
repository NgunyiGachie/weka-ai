import { Github, Linkedin, Mail } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="border-t border-zinc-800/60 px-6 py-10">
      <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
        <div>
          <div className="flex items-center gap-2.5 mb-1.5">
            <span className="text-sm font-semibold text-zinc-300">GetWeka</span>
            <span className="text-xs text-zinc-700 font-mono">AI Spend Intelligence</span>
          </div>
          <p className="text-xs text-zinc-600 max-w-xs leading-relaxed">
            Offline AI workload analysis. Detect model overkill, estimate savings,
            validate routing changes.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href="https://github.com/NgunyiGachie/weka-ai"
            target="_blank"
            rel="noopener noreferrer"
            className="p-2 text-zinc-600 hover:text-zinc-300 transition-colors rounded-md hover:bg-zinc-900"
            aria-label="GitHub"
          >
            <Github className="w-4 h-4" />
          </a>
          <a
            href="https://linkedin.com"
            target="_blank"
            rel="noopener noreferrer"
            className="p-2 text-zinc-600 hover:text-zinc-300 transition-colors rounded-md hover:bg-zinc-900"
            aria-label="LinkedIn"
          >
            <Linkedin className="w-4 h-4" />
          </a>
          <a
            href="mailto:antogachie@gmail.com"
            className="p-2 text-zinc-600 hover:text-zinc-300 transition-colors rounded-md hover:bg-zinc-900"
            aria-label="Email"
          >
            <Mail className="w-4 h-4" />
          </a>
        </div>
      </div>

      <div className="max-w-6xl mx-auto mt-8 pt-6 border-t border-zinc-800/40 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <p className="text-xs text-zinc-700">
          Open source. Standard Python. No external dependencies at detection time.
        </p>
        <p className="text-xs text-zinc-700 font-mono">MIT License</p>
      </div>
    </footer>
  )
}
