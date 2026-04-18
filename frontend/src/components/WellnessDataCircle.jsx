"use client";

export default function WellnessDataCircle() {
  const percentage = 75;
  const radius = 70;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (percentage / 100) * circumference;

  return (
    <div className="rounded-2xl border-2 border-slate-800 bg-white p-6 shadow-lg">
      <h3 className="mb-6 text-lg font-bold text-slate-900">Wellness Data</h3>
      
      <div className="flex flex-col items-center">
        {/* Circular progress */}
        <div className="relative mb-6">
          <svg width="180" height="180" className="transform -rotate-90">
            {/* Background circle */}
            <circle
              cx="90"
              cy="90"
              r={radius}
              fill="none"
              stroke="#e5e7eb"
              strokeWidth="12"
            />
            {/* Progress circle */}
            <circle
              cx="90"
              cy="90"
              r={radius}
              fill="none"
              stroke="#f4d03f"
              strokeWidth="12"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              strokeLinecap="round"
              className="circle-progress transition-all duration-1000"
            />
          </svg>
          
          {/* Center text */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-4xl font-bold text-slate-900">{percentage}%</span>
          </div>
        </div>

        {/* Description */}
        <p className="text-center text-sm text-slate-600">
          Track your progress, continue your<br />
          good habit for your wellness and<br />
          productivity!
        </p>
      </div>
    </div>
  );
}

 
