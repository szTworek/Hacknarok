"use client";

export default function WellnessMetrics() {
  const metrics = [
    {
      id: 1,
      title: "Wellness Employee",
      subtitle: "Rate",
      value: "87%",
      change: "+12.5%",
      changeLabel: "Last Week",
      icon: "😊",
      bgColor: "bg-[#f5f1e8]",
      positive: true,
    },
    {
      id: 2,
      title: "Employee",
      subtitle: "Achievements",
      value: "57%",
      change: "+15.5%",
      changeLabel: "Last Week",
      icon: "🎯",
      bgColor: "bg-[#a8d5e2]",
      positive: true,
    },
    {
      id: 3,
      title: "Employee Fitness",
      subtitle: "Goals",
      value: "72%",
      change: "-7.5%",
      changeLabel: "Last Week",
      icon: "💪",
      bgColor: "bg-[#f4c2c2]",
      positive: false,
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
      {metrics.map((metric) => (
        <div
          key={metric.id}
          className={`rounded-2xl border-2 border-slate-800 ${metric.bgColor} p-6 shadow-lg`}
        >
          <div className="mb-4 flex items-start justify-between">
            <div>
              <p className="text-sm font-medium text-slate-700">{metric.title}</p>
              <p className="text-sm font-medium text-slate-700">{metric.subtitle}</p>
            </div>
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-white/60">
              <span className="text-xl">{metric.icon}</span>
            </div>
          </div>
          
          <div className="mb-2">
            <p className="text-4xl font-bold text-slate-900">{metric.value}</p>
          </div>
          
          <div className="flex items-center gap-2 text-sm">
            <span className={`font-semibold ${metric.positive ? "text-green-600" : "text-red-600"}`}>
              {metric.change}
            </span>
            <span className="text-slate-600">{metric.changeLabel}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

 
