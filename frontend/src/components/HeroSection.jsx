"use client";

export default function HeroSection() {
  const profileImages = [
    { id: 1, position: "top-8 left-24", size: "w-20 h-20", color: "bg-blue-200" },
    { id: 2, position: "top-32 left-8", size: "w-16 h-16", color: "bg-pink-200" },
    { id: 3, position: "top-4 right-32", size: "w-24 h-24", color: "bg-purple-200" },
    { id: 4, position: "top-40 right-16", size: "w-20 h-20", color: "bg-amber-200" },
    { id: 5, position: "bottom-8 left-16", size: "w-16 h-16", color: "bg-teal-200" },
  ];

  return (
    <section className="relative overflow-hidden bg-[#f5f1e8] px-8 py-20">
      {/* Decorative circles */}
      <div className="absolute left-4 top-4 h-2 w-2 rounded-full bg-slate-300"></div>
      <div className="absolute right-4 top-8 h-2 w-2 rounded-full bg-slate-300"></div>
      <div className="absolute bottom-4 left-8 h-2 w-2 rounded-full bg-slate-300"></div>
      <div className="absolute bottom-8 right-4 h-2 w-2 rounded-full bg-slate-300"></div>

      {/* Profile images */}
      {profileImages.map((profile) => (
        <div
          key={profile.id}
          className={`absolute ${profile.position} ${profile.size} ${profile.color} rounded-full border-4 border-white shadow-lg`}
        >
          <div className="flex h-full w-full items-center justify-center">
            <div className="h-8 w-8 rounded-full bg-white/50"></div>
          </div>
        </div>
      ))}

      {/* Main content */}
      <div className="relative mx-auto max-w-3xl text-center">
        <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-[#a8d5e2] px-4 py-1.5 text-xs font-medium text-slate-700">
          <span className="h-2 w-2 animate-pulse rounded-full bg-slate-700"></span>
          Personalized candidate recommendations
        </div>
        
        <h1 className="mb-6 text-5xl font-bold leading-tight text-slate-900 md:text-6xl">
          Good Healthcare for<br />
          Wellness and Productivity
        </h1>
        
        <p className="mb-8 text-lg text-slate-600">
          Say goodbye to headaches! Manage your health and<br />
          productivity with ease with our easy-to-use platform.
        </p>
        
        <div className="flex items-center justify-center gap-4">
          <button className="rounded-full bg-[#f4d03f] px-8 py-3 font-semibold text-slate-900 shadow-lg transition hover:bg-[#e8c430]">
            Get Started
          </button>
          <button className="rounded-full border-2 border-slate-300 bg-white px-8 py-3 font-semibold text-slate-900 transition hover:bg-slate-50">
            See a Demo
          </button>
        </div>
      </div>
    </section>
  );
}

 
