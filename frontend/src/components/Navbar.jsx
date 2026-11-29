import { Link, useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role") || "recruiter";
  const username = localStorage.getItem("username") || "User";

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("authenticated");
    localStorage.removeItem("username");
    localStorage.removeItem("role");
    localStorage.removeItem("user_id");
    localStorage.removeItem("rememberMe");

    navigate("/login");
  };

  if (!token) {
    return null;
  }

  const roleLabel =
    role === "job_seeker"
      ? "Job Seeker"
      : role === "admin"
      ? "Administrator"
      : "Recruiter";

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to={role === "job_seeker" ? "/candidate-dashboard" : role === "admin" ? "/admin" : "/dashboard"}>
          AI Resume Screening
        </Link>
        <span
          style={{
            marginLeft: "12px",
            fontSize: "11px",
            fontWeight: "600",
            textTransform: "uppercase",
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
          {roleLabel}
        </span>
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
            👤 <strong>{username}</strong>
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
