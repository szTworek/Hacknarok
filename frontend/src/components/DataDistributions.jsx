"use client";

export default function DataDistributions() {
  const distributions = [
    {
      id: 1,
      icon: "🏃",
      label: "Workplace Wellness",
      percentage: 85,
      color: "bg-[#f4d03f]",
    },
    {
      id: 2,
      icon: "🤝",
      label: "Team Collaboration",
      percentage: 70,
      color: "bg-[#a8d5e2]",
    },
    {
      id: 3,
      icon: "💪",
      label: "Proactivity Boost",
      percentage: 92,
      color: "bg-[#4ade80]",
    },
  ];

  return (
    <div className="rounded-2xl border-2 border-slate-800 bg-white p-6 shadow-lg">
      <h3 className="mb-6 text-lg font-bold text-slate-900">Data Distributions</h3>
      
      <div className="space-y-5">
        {distributions.map((item) => (
          <div key={item.id} className="space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-amber-100">
                  <span className="text-sm">{item.icon}</span>
                </div>
                <span className="text-sm font-medium text-slate-700">{item.label}</span>
              </div>
              <span className="text-sm font-semibold text-slate-900">{item.percentage}%</span>
            </div>
            
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
              <div
                className={`progress-bar h-full rounded-full ${item.color} transition-all duration-1000`}
                style={{ width: `${item.percentage}%` }}
              ></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

 
