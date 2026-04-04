const Skills = () => {
  const devSkills = ["Java", "Node.js", "Python", "HTML / CSS / JavaScript", "Git", "Docker"];
  const creativeTools = ["Photoshop", "Premiere Pro", "Lightroom"]; // Added a couple logical ones for a video creator

  return (
    <section className="py-16 px-4 md:px-8 max-w-4xl mx-auto z-10 relative">
       <h2 className="text-3xl font-bold text-slate-800 mb-10 text-center">Skills & Tools</h2>
       
       <div className="space-y-8">
         <div>
            <h3 className="text-center text-slate-500 mb-4 font-medium uppercase tracking-widest text-sm">Development & Tech</h3>
            <div className="flex flex-wrap justify-center gap-3">
              {devSkills.map((skill) => (
                <span key={skill} className="px-4 py-2 bg-white border border-slate-200 rounded-lg text-slate-700 font-medium shadow-sm hover:-translate-y-0.5 transition-transform">
                  {skill}
                </span>
              ))}
            </div>
         </div>
         
         <div>
            <h3 className="text-center text-slate-500 mb-4 font-medium uppercase tracking-widest text-sm">Creative Tools</h3>
             <div className="flex flex-wrap justify-center gap-3">
              {creativeTools.map((tool) => (
                <span key={tool} className="px-4 py-2 bg-white border border-slate-200 rounded-lg text-slate-700 font-medium shadow-sm hover:-translate-y-0.5 transition-transform">
                  {tool}
                </span>
              ))}
            </div>
         </div>
       </div>
    </section>
  );
};

export default Skills;
