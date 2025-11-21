import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";



function getDateWithTime(dayName, timeStr) {
  const [time, mer] = timeStr.split(" ");
  let [h, m] = time.split(":").map(Number);

  if (mer === "PM" && h !== 12) h += 12;
  if (mer === "AM" && h === 12) h = 0;

  const date = new Date();
  const todayIndex = date.getDay(); // 1=Mon, 5=Fri
  const dayIndexMap = {
    Monday: 1,
    Tuesday: 2,
    Wednesday: 3,
    Thursday: 4,
    Friday: 5,
  };

  function findHighlightedClass(dayName, mainSlots) {
    const now = new Date();

    // Build full date/time objects for today only
    const classTimes = mainSlots.map((cls) => {
      const start = getDateWithTime(dayName, cls.start);
      const end = getDateWithTime(dayName, cls.end);
      return { cls, start, end };
    });

    // 1️⃣ First, check if any class is CURRENT
    for (const c of classTimes) {
      if (now >= c.start && now <= c.end) {
        return c.cls; // CURRENT class wins
      }
    }

    // 2️⃣ Next, find nearest FUTURE class
    let future = classTimes.filter((c) => now < c.start);
    if (future.length > 0) {
      future.sort((a, b) => a.start - b.start);
      return future[0].cls; // next class of the day
    }

    // 3️⃣ No classes today → pick the FIRST class of next day
    return mainSlots.length > 0 ? mainSlots[0] : null;
  }

  const classIndex = dayIndexMap[dayName];
  let diff = classIndex - todayIndex;
  if (diff < 0) diff += 7; // next week handling

  date.setDate(date.getDate() + diff);
  date.setHours(h, m, 0, 0);

  return date;
}

function StepSelection({ label, value, options, onChange }) {
  return (
    <div className="flex flex-col items-center w-full">
      <label className="font-semibold text-blue-300 mb-2 text-base md:text-lg">
        {label}
      </label>

      <div className="flex flex-wrap justify-center gap-4">
        {options.map((opt) => {
          const isBatchYear = label === "Batch Year";
          const isSelected = isBatchYear ? value.endsWith(opt) : value === opt;

          return (
            <label key={opt} className="cursor-pointer">
              <input
                type="radio"
                name={label}
                value={opt}
                checked={isSelected}
                onChange={() => onChange(opt)}
                className="peer hidden"
              />
              <span
                className={`block px-4 py-1 rounded-lg font-medium transition ${
                  isSelected
                    ? "bg-gray-500 text-gray-900"
                    : "bg-gray-200 text-gray-800 hover:bg-gray-300"
                }`}
              >
                {opt}
              </span>
            </label>
          );
        })}
      </div>
    </div>
  );
}

function FormSection({
  program,
  setProgram,
  department,
  setDepartment,
  batchYear,
  setBatchYear,
  section,
  setSection,
  isLoading,
  getPrograms,
  getDepartments,
  getBatchYears,
  getSections,
}) {
  const cleanOptions = (options) => {
    const cleaned = new Set();

    options.forEach((opt) => {
      if (!opt || opt.toLowerCase() === "null") return;

      if (opt.includes("/")) {
        opt.split("/").forEach((sub) => cleaned.add(sub.trim()));
      } else {
        cleaned.add(opt.trim());
      }
    });

    return [...cleaned];
  };

  const navigate = useNavigate();

  const programOptions = cleanOptions(getPrograms());
  const departmentOptions = program ? cleanOptions(getDepartments()) : [];

  const batchOptions = department
    ? cleanOptions(getBatchYears()).map((y) => ({
        value: y,
        label: y.startsWith("20") ? y.slice(2) : y,
      }))
    : [];

  const sectionOptions = batchYear ? cleanOptions(getSections()) : [];

  useEffect(() => {
    const rawDept = getDepartments();
    if (
      program &&
      rawDept.length > 0 &&
      rawDept.every((o) => o.toLowerCase() === "null")
    ) {
      setDepartment("null");
    }
  }, [program]);

  useEffect(() => {
    const rawBatch = getBatchYears();
    if (
      department &&
      rawBatch.length > 0 &&
      rawBatch.every((o) => o.toLowerCase() === "null")
    ) {
      setBatchYear("null");
    }
  }, [department]);

  useEffect(() => {
    const rawSec = getSections();
    if (
      batchYear &&
      rawSec.length > 0 &&
      rawSec.every((o) => o.toLowerCase() === "null")
    ) {
      setSection("null");
    }
  }, [batchYear]);

  return (
    <div className="relative bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl border border-slate-600 p-8 mb-8 shadow-2xl">
      {/* Centered Title */}
      <div className="flex justify-center mb-10">
        <h2 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-blue-600 bg-clip-text text-transparent text-center">
          Select Your Schedule
        </h2>
      </div>

      <div className="flex flex-col gap-y-6 justify-center items-center">
        <StepSelection
          label="Program"
          value={program}
          options={programOptions}
          onChange={setProgram}
        />

        {program && departmentOptions.length > 0 && (
          <StepSelection
            label="Department"
            value={department}
            options={departmentOptions}
            onChange={setDepartment}
          />
        )}

        {program && department && batchOptions.length > 0 && (
          <StepSelection
            label="Batch Year"
            value={batchYear}
            options={batchOptions.map((o) => o.label)}
            onChange={(selectedLabel) => {
              const match = batchOptions.find((o) => o.label === selectedLabel);
              if (match) setBatchYear(match.value);
            }}
          />
        )}

        {program && department && batchYear && sectionOptions.length > 0 && (
          <StepSelection
            label="Section"
            value={section}
            options={sectionOptions}
            onChange={setSection}
          />
        )}
      </div>
    </div>
  );
}

function TimetableSection({
  isLoading,
  renderTimetable,
  day,
  setDay,
  autoMode,
  setAutoMode,
}) {
  const days = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Whole Week",
  ];

  const handleDayChange = (value) => {
    if (value === "Auto") {
      setAutoMode(true);
    } else {
      setAutoMode(false);
      setDay(value);
    }
  };

  return (
    <div className="bg-gradient-to-r from-slate-800 to-slate-700 rounded-2xl shadow-2xl border border-slate-600 overflow-hidden py-6 px-1 md:px-6">
      <label className="font-semibold text-blue-300 mb-3 block mx-8">
        View Day:
      </label>
      <div className="flex flex-wrap gap-2 mx-6">
        {/* Auto button */}
        <button
          onClick={() => handleDayChange("Auto")}
          className={`px-4 py-2 rounded-full font-semibold transition ${
            autoMode
              ? "bg-blue-900 text-white"
              : "bg-slate-700 text-slate-300 hover:bg-blue-400 hover:text-white"
          }`}
        >
          Auto
        </button>

        {/* Day buttons */}
        {days.map((d, idx) => {
          // Short names for mobile
          const shortNames = ["Mon", "Tues", "Wed", "Thurs", "Fri", "All"];
          return (
            <button
              key={d}
              onClick={() => handleDayChange(d)}
              className={`px-4 py-2 rounded-full font-semibold transition ${
                !autoMode && day === d
                  ? "bg-blue-900 text-white"
                  : "bg-slate-700 text-slate-300 hover:bg-blue-400 hover:text-white"
              }`}
            >
              {/* Full name on md and above */}
              <span className="hidden md:inline">{d}</span>
              {/* Short name on mobile */}
              <span className="inline md:hidden">{shortNames[idx]}</span>
            </button>
          );
        })}
      </div>

      {isLoading ? (
        <div className="flex flex-col items-center justify-center p-12 text-center">
          <div className="w-16 h-16 border-4 border-blue-900 border-t-transparent rounded-full animate-spin mb-6"></div>
          <p className="text-slate-300 text-xl">Loading timetable data...</p>
        </div>
      ) : (
        renderTimetable()
      )}
    </div>
  );
}

const FASTTimetable = () => {
  const [timetableData, setTimetableData] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [program, setProgram] = useState("");
  const [department, setDepartment] = useState("");
  const [batchYear, setBatchYear] = useState("");
  const [section, setSection] = useState("");
  const [day, setDay] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");
  const [autoMode, setAutoMode] = useState(true);
  const [highlightedClass, setHighlightedClass] = useState(null);

  // Load timetable
  const loadTimetableData = async () => {
    setIsLoading(true);
    try {
      const response = await fetch("DB/TimeTable.json?v=" + Date.now());
      const data = await response.json();
      setTimetableData(data);

      const localTime = data?.Update?.local_time_pkt || "";
      const formatDateTime = (datetimeStr) => {
        const parts = datetimeStr.split(" ");
        const datePart = parts[0];
        const timePart = parts[1] || "";
        const ampm = parts[2] || "";
        const [year, month, day] = datePart.split("-").map(Number);
        const months = [
          "Jan",
          "Feb",
          "Mar",
          "Apr",
          "May",
          "Jun",
          "Jul",
          "Aug",
          "Sep",
          "Oct",
          "Nov",
          "Dec",
        ];
        const formattedDate = `${day}-${months[month - 1]}-${year}`;
        let formattedTime = "";
        if (timePart) {
          const [hh, mm] = timePart.split(":");
          formattedTime = `${hh}:${mm} ${ampm}`;
        }
        return `${formattedDate}${formattedTime ? " " + formattedTime : ""}`;
      };
      setLastUpdated(formatDateTime(localTime));
    } catch (error) {
      console.error("Error loading timetable data: ", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadTimetableData();
    setDefaultDay();
  }, []);

  const setDefaultDay = () => {
    const daysArr = [
      "Sunday",
      "Monday",
      "Tuesday",
      "Wednesday",
      "Thursday",
      "Friday",
      "Saturday",
    ];
    let today = daysArr[new Date().getDay()];
    if (today === "Saturday" || today === "Sunday") today = "Monday";
    setDay(today);
  };

  const getPrograms = () =>
    Object.keys(timetableData).filter(
      (k) => !["Update", "Other", "PHD"].includes(k)
    );
  const getDepartments = () =>
    program && timetableData[program]
      ? Object.keys(timetableData[program])
      : [];
  const getBatchYears = () =>
    program && department
      ? Object.keys(timetableData[program][department] || {})
      : [];
  const getSections = () =>
    program && department && batchYear
      ? Object.keys(timetableData[program][department][batchYear] || {}).filter(
          (sec) => sec !== "Subsections"
        )
      : [];

  const getDayData = (selectedDay) => {
    const sectionData =
      timetableData[program]?.[department]?.[batchYear]?.[section] || {};
    const nullSection =
      timetableData[program]?.[department]?.[batchYear]?.["null"] || {};

    const dedupeSlots = (slotsArray) => {
      const seen = new Set();
      const res = [];
      for (const cls of slotsArray || []) {
        const key = `${cls.start}-${cls.end}||${cls.name}||${cls.location}||${cls.type}`;
        if (!seen.has(key)) {
          seen.add(key);
          res.push(cls);
        }
      }
      return res;
    };

    const mainRaw = [
      ...(sectionData[selectedDay] || []),
      ...(nullSection[selectedDay] || []),
    ];
    const mainUnique = dedupeSlots(mainRaw);

    const subsectionsRaw = sectionData.Subsections || {};
    const subsectionsUnique = {};

    for (const [subName, subObj] of Object.entries(subsectionsRaw)) {
      const subDayArr = subObj[selectedDay] || [];
      if (!subDayArr || subDayArr.length === 0) continue;
      const deduped = (() => {
        const seen = new Set();
        const res = [];
        for (const slot of subDayArr) {
          const key = `${slot.start}-${slot.end}||${slot.name}||${slot.location}||${slot.type}`;
          if (!seen.has(key)) {
            seen.add(key);
            res.push(slot);
          }
        }
        return res;
      })();
      if (deduped.length > 0) subsectionsUnique[subName] = deduped;
    }

    return { main: mainUnique, subsections: subsectionsUnique };
  };

  // Auto mode: find next day with a class
  // Auto mode: find next day with a class (corrected)
  const getNextDayWithClass = () => {
    const daysOrder = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
    const now = new Date();
    const todayIndex = now.getDay() - 1; // Monday=0

    const currentMinutes = now.getHours() * 60 + now.getMinutes();

    for (let offset = 0; offset < 5; offset++) {
      const dayName = daysOrder[(todayIndex + offset + 5) % 5];
      const { main: mainSlots } = getDayData(dayName);

      if (!mainSlots || mainSlots.length === 0) continue;

      // If checking TODAY → compare times
      if (offset === 0) {
        const upcoming = mainSlots.find((cls) => {
          const [time, mer] = cls.start.split(" ");
          let [h, m] = time.split(":").map(Number);

          let start = h * 60 + m;
          if (mer === "PM" && h !== 12) start += 12 * 60;
          if (mer === "AM" && h === 12) start = m;

          return start >= currentMinutes;
        });

        if (upcoming) {
          setHighlightedClass(upcoming);
          return dayName;
        }
      }

      // For FUTURE DAYS → always choose the FIRST class (correct)
      setHighlightedClass(mainSlots[0]);
      return dayName;
    }

    return "Monday"; // should never happen
  };

  useEffect(() => {
    if (autoMode) {
      const nextDay = getNextDayWithClass();
      setDay(nextDay);
    }
  }, [autoMode, timetableData, program, department, batchYear, section]);

  const renderTimetable = () => {
    if (!program || !department || !batchYear || !section) {
      return (
        <div className="p-10 text-center text-slate-400">
          Please select all fields to view timetable.
        </div>
      );
    }

    const renderDayBlock = (d) => {
      const { main: mainSlots, subsections } = getDayData(d);
      const hasMain = mainSlots && mainSlots.length > 0;
      const hasSubs = subsections && Object.keys(subsections).length > 0;
      if (!hasMain && !hasSubs) return null;

      const sortedMain = [...(mainSlots || [])].sort((a, b) => {
        const getMinutes = (str) => {
          const [time, mer] = str.split(" ");
          let [h, m] = time.split(":").map(Number);
          if (mer === "PM" && h !== 12) h += 12;
          if (mer === "AM" && h === 12) h = 0;
          return h * 60 + m;
        };
        return getMinutes(a.start) - getMinutes(b.start);
      });

      // Determine CURRENT and UP NEXT
      const now = new Date();
      let currentIndex = -1;
      for (let i = 0; i < sortedMain.length; i++) {
        const startTime = getDateWithTime(d, sortedMain[i].start);
        const endTime = getDateWithTime(d, sortedMain[i].end);
        if (now >= startTime && now <= endTime) {
          currentIndex = i;
          break;
        }
      }
      let nextIndex = -1;
      for (let i = currentIndex + 1; i < sortedMain.length; i++) {
        const startTime = getDateWithTime(d, sortedMain[i].start);
        if (now < startTime) {
          nextIndex = i;
          break;
        }
      }

      return (
        <div key={d} className="mb-8">
          <h3 className="text-xl font-semibold text-blue-300 mb-4 border-b border-slate-600 pb-2">
            {d}
          </h3>

          {/* MAIN CLASSES */}
          {sortedMain.length > 0 && (
            <div className="space-y-4 mb-4">
              {sortedMain.map((cls, i) => {
                const startTime = getDateWithTime(d, cls.start);
                const endTime = getDateWithTime(d, cls.end);
                const isCurrent = i === currentIndex;
                const isNext = i === nextIndex;

                return (
                  <div
                    key={`main-${i}`}
                    className={`p-4 rounded-lg border transition bg-slate-800 border-slate-700 hover:bg-slate-700`}
                  >
                    <div className="flex justify-between items-center gap-x-0.5">
                      <div className="text-blue-300 font-semibold">
                        {cls.start} - {cls.end}
                      </div>

                      {isCurrent && (
                        <span className="bg-green-400 text-black text-xs font-bold px-2 py-0.5 rounded-full whitespace-nowrap">
                          ON GOING
                        </span>
                      )}
                      {!isCurrent && isNext && (
                        <span className="bg-yellow-300 text-black text-xs font-bold px-2 py-0.5 rounded-full whitespace-nowrap">
                          UP NEXT
                        </span>
                      )}
                    </div>

                    <div className="mt-2 text-slate-200">
                      <div className="font-bold">{cls.name}</div>
                      {cls.location && (
                        <div className="text-sm">Venue: {cls.location}</div>
                      )}
                      <div className="text-xs mt-1 text-slate-400">
                        {cls.type}
                      </div>
                      {cls.info && cls.info.length > 0 && (
                        <div className="mt-1 text-xs text-yellow-300">
                          {cls.info.join(", ")}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* SUBSECTIONS */}
          {hasSubs &&
            Object.entries(subsections).map(([subName, subSlots]) => {
              const sortedSub = [...subSlots].sort((a, b) => {
                const getMinutes = (str) => {
                  const [time, mer] = str.split(" ");
                  let [h, m] = time.split(":").map(Number);
                  if (mer === "PM" && h !== 12) h += 12;
                  if (mer === "AM" && h === 12) h = 0;
                  return h * 60 + m;
                };
                return getMinutes(a.start) - getMinutes(b.start);
              });
              if (sortedSub.length === 0) return null;

              return (
                <div key={`sub-${subName}`} className="mb-6">
                  <div className="bg-slate-700 px-4 py-2 rounded-lg mb-2">
                    <h4 className="text-blue-300 font-semibold">
                      Subsection {subName}
                    </h4>
                  </div>

                  <div className="space-y-4">
                    {sortedSub.map((cls, idx) => (
                      <div
                        key={`sub-${subName}-${idx}`}
                        className="bg-slate-800 p-4 rounded-lg border border-slate-700 hover:bg-slate-700 transition"
                      >
                        <div className="text-blue-300 font-semibold">
                          {cls.start} - {cls.end}
                        </div>

                        <div className="mt-2 text-slate-200">
                          <div className="font-bold">{cls.name}</div>
                          {cls.location && (
                            <div className="text-sm">Venue: {cls.location}</div>
                          )}
                          <div className="text-xs mt-1 text-slate-400">
                            {cls.type}
                          </div>
                          {cls.info && cls.info.length > 0 && (
                            <div className="mt-1 text-xs text-yellow-300">
                              {cls.info.join(", ")}
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
        </div>
      );
    };

    if (day === "Whole Week") {
      const daysOrder = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
      ];
      const weekBlocks = daysOrder
        .map((d) => renderDayBlock(d))
        .filter(Boolean);
      if (weekBlocks.length === 0) {
        return (
          <div className="p-10 text-center text-slate-400">
            No classes scheduled for selected week.
          </div>
        );
      }
      return <div className="p-6">{weekBlocks}</div>;
    }

    const singleBlock = renderDayBlock(day);
    if (!singleBlock) {
      return (
        <div className="p-10 text-center text-slate-400">
          No classes scheduled for <b>{day}</b>
        </div>
      );
    }

    return <div className="p-6">{singleBlock}</div>;
  };

  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-gray-900 to-black text-white flex flex-col">
      <nav className="bg-gradient-to-r from-slate-800 to-slate-700 p-6 text-lg font-semibold relative">
        {/* Centered Title */}
        <span className="block text-center w-full">FAST Timetable App</span>

        {/* Top-Right Button */}
        <button
          onClick={() => navigate("/more")}
          className="absolute top-1/2 right-4 -translate-y-1/2 px-4 py-1.5 rounded-full 
      bg-white/10 hover:bg-white/20 
      backdrop-blur-md border border-white/20
      text-blue-300 hover:text-blue-400 
      font-semibold text-sm transition-all shadow-lg"
        >
          More →
        </button>
      </nav>

      <div className="flex-1 w-full max-w-5xl mx-auto mt-8 px-6">
        <FormSection
          program={program}
          setProgram={setProgram}
          department={department}
          setDepartment={setDepartment}
          batchYear={batchYear}
          setBatchYear={setBatchYear}
          section={section}
          setSection={setSection}
          isLoading={isLoading}
          getPrograms={getPrograms}
          getDepartments={getDepartments}
          getBatchYears={getBatchYears}
          getSections={getSections}
        />

        {section && (
          <TimetableSection
            isLoading={isLoading}
            renderTimetable={renderTimetable}
            day={day}
            setDay={setDay}
            autoMode={autoMode}
            setAutoMode={setAutoMode}
          />
        )}

        {lastUpdated && (
          <div className="text-center text-sm text-slate-400 mt-6">
            Last updated: <span className="text-blue-400">{lastUpdated}</span>
          </div>
        )}
      </div>

      <footer className="bg-slate-800 mt-7 text-center py-4 text-sm">
        Only for Islamabad Campus
      </footer>
    </div>
  );
};

export default FASTTimetable;
