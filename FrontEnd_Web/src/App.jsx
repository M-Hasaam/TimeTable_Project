import { BrowserRouter, Routes, Route } from "react-router-dom";
import FastTimetableApp from "./Components/TimeTable";
import More from "./Components/MoreOptions";          // Landing menu page
import MoreSearch from "./Components/SearchByClassRoom";   // Search by Classroom
import MoreCourse from "./Components/SearchByCourse";   // Search by Course

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Main timetable page */}
        <Route path="/" element={<FastTimetableApp />} />

        {/* More landing menu */}
        <Route path="/more" element={<More />} />

        {/* Classroom search */}
        <Route path="/more/classroom" element={<MoreSearch />} />

        {/* Course search */}
        <Route path="/more/course" element={<MoreCourse />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
