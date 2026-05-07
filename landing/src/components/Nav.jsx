import { Github } from 'lucide-react'

export default function Nav() {
  return (
    <header className="fixed top-0 left-0 right-0 z-50 border-b border-zinc-800/60 bg-zinc-950/90 backdrop-blur-sm">
      <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-sm font-semibold text-zinc-100 tracking-tight">GetWeka</span>
          <span className="hidden sm:block text-xs text-zinc-600 font-mono border-l border-zinc-800 pl-3">
            AI Spend Intelligence
          </span>
        </div>

        <nav className="flex items-center gap-1">
          <a href="#how-it-works" className="hidden md:block px-3 py-1.5 text-sm text-zinc-400 hover:text-zinc-200 transition-colors rounded-md hover:bg-zinc-900">
            How it works
          </a>
          <a href="#architecture" className="hidden md:block px-3 py-1.5 text-sm text-zinc-400 hover:text-zinc-200 transition-colors rounded-md hover:bg-zinc-900">
            Architecture
          </a>
          <a href="#roadmap" className="hidden md:block px-3 py-1.5 text-sm text-zinc-400 hover:text-zinc-200 transition-colors rounded-md hover:bg-zinc-900">
            Roadmap
          </a>
          <a
            href="https://github.com/NgunyiGachie/weka-ai"
            target="_blank"
            rel="noopener noreferrer"
            className="p-2 text-zinc-400 hover:text-zinc-200 transition-colors rounded-md hover:bg-zinc-900 ml-1"
          >
            <Github className="w-4 h-4" />
          </a>
          <a
            href="#cta"
            className="ml-2 px-3 py-1.5 text-xs font-medium rounded-md bg-zinc-100 text-zinc-900 hover:bg-white transition-colors"
          >
            Request Audit
          </a>
        </nav>
      </div>
    </header>
  )
}
