import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Navbar() {
  const navigate = useNavigate();
  const { user, role, token, isAuthenticated, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  if (!isAuthenticated || !token) {
    return null;
  }

  const roleBadgeText =
    role === "job_seeker"
      ? "JOB SEEKER"
      : role === "admin"
      ? "ADMINISTRATOR"
      : role === "recruiter"
      ? "RECRUITER"
      : "";

  const brandDestination =
    role === "job_seeker"
      ? "/candidate-dashboard"
      : role === "admin"
      ? "/admin"
      : role === "recruiter"
      ? "/dashboard"
      : "/login";

  const username = user?.name || user?.username || "User";

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to={brandDestination}>
          AI Resume Screening
        </Link>
        {roleBadgeText && (
          <span
            style={{
              marginLeft: "12px",
              fontSize: "11px",
              fontWeight: "700",
              textTransform: "uppercase",
              letterSpacing: "0.5px",
              padding: "2px 8px",
              borderRadius: "12px",
              background:
                role === "admin"
                  ? "rgba(239, 68, 68, 0.15)"
                  : role === "job_seeker"
                  ? "rgba(16, 185, 129, 0.15)"
                  : "rgba(59, 130, 246, 0.15)",
              color:
                role === "admin"
                  ? "#ef4444"
                  : role === "job_seeker"
                  ? "#10b981"
                  : "#3b82f6",
              border: "1px solid currentColor",
            }}
          >
            {roleBadgeText}
          </span>
        )}
      </div>

      <div className="navbar-links">
        {role === "job_seeker" && (
          <>
            <Link to="/candidate-dashboard">My Candidate Portal</Link>
            <Link to="/upload">Upload Resume</Link>
          </>
        )}

        {role === "recruiter" && (
          <>
            <Link to="/dashboard">Dashboard</Link>
            <Link to="/jobs">Jobs</Link>
            <Link to="/upload">Upload Resume</Link>
            <Link to="/candidates">Candidates</Link>
          </>
        )}

        {role === "admin" && (
          <>
            <Link to="/admin">Admin Overview</Link>
            <Link to="/dashboard">Recruiter Dashboard</Link>
            <Link to="/jobs">Jobs</Link>
            <Link to="/upload">Upload Resume</Link>
            <Link to="/candidates">Candidates</Link>
          </>
        )}

        <div style={{ display: "flex", alignItems: "center", gap: "10px", marginLeft: "12px" }}>
          <span style={{ fontSize: "13px", color: "#64748b" }}>
            👤 <strong>{username}</strong>{" "}
            {roleBadgeText && (
              <span style={{ fontSize: "11px", opacity: 0.85, fontWeight: "600" }}>
                ({roleBadgeText})
              </span>
            )}
          </span>
          <button onClick={handleLogout} className="logout-button">
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
