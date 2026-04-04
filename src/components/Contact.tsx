import { Mail, Github } from 'lucide-react';
import { FaQq, FaBilibili } from 'react-icons/fa6'; // Using react-icons for specific brand icons

const Contact = () => {
  const contacts = [
    { icon: <Mail className="w-5 h-5" />, label: "Email", value: "takionkroslin@icloud.com", link: "mailto:takionkroslin@icloud.com" },
    { icon: <FaQq className="w-5 h-5" />, label: "QQ", value: "1429079043", link: null }, // QQ usually doesn't have a direct link like this, maybe a copy action
    { icon: <Github className="w-5 h-5" />, label: "GitHub", value: "Takion Kroslin", link: "https://github.com/Takion-Kroslin" }, // Assuming username
    { icon: <FaBilibili className="w-5 h-5" />, label: "Bilibili", value: "Takion Kroslin", link: "https://space.bilibili.com/" } // Placeholder link if not provided
  ];

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    // Could add a toast here, but keeping it minimal for now
    alert(`Copied: ${text}`);
  };

  return (
    <section id="contact" className="py-20 px-4 md:px-8 max-w-4xl mx-auto z-10 relative">
      <h2 className="text-3xl font-bold text-slate-800 mb-10 text-center">Get in Touch</h2>
      
      <div className="grid sm:grid-cols-2 gap-4">
        {contacts.map((item, index) => (
          <div 
            key={index}
            className="flex items-center justify-between p-4 bg-white border border-slate-100 rounded-xl shadow-sm hover:border-indigo-100 hover:shadow-md transition-all group"
          >
            <div className="flex items-center gap-3">
              <div className="text-slate-400 group-hover:text-indigo-500 transition-colors">
                {item.icon}
              </div>
              <div className="flex flex-col items-start">
                <span className="text-xs text-slate-400 font-medium uppercase tracking-wider">{item.label}</span>
                <span className="text-slate-700 font-medium">{item.value}</span>
              </div>
            </div>
            
            {item.link ? (
               <a href={item.link} target="_blank" rel="noopener noreferrer" className="text-sm text-indigo-500 hover:underline">
                 Open
               </a>
            ) : (
               <button onClick={() => handleCopy(item.value)} className="text-sm text-slate-400 hover:text-indigo-500 transition-colors">
                 Copy
               </button>
            )}
          </div>
        ))}
      </div>
      
      <footer className="mt-20 text-center text-slate-400 text-sm">
        <p>&copy; {new Date().getFullYear()} Takion Kroslin. All rights reserved.</p>
        <p className="mt-1">Built slowly. Thought deeply.</p>
      </footer>
    </section>
  );
};

export default Contact;
