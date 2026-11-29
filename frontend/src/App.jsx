import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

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
import { AuthProvider, useAuth } from "./context/AuthContext";

/**
 * RootNavigator dispatches users to their designated role portal upon visiting "/":
 * - job_seeker => /candidate-dashboard (Job Seeker Portal)
 * - admin => /admin (Admin Portal)
 * - recruiter => /dashboard (Recruiter Portal)
 * - unauthenticated => /login
 */
function RootNavigator() {
  const { role, token, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "60vh" }}>
        <p style={{ color: "#64748b", fontSize: "15px" }}>Loading session...</p>
      </div>
    );
  }

  if (!token || !isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (role === "job_seeker") {
    return <Navigate to="/candidate-dashboard" replace />;
  }

  if (role === "recruiter") {
    return <Navigate to="/dashboard" replace />;
  }

  if (role === "admin") {
    return <Navigate to="/admin" replace />;
  }

  return <Navigate to="/login" replace />;
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Navbar />

        <Routes>
          {/* PUBLIC AUTH ROUTES */}
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />

          {/* ROOT DISPATCHER */}
          <Route path="/" element={<RootNavigator />} />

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

          <Route
            path="/screening-result"
            element={
              <ProtectedRoute>
                <ScreeningResult />
              </ProtectedRoute>
            }
          />

          {/* CATCH-ALL ROUTE: Dispatches to user's assigned portal or login */}
          <Route path="*" element={<RootNavigator />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
