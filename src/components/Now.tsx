import { Music, Code2, Video } from 'lucide-react';

const Now = () => {
  return (
    <section className="py-16 px-4 md:px-8 max-w-4xl mx-auto z-10 relative">
      <div className="bg-gradient-to-br from-indigo-50 to-slate-50 border border-indigo-100 p-8 rounded-3xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-200/20 rounded-full blur-3xl -mr-16 -mt-16"></div>
        
        <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center gap-2">
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
          </span>
          Now
        </h2>

        <div className="grid md:grid-cols-3 gap-6">
          <div className="bg-white/60 p-4 rounded-xl border border-white/40 shadow-sm">
            <div className="flex items-center gap-2 text-indigo-600 mb-2">
              <Code2 className="w-4 h-4" />
              <span className="text-sm font-semibold uppercase tracking-wider">Learning</span>
            </div>
            <p className="text-slate-700 font-medium">React Server Components & Next.js 14</p>
          </div>

          <div className="bg-white/60 p-4 rounded-xl border border-white/40 shadow-sm">
             <div className="flex items-center gap-2 text-pink-600 mb-2">
              <Video className="w-4 h-4" />
              <span className="text-sm font-semibold uppercase tracking-wider">Editing</span>
            </div>
             <p className="text-slate-700 font-medium">Vlog: Summer in Chengdu</p>
          </div>

          <div className="bg-white/60 p-4 rounded-xl border border-white/40 shadow-sm group cursor-default">
             <div className="flex items-center gap-2 text-emerald-600 mb-2">
              <Music className="w-4 h-4 group-hover:animate-spin" />
              <span className="text-sm font-semibold uppercase tracking-wider">Listening</span>
            </div>
             <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-slate-200 rounded-md overflow-hidden shrink-0">
                    <img src="https://i.scdn.co/image/ab67616d0000b2734107144e54546554523c1071" alt="Album Art" className="w-full h-full object-cover" />
                </div>
                <div className="overflow-hidden">
                    <p className="text-slate-700 font-medium text-sm truncate">Cornfield Chase</p>
                    <p className="text-slate-500 text-xs truncate">Hans Zimmer</p>
                </div>
             </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Now;
