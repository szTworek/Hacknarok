"use client";

export default function Navigation() {
  return (
    <nav className="flex items-center justify-between px-8 py-4">
      <div className="flex items-center gap-2">
        <div className="flex h-8 w-8 items-center justify-center rounded-full bg-amber-100">
          <svg className="h-5 w-5 text-amber-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        </div>
        <span className="text-lg font-semibold text-slate-800">Wellnessity</span>
      </div>
      
      <div className="flex items-center gap-8">
        <a href="#" className="text-sm font-medium text-slate-800 hover:text-slate-600">Home</a>
        <a href="#" className="text-sm font-medium text-slate-600 hover:text-slate-800">Features</a>
        <a href="#" className="text-sm font-medium text-slate-600 hover:text-slate-800">About</a>
        <a href="#" className="text-sm font-medium text-slate-600 hover:text-slate-800">Pricing</a>
      </div>
      
      <button className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-800 hover:bg-slate-50">
        Login
      </button>
    </nav>
  );
}

 
