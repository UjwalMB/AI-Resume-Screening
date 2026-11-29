import { useEffect, useState } from "react";
import { useNavigate, useLocation, Link } from "react-router-dom";
import api from "../api";
import { useAuth } from "../context/AuthContext";
import "./Auth.css";

function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, role: currentAuthRole, isAuthenticated } = useAuth();

  const queryParams = new URLSearchParams(location.search);
  const initialPortal = queryParams.get("portal") === "job_seeker" ? "job_seeker" : "recruiter";

  const [portal, setPortal] = useState(initialPortal);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // =====================================================
  // CHECK EXISTING LOGIN
  // =====================================================

  useEffect(() => {
    if (isAuthenticated && currentAuthRole) {
      if (currentAuthRole === "job_seeker") {
        navigate("/candidate-dashboard", { replace: true });
      } else if (currentAuthRole === "recruiter") {
        navigate("/dashboard", { replace: true });
      } else if (currentAuthRole === "admin") {
        navigate("/admin", { replace: true });
      }
    }
  }, []);

  // =====================================================
  // LOGIN
  // =====================================================

  const handleLogin = async (event) => {
    event.preventDefault();

    setError("");

    if (!username.trim()) {
      setError("Please enter your username.");
      return;
    }

    if (!password) {
      setError("Please enter your password.");
      return;
    }

    setLoading(true);

    try {
      const response = await api.post("/auth/login", {
        username: username.trim(),
        password: password,
      });

      console.log("Login response:", response.data);

      if (
        response.data &&
        response.data.authenticated === true &&
        response.data.token
      ) {
        // Update centralized AuthContext immediately and get canonical role
        const assignedRole = login(response.data);

        if (!assignedRole) {
          setError("Your account does not have a recognized role. Please contact support.");
          return;
        }

        // Remember login preference
        localStorage.setItem("rememberMe", rememberMe ? "true" : "false");

        // Strict role-based navigation:
        // Job seekers ALWAYS go to Candidate Dashboard
        // Recruiters ALWAYS go to Recruiter Dashboard
        // Admins go to Admin Overview
        if (assignedRole === "job_seeker") {
          navigate("/candidate-dashboard", { replace: true });
        } else if (assignedRole === "recruiter") {
          navigate("/dashboard", { replace: true });
        } else if (assignedRole === "admin") {
          navigate("/admin", { replace: true });
        } else {
          setError("Unrecognized account role. Cannot route to dashboard.");
        }
      } else {
        setError("Invalid login response from server.");
      }
    } catch (error) {
      console.error("Login error:", error);
      setError(
        error.response?.data?.detail ||
          "Invalid username or password. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // UI
  // =====================================================

  const isJobSeeker = portal === "job_seeker";

  return (
    <div className="auth-page">
      <div className="auth-container">
        {/* =================================================
            LEFT BRAND PANEL
        ================================================= */}
        <section className="auth-brand">
          <div className="auth-brand-content">
            {/* LOGO */}
            <div className="auth-brand-logo">
              <div className="auth-brand-logo-icon">AI</div>
              <div className="auth-brand-logo-text">
                <strong>ResumeAI</strong>
                <span>Intelligent Resume Screening</span>
              </div>
            </div>

            {/* BADGE */}
            <div className="auth-brand-badge">
              {isJobSeeker ? "Candidate Intelligence Portal" : "Recruiter Decision System"}
            </div>

            {/* HEADING */}
            <h2>
              {isJobSeeker ? (
                <>
                  Land your <span>dream job with AI.</span>
                </>
              ) : (
                <>
                  Find the right <span>talent faster.</span>
                </>
              )}
            </h2>

            <p className="auth-brand-description">
              {isJobSeeker
                ? "Upload your resume (PDF/DOCX) for instant ATS evaluation, technical skill gap analysis, and Cross-Encoder ranked job recommendations."
                : "Screen resumes, match candidates with jobs, analyze skills, and make smarter recruitment decisions using AI."}
            </p>

            {/* FEATURES */}
            <div className="auth-features">
              <div className="auth-feature">
                <div className="auth-feature-icon">✓</div>
                <div className="auth-feature-content">
                  <strong>
                    {isJobSeeker ? "ATS Resume Evaluation" : "Intelligent Resume Screening"}
                  </strong>
                  <span>
                    {isJobSeeker
                      ? "Score your resume against industry standards and uncover ranking insights."
                      : "Automatically evaluate resumes using dual NLP and Machine Learning."}
                  </span>
                </div>
              </div>

              <div className="auth-feature">
                <div className="auth-feature-icon">✓</div>
                <div className="auth-feature-content">
                  <strong>
                    {isJobSeeker ? "Tailored Job Recommendations" : "Smart Job Matching"}
                  </strong>
                  <span>
                    {isJobSeeker
                      ? "Discover high-match vacancies ranked by SBERT semantic embeddings."
                      : "Match candidates with the most suitable job opportunities."}
                  </span>
                </div>
              </div>

              <div className="auth-feature">
                <div className="auth-feature-icon">✓</div>
                <div className="auth-feature-content">
                  <strong>Skill Gap Analysis</strong>
                  <span>
                    {isJobSeeker
                      ? "See your matched technical strengths and actionable skill recommendations."
                      : "Identify matched and missing candidate skills instantly."}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="auth-brand-footer">
            AI Resume Screening Platform © 2026
          </div>
        </section>

        {/* =================================================
            RIGHT LOGIN PANEL
        ================================================= */}
        <section className="auth-form-section">
          <div className="auth-card">
            {/* PORTAL SELECTOR TABS */}
            <div className="auth-portal-tabs">
              <button
                type="button"
                className={`auth-portal-tab ${isJobSeeker ? "active job-seeker" : ""}`}
                onClick={() => {
                  setPortal("job_seeker");
                  setError("");
                }}
              >
                🎓 Job Seeker Portal
              </button>
              <button
                type="button"
                className={`auth-portal-tab ${!isJobSeeker ? "active recruiter" : ""}`}
                onClick={() => {
                  setPortal("recruiter");
                  setError("");
                }}
              >
                👔 Recruiter Portal
              </button>
            </div>

            {/* HEADER */}
            <div className="auth-header">
              <p className="auth-eyebrow">
                {isJobSeeker ? "Job Seeker Portal" : "Recruiter Portal"}
              </p>
              <h1>
                {isJobSeeker ? "Candidate Sign In" : "Welcome back"}
              </h1>
              <p>
                {isJobSeeker
                  ? "Sign in to access your ATS scoring, matched jobs, and skill gap insights."
                  : "Sign in to continue to your recruitment dashboard."}
              </p>
            </div>

            {/* FORM */}
            <form className="auth-form" onSubmit={handleLogin}>
              {/* USERNAME */}
              <div className="auth-field">
                <label htmlFor="username">Username</label>
                <div className="auth-input-wrapper">
                  <span className="auth-input-icon">👤</span>
                  <input
                    id="username"
                    className="auth-input"
                    type="text"
                    placeholder={isJobSeeker ? "Enter candidate username" : "Enter recruiter username"}
                    value={username}
                    onChange={(event) => {
                      setUsername(event.target.value);
                      setError("");
                    }}
                    autoComplete="username"
                  />
                </div>
              </div>

              {/* PASSWORD */}
              <div className="auth-field">
                <div className="auth-password-row">
                  <label htmlFor="password">Password</label>
                </div>
                <div className="auth-input-wrapper">
                  <span className="auth-input-icon">🔒</span>
                  <input
                    id="password"
                    className="auth-input auth-password-input"
                    type={showPassword ? "text" : "password"}
                    placeholder="Enter your password"
                    value={password}
                    onChange={(event) => {
                      setPassword(event.target.value);
                      setError("");
                    }}
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    className="auth-show-password"
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    {showPassword ? "Hide" : "Show"}
                  </button>
                </div>
              </div>

              {/* REMEMBER ME */}
              <div className="auth-options">
                <input
                  id="rememberMe"
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(event) => setRememberMe(event.target.checked)}
                />
                <label htmlFor="rememberMe">Remember me</label>
              </div>

              {/* ERROR */}
              {error && (
                <div className="auth-error">
                  <span>⚠</span>
                  <span>{error}</span>
                </div>
              )}

              {/* LOGIN BUTTON */}
              <button
                className="auth-button"
                type="submit"
                disabled={loading}
                style={
                  isJobSeeker
                    ? { background: "linear-gradient(135deg, #059669 0%, #10b981 100%)" }
                    : {}
                }
              >
                {loading ? (
                  <>
                    <span className="auth-spinner"></span>
                    Signing in...
                  </>
                ) : (
                  <>
                    {isJobSeeker ? "Sign in as Job Seeker" : "Sign in as Recruiter"}
                    <span className="auth-button-arrow">→</span>
                  </>
                )}
              </button>
            </form>

            {/* DIVIDER */}
            <div className="auth-divider">
              <span>OR</span>
            </div>

            {/* SIGNUP */}
            <p className="auth-switch">
              {isJobSeeker ? (
                <>
                  New job seeker?{" "}
                  <Link to="/signup?role=job_seeker">Create candidate account</Link>
                </>
              ) : (
                <>
                  Don't have an account?{" "}
                  <Link to="/signup?role=recruiter">Create recruiter account</Link>
                </>
              )}
            </p>

            {/* SECURITY */}
            <div className="auth-security">
              <span>🔒</span>
              <span>Your credentials are securely processed by the platform.</span>
            </div>

            <div className="auth-footer">
              AI Resume Screening Platform
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

export default Login;
