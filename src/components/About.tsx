import { MapPin, Calendar, School, User, Music, Code, Camera, Radio, Video } from 'lucide-react';

const About = () => {
  const details = [
    { icon: <MapPin className="w-5 h-5" />, label: "Location", value: "Sichuan, Mianyang" },
    { icon: <Calendar className="w-5 h-5" />, label: "Born", value: "2009" },
    { icon: <School className="w-5 h-5" />, label: "School", value: "Mianyang Dongchen High School" },
    { icon: <User className="w-5 h-5" />, label: "Personality", value: "ENFJ-A" },
  ];

  const interests = [
    { icon: <Music className="w-5 h-5" />, label: "Music" },
    { icon: <Video className="w-5 h-5" />, label: "Content Creation" },
    { icon: <Code className="w-5 h-5" />, label: "Programming" },
    { icon: <Camera className="w-5 h-5" />, label: "Photography" },
    { icon: <Radio className="w-5 h-5" />, label: "Amateur Radio" },
  ];

  return (
    <section className="py-20 px-4 md:px-8 max-w-4xl mx-auto z-10 relative">
      <h2 className="text-3xl font-bold text-slate-800 mb-10 text-center">About Me</h2>
      
      <div className="grid md:grid-cols-2 gap-8">
        <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl border border-white/20 shadow-sm hover:shadow-md transition-shadow">
          <h3 className="text-xl font-semibold text-slate-700 mb-4">Profile</h3>
          <div className="space-y-4">
            {details.map((item, index) => (
              <div key={index} className="flex items-center space-x-3 text-slate-600">
                <div className="text-indigo-500">{item.icon}</div>
                <span className="font-medium text-sm uppercase tracking-wider text-slate-400 w-24">{item.label}</span>
                <span className="text-slate-800">{item.value}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl border border-white/20 shadow-sm hover:shadow-md transition-shadow">
          <h3 className="text-xl font-semibold text-slate-700 mb-4">Interests</h3>
          <div className="flex flex-wrap gap-3">
            {interests.map((item, index) => (
              <div key={index} className="flex items-center space-x-2 bg-slate-100 px-3 py-2 rounded-full text-slate-700 hover:bg-indigo-50 hover:text-indigo-600 transition-colors">
                {item.icon}
                <span>{item.label}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};

export default About;
