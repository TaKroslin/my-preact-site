import { Radio } from 'lucide-react';

const RadioStatus = () => {
  return (
    <section className="py-8 px-4 md:px-8 max-w-4xl mx-auto z-10 relative">
      <div className="bg-slate-900 text-slate-200 p-6 rounded-2xl flex flex-col md:flex-row items-center justify-between gap-4 shadow-xl shadow-indigo-900/10">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-indigo-500/20 rounded-full text-indigo-400">
            <Radio className="w-6 h-6" />
          </div>
          <div>
            <h3 className="font-mono text-xl font-bold tracking-wider text-white">BD8AQD</h3>
            <p className="text-slate-400 text-sm">Amateur Radio Station</p>
          </div>
        </div>
        
        <div className="flex items-center gap-3 bg-slate-800 px-4 py-2 rounded-full border border-slate-700">
           <span className="w-2 h-2 rounded-full bg-slate-500"></span>
           <span className="font-mono text-sm text-slate-300 uppercase">Offline</span>
           {/* Active state example: 
             <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
             <span className="font-mono text-sm text-green-400 uppercase">Listening 145.000</span>
           */}
        </div>
      </div>
    </section>
  );
};

export default RadioStatus;
