import { ArrowRight, Mail } from 'lucide-react';

const QuickLinks = () => {
  const scrollToContact = () => {
    document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <section className="py-12 px-4 md:px-8 max-w-4xl mx-auto z-10 relative text-center">
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
        <a 
          href="https://blog.tachino.top" 
          target="_blank" 
          rel="noopener noreferrer"
          className="group px-8 py-3 bg-slate-900 text-white rounded-full font-medium hover:bg-slate-800 transition-all hover:scale-105 active:scale-95 flex items-center gap-2"
        >
          Visit Blog
          <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
        </a>
        
        <button 
          onClick={scrollToContact}
          className="group px-8 py-3 bg-white border border-slate-200 text-slate-700 rounded-full font-medium hover:bg-slate-50 transition-all hover:scale-105 active:scale-95 flex items-center gap-2"
        >
          Contact Me
          <Mail className="w-4 h-4" />
        </button>
      </div>
    </section>
  );
};

export default QuickLinks;
