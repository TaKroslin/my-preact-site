import ParticlesBackground from './components/ParticlesBackground';
import Hero from './components/Hero';
import About from './components/About';
import Skills from './components/Skills';
import Now from './components/Now';
import RadioStatus from './components/RadioStatus';
import QuickLinks from './components/QuickLinks';
import Contact from './components/Contact';

export function App() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 font-sans selection:bg-indigo-100 selection:text-indigo-900 overflow-x-hidden">
      <ParticlesBackground />
      
      <main className="relative">
        <Hero />
        <About />
        <Skills />
        <Now />
        <RadioStatus />
        <QuickLinks />
        <Contact />
      </main>
    </div>
  );
}
