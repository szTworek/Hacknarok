"use client";

export default function HabitActivityChart() {
  const days = ["S", "M", "T", "W", "T", "F", "S"];
  
  // Sample data for three lines
  const data = {
    productivity: [20, 35, 45, 40, 55, 65, 50],
    wellness: [30, 40, 50, 60, 70, 75, 60],
    social: [15, 25, 35, 45, 50, 55, 45],
  };

  const maxValue = 80;
  const chartHeight = 200;

  const getYPosition = (value) => {
    return chartHeight - (value / maxValue) * chartHeight;
  };

  const createPath = (values) => {
    return values
      .map((value, index) => {
        const x = (index / (values.length - 1)) * 100;
        const y = getYPosition(value);
        return `${index === 0 ? "M" : "L"} ${x}% ${y}`;
      })
      .join(" ");
  };

  const habits = [
    { id: 1, name: "Productivity Habit", color: "#f4d03f", icon: "⚡" },
    { id: 2, name: "Wellness Habit", color: "#4ade80", icon: "💚" },
    { id: 3, name: "Social Habit", color: "#60a5fa", icon: "👥" },
  ];

  return (
    <div className="rounded-2xl border-2 border-slate-800 bg-white p-6 shadow-lg">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-lg font-bold text-slate-900">Habit Activity</h3>
        <button className="text-slate-600 hover:text-slate-900">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 5v.01M12 12v.01M12 19v.01M12 6a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2z" />
          </svg>
        </button>
      </div>

      {/* Chart */}
      <div className="relative mb-6" style={{ height: `${chartHeight}px` }}>
        {/* Grid lines */}
        {[0, 20, 40, 60, 80].map((value) => (
          <div
            key={value}
            className="absolute w-full border-t border-slate-200"
            style={{ top: `${getYPosition(value)}px` }}
          >
            <span className="absolute -left-8 -top-2 text-xs text-slate-500">{value}</span>
          </div>
        ))}

        {/* SVG for lines */}
        <svg className="absolute inset-0 h-full w-full" preserveAspectRatio="none">
          <path
            d={createPath(data.productivity)}
            className="chart-line"
            stroke="#f4d03f"
            strokeWidth="3"
          />
          <path
            d={createPath(data.wellness)}
            className="chart-line"
            stroke="#4ade80"
            strokeWidth="3"
          />
          <path
            d={createPath(data.social)}
            className="chart-line"
            stroke="#60a5fa"
            strokeWidth="3"
          />
        </svg>

        {/* Day labels */}
        <div className="absolute -bottom-6 flex w-full justify-between px-2">
          {days.map((day, index) => (
            <span key={index} className="text-xs font-medium text-slate-600">
              {day}
            </span>
          ))}
        </div>
      </div>

      {/* Legend */}
      <div className="mt-8 flex flex-wrap gap-4">
        {habits.map((habit) => (
          <div key={habit.id} className="flex items-center gap-2">
            <div
              className="h-3 w-3 rounded-full"
              style={{ backgroundColor: habit.color }}
            ></div>
            <span className="flex items-center gap-1 text-sm text-slate-700">
              <span>{habit.icon}</span>
              <span>{habit.name}</span>
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

 
