import React from "react";
import { useNavigate } from "react-router-dom";

export default function More() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-black text-white flex flex-col items-center justify-start p-6">
      {/* Back Button */}
      <button
        onClick={() => navigate(-1)}
        className="mb-6 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg border border-white/20 self-start"
      >
        ← Back
      </button>

      <h1 className="text-4xl font-bold mb-12 bg-gradient-to-r from-blue-400 to-blue-600 bg-clip-text text-transparent text-center w-full">
        More Options
      </h1>

      <div className="flex flex-col md:flex-row gap-8">
        {/* Search by Course */}
        <div
          onClick={() => navigate("/more/course")}
          className="cursor-pointer bg-slate-800 hover:bg-slate-700 transition p-8 rounded-2xl shadow-lg flex flex-col items-center justify-center w-64"
        >
          <div className="text-2xl font-semibold mb-2">Search by Course</div>
          <p className="text-slate-400 text-center">
            Find timetable details by selecting program, department, year, and section.
          </p>
        </div>

        {/* Search by Classroom */}
        <div
          onClick={() => navigate("/more/classroom")}
          className="cursor-pointer bg-slate-800 hover:bg-slate-700 transition p-8 rounded-2xl shadow-lg flex flex-col items-center justify-center w-64"
        >
          <div className="text-2xl font-semibold mb-2">Search by Classroom</div>
          <p className="text-slate-400 text-center">
            Quickly locate which courses are scheduled in a specific classroom.
          </p>
        </div>
      </div>
    </div>
  );
}
