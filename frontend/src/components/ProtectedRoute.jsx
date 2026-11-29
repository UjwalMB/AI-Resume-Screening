import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function ProtectedRoute({ children, allowedRoles }) {
  const { role, token, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "50vh" }}>
        <p style={{ color: "#64748b", fontSize: "14px" }}>Verifying session...</p>
      </div>
    );
  }

  if (!token || !isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && allowedRoles.length > 0) {
    if (!allowedRoles.includes(role)) {
      if (role === "job_seeker") {
        return <Navigate to="/candidate-dashboard" replace />;
      } else if (role === "recruiter") {
        return <Navigate to="/dashboard" replace />;
      } else if (role === "admin") {
        return <Navigate to="/admin" replace />;
      } else {
        // Unknown or invalid role is never granted recruiter access; send to login
        return <Navigate to="/login" replace />;
      }
    }
  }

  return children;
}

export default ProtectedRoute;
