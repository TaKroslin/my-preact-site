import { motion } from 'framer-motion';
// Removed unused import
// Actually, the prompt asked for "possibly animated". I can do a simple CSS animation or Framer Motion variants.

const Hero = () => {
  return (
    <section className="min-h-[80vh] flex flex-col items-center justify-center text-center px-4 relative z-10">
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="mb-8 relative group"
      >
        <div className="absolute -inset-1 bg-gradient-to-r from-blue-100 to-indigo-100 rounded-full blur opacity-50 group-hover:opacity-75 transition duration-1000"></div>
        <img
          src="https://pic1.imgdb.cn/item/69328494d1e741a32bf1ba21.jpg"
          alt="Takion Kroslin"
          className="relative w-32 h-32 md:w-40 md:h-40 rounded-full object-cover border-4 border-white shadow-xl"
        />
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.8 }}
        className="text-4xl md:text-6xl font-bold text-slate-800 mb-4 tracking-tight"
      >
        Takion Kroslin
      </motion.h1>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5, duration: 0.8 }}
        className="text-lg md:text-xl text-slate-600 font-medium h-8 flex items-center justify-center"
      >
        <span className="bg-clip-text text-transparent bg-gradient-to-r from-indigo-500 to-blue-600">
           Student · Digital Technology Enthusiast · Pianist · Amateur Radio (BD8AQD) · Video Creator
        </span>
      </motion.div>

      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8, duration: 1 }}
        className="mt-8 text-xl md:text-2xl font-serif italic text-slate-500"
      >
        “Build slowly. Think deeply.”
      </motion.p>
      
      <motion.div
         initial={{ opacity: 0 }}
         animate={{ opacity: 1 }}
         transition={{ delay: 1.5, duration: 1 }}
         className="absolute bottom-10 animate-bounce text-slate-400"
      >
        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
        </svg>
      </motion.div>
    </section>
  );
};

export default Hero;
