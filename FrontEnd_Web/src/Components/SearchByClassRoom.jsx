import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";

// Utility to convert time to comparable minutes
function timeToMinutes(str) {
  const [time, mer] = str?.split(" ") || [];
  if (!time) return 0;
  let [h, m] = time.split(":").map(Number);
  if (mer === "PM" && h !== 12) h += 12;
  if (mer === "AM" && h === 12) h = 0;
  return h * 60 + m;
}

export default function MoreSearch({ timetableData: initialData = {} }) {
  const navigate = useNavigate();
  const [timetableData, setTimetableData] = useState(initialData);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [day, setDay] = useState("Auto");
  const [autoMode, setAutoMode] = useState(true);

  const days = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Whole Week",
  ];

  // Load timetable data if not provided
  useEffect(() => {
    if (!timetableData || Object.keys(timetableData).length === 0) {
      fetch(`${import.meta.env.BASE_URL}DB/TimeTable.json?v=${Date.now()}`)
        .then((res) => res.json())
        .then((data) => setTimetableData(data))
        .catch((err) => console.error("Failed to load timetable:", err));
    }
  }, []);

  const getDayData = (program, department, batch, section, selectedDay) => {
    const sectionData =
      timetableData?.[program]?.[department]?.[batch]?.[section] || {};
    const nullSection =
      timetableData?.[program]?.[department]?.[batch]?.["null"] || {};

    const dedupe = (slots = []) => {
      const seen = new Set();
      const arr = [];
      slots.forEach((cls) => {
        const key = `${cls.start}-${cls.end}-${cls.name}-${cls.location}-${cls.type}`;
        if (!seen.has(key)) {
          seen.add(key);
          arr.push(cls);
        }
      });
      return arr;
    };

    const main = dedupe([
      ...(sectionData[selectedDay] || []),
      ...(nullSection[selectedDay] || []),
    ]);

    const subsections = {};
    const subs = sectionData.Subsections || {};
    Object.entries(subs).forEach(([subName, subObj]) => {
      const arr = subObj?.[selectedDay] || [];
      if (arr.length > 0) subsections[subName] = dedupe(arr);
    });

    return { main, subsections };
  };

  const autoDay = () => {
    if (!timetableData || Object.keys(timetableData).length === 0)
      return "Monday";

    const order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
    const now = new Date();
    const idx = now.getDay() - 1; // Monday=0
    const minutesNow = now.getHours() * 60 + now.getMinutes();

    for (let off = 0; off < 5; off++) {
      const d = order[(idx + off + 5) % 5];
      let found = false;

      Object.keys(timetableData || {}).forEach((prog) => {
        if (["Update", "Other", "PHD"].includes(prog)) return;
        const deps = timetableData[prog] || {};
        Object.keys(deps).forEach((dep) => {
          const years = deps[dep] || {};
          Object.keys(years).forEach((yr) => {
            const secs = years[yr] || {};
            Object.keys(secs).forEach((sec) => {
              if (sec === "Subsections") return;
              const { main } = getDayData(prog, dep, yr, sec, d);
              if (
                main.some((cls) =>
                  cls.location?.toLowerCase().includes(query.toLowerCase())
                )
              ) {
                found = true;
              }
            });
          });
        });
      });

      if (found) return d;
    }

    return "Monday";
  };

  useEffect(() => {
    if (autoMode) setDay(autoDay());
  }, [autoMode, query, timetableData]);

  const search = () => {
    if (!timetableData || Object.keys(timetableData).length === 0) return;
    const q = query.toLowerCase().trim();
    if (!q) return;

    const res = [];

    const processDay = (d) => {
      Object.keys(timetableData).forEach((prog) => {
        if (["Update", "Other", "PHD"].includes(prog)) return;
        const deps = timetableData[prog] || {};
        Object.keys(deps).forEach((dep) => {
          const years = deps[dep] || {};
          Object.keys(years).forEach((yr) => {
            const secs = years[yr] || {};
            Object.keys(secs).forEach((sec) => {
              if (sec === "Subsections") return;
              const { main, subsections } = getDayData(prog, dep, yr, sec, d);

              const all = [
                ...main.map((c) => ({ ...c, subsection: null })),
                ...Object.entries(subsections).flatMap(([sname, arr]) =>
                  arr.map((c) => ({ ...c, subsection: sname }))
                ),
              ];

              all.forEach((cls) => {
                if (cls.location?.toLowerCase().includes(q)) {
                  res.push({
                    day: d,
                    program: prog,
                    department: dep,
                    year: yr,
                    section: sec,
                    ...cls,
                  });
                }
              });
            });
          });
        });
      });
    };

    if (day === "Whole Week") {
      ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"].forEach(
        processDay
      );
    } else {
      processDay(day);
    }

    res.sort((a, b) => timeToMinutes(a.start) - timeToMinutes(b.start));
    setResults(res);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-black text-white p-6">
      <div className="max-w-4xl mx-auto">
        {/* Back Button */}
        <button
          onClick={() => navigate(-1)}
          className="mb-6 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg border border-white/20"
        >
          ← Back
        </button>

        {/* Title */}
        <h1 className="text-3xl font-bold mb-6 bg-gradient-to-r from-blue-400 to-blue-600 bg-clip-text text-transparent">
          Search by Classroom
        </h1>

        {/* Search Input */}
        <div className="flex flex-col gap-4 mb-8">
          <input
            type="text"
            placeholder="Enter room (e.g., C-303, S-008)"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") search();
            }}
            className="px-4 py-3 rounded-lg bg-slate-800 border border-slate-600 text-white w-full"
          />
          <button
            onClick={search}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold"
          >
            Search
          </button>
        </div>

        {/* Day Selector */}
        <div className="mb-6">
          <label className="block mb-2 font-semibold text-blue-300">
            View Day:
          </label>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => {
                setAutoMode(true);
                setDay("Auto");
              }}
              className={`px-4 py-2 rounded-full ${
                autoMode ? "bg-blue-900" : "bg-slate-700 hover:bg-blue-400"
              }`}
            >
              Auto
            </button>
            {days.map((d) => (
              <button
                key={d}
                onClick={() => {
                  setAutoMode(false);
                  setDay(d);
                }}
                className={`px-4 py-2 rounded-full ${
                  !autoMode && day === d
                    ? "bg-blue-900"
                    : "bg-slate-700 hover:bg-blue-400"
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </div>

        {/* Results */}
        <div className="mt-8">
          {results.length === 0 ? (
            <p className="text-slate-400">No classes found for this room.</p>
          ) : (
            <div className="space-y-4">
              {results.map((r, i) => (
                <div
                  key={i}
                  className="p-4 bg-slate-800 rounded-lg border border-slate-700"
                >
                  <div className="flex justify-between items-center">
                    <div className="text-blue-300 font-semibold">
                      {r.start} - {r.end}
                    </div>
                    <div className="text-sm text-slate-400">{r.day}</div>
                  </div>
                  <div className="mt-2 font-bold text-white">{r.name}</div>
                  <div className="text-sm">Venue: {r.location}</div>
                  <div className="text-xs text-slate-400 mt-1">{r.type}</div>
                  {r.info && (
                    <div className="text-xs text-yellow-300 mt-1">
                      {r.info.join(", ")}
                    </div>
                  )}
                  <div className="text-xs mt-2 text-slate-500">
                    {r.program} → {r.department} → {r.year} → {r.section}
                    {r.subsection && ` (Subsection ${r.subsection})`}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
