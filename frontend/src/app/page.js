"use client";

import Navigation from "../components/Navigation";
import HeroSection from "../components/HeroSection";
import Sidebar from "../components/Sidebar";
import WellnessMetrics from "../components/WellnessMetrics";
import HabitActivityChart from "../components/HabitActivityChart";
import WellnessDataCircle from "../components/WellnessDataCircle";
import DataDistributions from "../components/DataDistributions";
import EmployeeHabitTable from "../components/EmployeeHabitTable";
import FeaturesSection from "../components/FeaturesSection";

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <Navigation />

      {/* Hero Section */}
      <HeroSection />

      {/* Dashboard Section */}
      <section className="bg-[#d4cfc4] px-8 py-12">
        <div className="mx-auto max-w-7xl">
          <div className="overflow-hidden rounded-3xl border-2 border-slate-800 bg-white shadow-2xl">
            <div className="flex">
              {/* Sidebar */}
              <Sidebar />

              {/* Main Dashboard Content */}
              <main className="flex-1 bg-[#f5f1e8] p-8">
                {/* Dashboard Header */}
                <div className="mb-8 flex items-center justify-between">
                  <div>
                    <p className="text-sm text-slate-600">A New User</p>
                    <h2 className="text-2xl font-bold text-slate-900">Hello Richard</h2>
                    <p className="text-sm text-slate-600">
                      Let's begin your journey to better health today
                    </p>
                  </div>
                  
                  <div className="flex items-center gap-4">
                    <div className="relative">
                      <input
                        type="text"
                        placeholder="Search here"
                        className="w-64 rounded-lg border border-slate-300 bg-white px-4 py-2 pr-10 text-sm focus:border-slate-400 focus:outline-none"
                      />
                      <svg
                        className="absolute right-3 top-2.5 h-5 w-5 text-slate-400"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                        />
                      </svg>
                    </div>
                    
                    <button className="rounded-lg border border-slate-300 bg-white p-2 hover:bg-slate-50">
                      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
                        />
                      </svg>
                    </button>
                    
                    <button className="rounded-lg border border-slate-300 bg-white p-2 hover:bg-slate-50">
                      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                        />
                      </svg>
                    </button>
                  </div>
                </div>

                {/* Wellness Metrics Cards */}
                <div className="mb-6">
                  <WellnessMetrics />
                </div>

                {/* Chart and Data Section */}
                <div className="mb-6 grid gap-6 lg:grid-cols-3">
                  <div className="lg:col-span-2">
                    <HabitActivityChart />
                  </div>
                  <div className="space-y-6">
                    <WellnessDataCircle />
                    <DataDistributions />
                  </div>
                </div>

                {/* Employee Habit Table */}
                <div>
                  <EmployeeHabitTable />
                </div>
              </main>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <FeaturesSection />
    </div>
  );
}

 
