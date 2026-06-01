import Nav from './components/Nav'
import Hero from './components/Hero'
import DashboardPreview from './components/DashboardPreview'
import Problem from './components/Problem'
import HowItWorks from './components/HowItWorks'
import DetectionCategories from './components/DetectionCategories'
import Architecture from './components/Architecture'
import SampleFindings from './components/SampleFindings'
import ReportPreview from './components/ReportPreview'
import StagedValidation from './components/StagedValidation'
import Roadmap from './components/Roadmap'
import CTA from './components/CTA'
import Footer from './components/Footer'

export default function App() {
  return (
    <div className="min-h-screen bg-zinc-950">
      <Nav />
      <main>
        <Hero />
        <DashboardPreview />
        <Problem />
        <HowItWorks />
        <DetectionCategories />
        <Architecture />
        <SampleFindings />
        <ReportPreview />
        <StagedValidation />
        <Roadmap />
        <CTA />
      </main>
      <Footer />
    </div>
  )
}
