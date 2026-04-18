"use client";

export default function FeaturesSection() {
  const features = [
    {
      id: 1,
      title: "Daily Habit Tracker",
      description: "Track your wellness activities and productivity goals with our interactive habit tracker to stay on top of your progress.",
      icon: "📊",
      bgColor: "bg-[#a8d5e2]",
    },
    {
      id: 2,
      title: "Engagement Support",
      description: "Connect with like-minded individuals who are focused on enhancing both their wellness and productivity.",
      icon: "👥",
      bgColor: "bg-[#f4c2c2]",
    },
    {
      id: 3,
      title: "The Wellness Resource",
      description: "Help your employees embark on their wellness journey.",
      icon: "📋",
      bgColor: "bg-[#f4c2c2]",
    },
    {
      id: 4,
      title: "Reporting and Analytics",
      description: "Get insights into health metrics with powerful AI-powered transparency.",
      icon: "📈",
      bgColor: "bg-[#f4d03f]",
    },
    {
      id: 5,
      title: "AI Wellness Integrate Tools",
      description: "Enhance and personalize health solutions easily.",
      icon: "🤖",
      bgColor: "bg-[#a8d5e2]",
    },
  ];

  return (
    <section className="bg-[#f5f1e8] px-8 py-16">
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 text-center">
          <h2 className="mb-4 text-4xl font-bold text-slate-900">
            Unlock Our Fantastic Features!
          </h2>
          <p className="text-lg text-slate-600">
            Explore our dynamic and effective tools that make enhancing<br />
            your wellness and productivity effortless and enjoyable!
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {features.map((feature) => (
            <div
              key={feature.id}
              className={`rounded-2xl border-2 border-slate-800 ${feature.bgColor} p-6 shadow-lg transition hover:scale-105`}
            >
              <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-white/60">
                <span className="text-3xl">{feature.icon}</span>
              </div>
              <h3 className="mb-3 text-xl font-bold text-slate-900">{feature.title}</h3>
              <p className="text-sm leading-relaxed text-slate-700">{feature.description}</p>
            </div>
          ))}
        </div>

        <div className="mt-12 text-center">
          <button className="rounded-full border-2 border-slate-800 bg-white px-8 py-3 font-semibold text-slate-900 shadow-lg transition hover:bg-slate-50">
            Learn More
          </button>
        </div>
      </div>
    </section>
  );
}

 
