"use client";

import { useState } from "react";

export default function Sidebar() {
  const [activeItem, setActiveItem] = useState("dashboard");

  const menuItems = [
    { id: "dashboard", label: "Dashboard", icon: "📊" },
    { id: "health", label: "Manage habit", icon: "💪" },
    { id: "analytics", label: "Analytics Data", icon: "📈" },
    { id: "challenges", label: "Fun Challenges", icon: "🎯" },
    { id: "community", label: "Community", icon: "👥" },
    { id: "assessment", label: "Assessment", icon: "📋" },
  ];

  return (
    <aside className="flex h-full w-64 flex-col bg-[#f4d03f] p-6">
      {/* Logo */}
      <div className="mb-8 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-slate-800">
          <span className="text-xl">⚡</span>
        </div>
        <span className="text-xl font-bold text-slate-900">9xeflow</span>
      </div>

      {/* User greeting */}
      <div className="mb-8 rounded-2xl bg-white/40 p-4">
        <p className="text-sm text-slate-700">Hello Richard</p>
        <p className="text-xs text-slate-600">Let's begin your journey to better health today</p>
      </div>

      {/* Navigation menu */}
      <nav className="flex-1 space-y-2">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveItem(item.id)}
            className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-medium transition ${
              activeItem === item.id
                ? "bg-white text-slate-900 shadow-md"
                : "text-slate-700 hover:bg-white/30"
            }`}
          >
            <span className="text-lg">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
    </aside>
  );
}

 
