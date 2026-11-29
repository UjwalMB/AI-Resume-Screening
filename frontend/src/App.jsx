import { BrowserRouter, Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import UploadResume from "./pages/UploadResume";
import Candidates from "./pages/Candidates";
import CandidateDetails from "./pages/CandidateDetails";
import Jobs from "./pages/Jobs";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import ScreeningResult from "./pages/ScreeningResult";
import CandidateDashboard from "./pages/CandidateDashboard";
import AdminDashboard from "./pages/AdminDashboard";

import ProtectedRoute from "./components/ProtectedRoute";
import Navbar from "./components/Navbar";

function App() {
  return (
    <BrowserRouter>
      <Navbar />

      <Routes>
        {/* PUBLIC AUTH ROUTES */}
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />

        {/* CANDIDATE SELF-SERVICE PORTAL */}
        <Route
          path="/candidate-dashboard"
          element={
            <ProtectedRoute allowedRoles={["job_seeker", "admin"]}>
              <CandidateDashboard />
            </ProtectedRoute>
          }
        />

        {/* ADMINISTRATOR PORTAL */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute allowedRoles={["admin"]}>
              <AdminDashboard />
            </ProtectedRoute>
          }
        />

        {/* RECRUITER PORTAL */}
        <Route
          path="/"
          element={
            <ProtectedRoute allowedRoles={["recruiter", "admin"]}>
              <Dashboard />
            </ProtectedRoute>
          }
        />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute allowedRoles={["recruiter", "admin"]}>
              <Dashboard />
            </ProtectedRoute>
          }
        />

        <Route
          path="/jobs"
          element={
            <ProtectedRoute allowedRoles={["recruiter", "admin"]}>
              <Jobs />
            </ProtectedRoute>
          }
        />

        <Route
          path="/upload"
          element={
            <ProtectedRoute>
              <UploadResume />
            </ProtectedRoute>
          }
        />

        <Route
          path="/candidates"
          element={
            <ProtectedRoute allowedRoles={["recruiter", "admin"]}>
              <Candidates />
            </ProtectedRoute>
          }
        />

        <Route
          path="/candidates/:candidateId"
          element={
            <ProtectedRoute allowedRoles={["recruiter", "admin"]}>
              <CandidateDetails />
            </ProtectedRoute>
          }
        />

        <Route path="/screening-result" element={<ScreeningResult />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
