"use client";

export default function EmployeeHabitTable() {
  const employees = [
    {
      id: 1,
      name: "Thomas Huang",
      avatar: "👨",
      activity: "Gym",
      status: "Complete",
      progress: 100,
      progressColor: "bg-green-500",
      date: "12/10/2024",
    },
    {
      id: 2,
      name: "Onik Alexander",
      avatar: "👨‍💼",
      activity: "Running",
      status: "On Progress",
      progress: 50,
      progressColor: "bg-pink-400",
      date: "12/10/2024",
    },
    {
      id: 3,
      name: "Paul Allen",
      avatar: "👨‍🦰",
      activity: "Swimming",
      status: "On Progress",
      progress: 50,
      progressColor: "bg-pink-400",
      date: "12/10/2024",
    },
  ];

  return (
    <div className="rounded-2xl border-2 border-slate-800 bg-white p-6 shadow-lg">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-lg font-bold text-slate-900">Employee Habit</h3>
        <div className="flex gap-2">
          <button className="rounded-lg border border-slate-300 p-2 hover:bg-slate-50">
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </button>
          <button className="rounded-lg border border-slate-300 p-2 hover:bg-slate-50">
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
            </svg>
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-200">
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">#</th>
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">Name</th>
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">Activity</th>
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">Status</th>
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">Progress</th>
              <th className="pb-3 text-left text-sm font-semibold text-slate-700">Do Date</th>
            </tr>
          </thead>
          <tbody>
            {employees.map((employee, index) => (
              <tr key={employee.id} className="border-b border-slate-100">
                <td className="py-4 text-sm text-slate-600">{index + 1}</td>
                <td className="py-4">
                  <div className="flex items-center gap-2">
                    <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-200">
                      <span className="text-sm">{employee.avatar}</span>
                    </div>
                    <span className="text-sm font-medium text-slate-900">{employee.name}</span>
                  </div>
                </td>
                <td className="py-4 text-sm text-slate-700">{employee.activity}</td>
                <td className="py-4">
                  <span
                    className={`inline-block rounded-full px-3 py-1 text-xs font-medium ${
                      employee.status === "Complete"
                        ? "bg-green-100 text-green-700"
                        : "bg-blue-100 text-blue-700"
                    }`}
                  >
                    {employee.status}
                  </span>
                </td>
                <td className="py-4">
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-24 overflow-hidden rounded-full bg-slate-200">
                      <div
                        className={`h-full ${employee.progressColor}`}
                        style={{ width: `${employee.progress}%` }}
                      ></div>
                    </div>
                    <span className="text-xs font-medium text-slate-600">{employee.progress}%</span>
                  </div>
                </td>
                <td className="py-4 text-sm text-slate-600">{employee.date}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

 
