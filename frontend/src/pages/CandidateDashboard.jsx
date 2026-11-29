import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import { useAuth } from "../context/AuthContext";
import "./CandidateDashboard.css";

function CandidateDashboard() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  const username = user?.name || user?.username || localStorage.getItem("username") || "Candidate";

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      setLoading(true);
      setError("");
      const response = await api.get("/candidates/portal/me");
      setData(response.data);
    } catch (err) {
      console.error("Failed to load candidate profile:", err);
      setError(
        err.response?.data?.detail ||
          "Unable to load candidate profile. Please check the backend."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleRefreshRecs = async (useReranker = false) => {
    try {
      setRefreshing(true);
      setError("");
      setSuccessMsg("");
      const res = await api.post(`/candidates/portal/recommendations/refresh?use_reranker=${useReranker}`);
      setSuccessMsg(
        useReranker
          ? "Job recommendations refreshed with Cross-Encoder precision!"
          : "Job recommendations refreshed successfully!"
      );
      await fetchProfile();
    } catch (err) {
      console.error("Refresh error:", err);
      setError(err.response?.data?.detail || "Failed to refresh recommendations.");
    } finally {
      setRefreshing(false);
    }
  };

  if (loading) {
    return (
      <div className="candidate-portal-loading">
        <div className="loading-spinner"></div>
        <h2>Loading your candidate profile...</h2>
        <p>Fetching ATS analysis and tailored job matches</p>
      </div>
    );
  }

  const candidate = data?.candidate;
  const resume = data?.resume;
  const evaluation = data?.evaluation;
  const skillGap = data?.skill_gap;
  const recommendations = data?.recommendations || [];

  return (
    <div className="candidate-portal">
      {/* HEADER BANNER */}
      <header className="candidate-hero">
        <div className="candidate-hero-content">
          <div className="candidate-badge">Candidate Self-Service Portal</div>
          <h1>Welcome, {candidate?.name || username}!</h1>
          <p className="candidate-subhead">
            Track your ATS resume evaluation score, analyze skill gaps, and explore AI-matched jobs.
          </p>

          <div className="candidate-meta-chips">
            <span className="meta-chip">
              ID: <strong>{candidate?.candidate_code || "New Candidate"}</strong>
            </span>
            {resume && (
              <span className="meta-chip">
                Resume: <strong>{resume.filename}</strong>
              </span>
            )}
            <span className="meta-chip">
              Role: <strong>Job Seeker</strong>
            </span>
          </div>
        </div>

        <div className="candidate-hero-actions">
          <Link to="/upload" className="portal-primary-btn">
            📤 {resume ? "Update Resume" : "Upload Resume"}
          </Link>
        </div>
      </header>

      {/* NOTIFICATIONS */}
      {error && (
        <div className="portal-alert error">
          <span>⚠️ {error}</span>
          <button onClick={() => setError("")}>✕</button>
        </div>
      )}

      {successMsg && (
        <div className="portal-alert success">
          <span>✅ {successMsg}</span>
          <button onClick={() => setSuccessMsg("")}>✕</button>
        </div>
      )}

      {!resume ? (
        /* NO RESUME STATE */
        <div className="portal-empty-card">
          <div className="empty-graphic">📄</div>
          <h2>No Resume Uploaded Yet</h2>
          <p>
            Upload your resume (PDF or DOCX format) to unlock instant ATS scoring,
            technical skill gap extraction, and precision job recommendations.
          </p>
          <Link to="/upload" className="portal-primary-btn large">
            Upload Your Resume Now (PDF / DOCX)
          </Link>
        </div>
      ) : (
        /* MAIN CONTENT GRID */
        <div className="portal-grid">
          {/* LEFT: ATS & EVALUATION */}
          <div className="portal-column-left">
            {/* SCORE CARD */}
            <div className="portal-card">
              <div className="card-header">
                <h3>📊 ATS Resume Grader & Verdict</h3>
                <span className={`decision-pill decision-${evaluation?.decision?.toLowerCase()}`}>
                  {evaluation?.decision || "EVALUATED"}
                </span>
              </div>

              <div className="score-summary-grid">
                <div className="score-dial-box">
                  <div className="score-circle">
                    <span className="score-number">{evaluation?.score ?? "--"}</span>
                    <span className="score-label">/ 100</span>
                  </div>
                  <span className="dial-caption">Overall Quality Score</span>
                </div>

                <div className="score-stats-list">
                  <div className="stat-row">
                    <span className="stat-label">Match Percentage</span>
                    <span className="stat-value">{evaluation?.match_percentage ?? 0}%</span>
                  </div>
                  <div className="stat-row">
                    <span className="stat-label">ML Suitability Confidence</span>
                    <span className="stat-value">{evaluation?.ml_confidence ?? 0}%</span>
                  </div>
                  <div className="stat-row">
                    <span className="stat-label">AI Category Prediction</span>
                    <span className="stat-value">{evaluation?.ml_prediction || "Software"}</span>
                  </div>
                </div>
              </div>

              {evaluation?.summary && (
                <div className="evaluation-summary-box">
                  <strong>Assessment Summary:</strong>
                  <p>{evaluation.summary}</p>
                </div>
              )}
            </div>

            {/* SKILL GAP CARD */}
            <div className="portal-card">
              <div className="card-header">
                <h3>🎯 Skill Intelligence & Recommendations</h3>
              </div>

              <div className="skills-block">
                <h4>Matched Skills ({skillGap?.matched_skills?.length || 0})</h4>
                <div className="skill-pills-wrap">
                  {skillGap?.matched_skills && skillGap.matched_skills.length > 0 ? (
                    skillGap.matched_skills.map((s, idx) => (
                      <span key={idx} className="skill-pill matched">
                        ✓ {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-muted">None extracted</span>
                  )}
                </div>
              </div>

              <div className="skills-block" style={{ marginTop: "16px" }}>
                <h4>Skills to Acquire ({skillGap?.missing_skills?.length || 0})</h4>
                <div className="skill-pills-wrap">
                  {skillGap?.missing_skills && skillGap.missing_skills.length > 0 ? (
                    skillGap.missing_skills.map((s, idx) => (
                      <span key={idx} className="skill-pill missing">
                        + {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-muted">Strong coverage; no major gaps</span>
                  )}
                </div>
              </div>

              {skillGap?.recommendations && skillGap.recommendations.length > 0 && (
                <div className="learning-recommendations-box">
                  <strong>Suggested Learning Paths:</strong>
                  <ul>
                    {skillGap.recommendations.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>

          {/* RIGHT: JOB RECOMMENDATIONS */}
          <div className="portal-column-right">
            <div className="portal-card recommendations-card">
              <div className="card-header flex-header">
                <div>
                  <h3>💼 Tailored Job Recommendations</h3>
                  <p className="card-subtitle">
                    Ranked by dual semantic embedding (SBERT) and skill overlap
                  </p>
                </div>

                <div className="recs-actions">
                  <button
                    onClick={() => handleRefreshRecs(false)}
                    disabled={refreshing}
                    className="recs-btn secondary"
                    title="Recalculate matches"
                  >
                    🔄 Refresh
                  </button>
                  <button
                    onClick={() => handleRefreshRecs(true)}
                    disabled={refreshing}
                    className="recs-btn primary"
                    title="Rerank with two-stage Cross-Encoder"
                  >
                    ⚡ Cross-Encoder
                  </button>
                </div>
              </div>

              {recommendations.length === 0 ? (
                <div className="no-recs-box">
                  <p>No job recommendations stored yet.</p>
                  <button onClick={() => handleRefreshRecs(true)} className="portal-primary-btn">
                    Compute Recommended Jobs
                  </button>
                </div>
              ) : (
                <div className="recs-list">
                  {recommendations.map((rec, index) => (
                    <article key={rec.recommendation_id || index} className="rec-job-item">
                      <div className="rec-job-top">
                        <div className="rec-job-title-group">
                          <span className="rec-rank-badge">#{index + 1}</span>
                          <h4>{rec.job_title}</h4>
                        </div>
                        <div className="rec-score-pill">
                          <span className="rec-score-val">{rec.similarity_score}%</span>
                          <span className="rec-score-txt">Match</span>
                        </div>
                      </div>

                      <div className="rec-job-meta">
                        <span>⏳ {rec.experience || "1-3 Years"}</span>
                        <span>📍 {rec.location || "Remote"}</span>
                      </div>

                      <p className="rec-job-desc">
                        {rec.job_description || "Software development position."}
                      </p>

                      <div className="rec-job-skills">
                        <strong>Required: </strong>
                        <span>{rec.required_skills}</span>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default CandidateDashboard;
