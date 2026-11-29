import { useState, useEffect } from "react";
import api from "../api";
import "./AdminDashboard.css";

function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updatingUser, setUpdatingUser] = useState(null);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  useEffect(() => {
    fetchAdminData();
  }, []);

  const fetchAdminData = async () => {
    try {
      setLoading(true);
      setError("");
      const [statsRes, usersRes] = await Promise.all([
        api.get("/admin/stats"),
        api.get("/admin/users"),
      ]);
      setStats(statsRes.data);
      setUsers(usersRes.data || []);
    } catch (err) {
      console.error("Failed to load admin data:", err);
      setError(
        err.response?.data?.detail ||
          "Failed to load administrative analytics. Ensure you are logged in as admin."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    try {
      setUpdatingUser(userId);
      setError("");
      setSuccessMsg("");
      await api.put(`/admin/users/${userId}/role`, { role: newRole });
      setSuccessMsg(`User #${userId} role updated to ${newRole}`);
      await fetchAdminData();
    } catch (err) {
      console.error("Failed to update role:", err);
      setError(err.response?.data?.detail || "Failed to update user role.");
    } finally {
      setUpdatingUser(null);
    }
  };

  const handleDeleteUser = async (userId, username) => {
    if (!window.confirm(`Are you sure you want to delete user '${username}'?`)) {
      return;
    }
    try {
      setUpdatingUser(userId);
      setError("");
      setSuccessMsg("");
      await api.delete(`/admin/users/${userId}`);
      setSuccessMsg(`User '${username}' deleted successfully.`);
      await fetchAdminData();
    } catch (err) {
      console.error("Failed to delete user:", err);
      setError(err.response?.data?.detail || "Failed to delete user.");
    } finally {
      setUpdatingUser(null);
    }
  };

  if (loading) {
    return (
      <div className="admin-portal-loading">
        <div className="loading-spinner"></div>
        <h2>Loading system analytics...</h2>
        <p>Fetching platform metrics and registered user accounts</p>
      </div>
    );
  }

  const roleStats = stats?.users_by_role || {};
  const evalStats = stats?.evaluations || {};

  return (
    <div className="admin-portal">
      {/* HEADER BANNER */}
      <header className="admin-hero">
        <div>
          <div className="admin-badge">System Administration</div>
          <h1>Platform Operations & RBAC Management</h1>
          <p className="admin-subhead">
            Monitor real-time system performance, manage user roles across all 3 tiers,
            and inspect screening audit metrics.
          </p>
        </div>

        <button onClick={fetchAdminData} className="admin-refresh-btn">
          🔄 Refresh Metrics
        </button>
      </header>

      {/* NOTIFICATIONS */}
      {error && (
        <div className="admin-alert error">
          <span>⚠️ {error}</span>
          <button onClick={() => setError("")}>✕</button>
        </div>
      )}

      {successMsg && (
        <div className="admin-alert success">
          <span>✅ {successMsg}</span>
          <button onClick={() => setSuccessMsg("")}>✕</button>
        </div>
      )}

      {/* KPI METRIC CARDS */}
      <section className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-icon">👥</div>
          <div className="kpi-body">
            <span className="kpi-label">Total Users</span>
            <span className="kpi-value">{stats?.total_users || 0}</span>
            <div className="kpi-subtext">
              <span>Seekers: <strong>{roleStats.job_seeker || 0}</strong></span> •{" "}
              <span>Recruiters: <strong>{roleStats.recruiter || 0}</strong></span> •{" "}
              <span>Admins: <strong>{roleStats.admin || 0}</strong></span>
            </div>
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-icon">📄</div>
          <div className="kpi-body">
            <span className="kpi-label">Resumes Processed</span>
            <span className="kpi-value">{stats?.total_resumes || 0}</span>
            <span className="kpi-subtext">Across PDF & DOCX formats</span>
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-icon">💼</div>
          <div className="kpi-body">
            <span className="kpi-label">Active Job Postings</span>
            <span className="kpi-value">{stats?.total_jobs || 0}</span>
            <span className="kpi-subtext">With experience & location</span>
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-icon">🎯</div>
          <div className="kpi-body">
            <span className="kpi-label">Shortlisted Candidates</span>
            <span className="kpi-value">{evalStats.shortlisted || 0}</span>
            <div className="kpi-subtext">
              <span>Review: <strong>{evalStats.review || 0}</strong></span> •{" "}
              <span>Reject: <strong>{evalStats.rejected || 0}</strong></span>
            </div>
          </div>
        </div>
      </section>

      {/* USER MANAGEMENT TABLE */}
      <section className="admin-section">
        <div className="section-header">
          <div>
            <h2>User Account Management (RBAC)</h2>
            <p>Assign and modify roles for registered platform accounts</p>
          </div>
          <span className="record-count">{users.length} Registered Accounts</span>
        </div>

        <div className="table-responsive">
          <table className="admin-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Username</th>
                <th>Assigned Role</th>
                <th>Profile Association</th>
                <th>Registered At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>
                    <span className="id-badge">#{u.id}</span>
                  </td>
                  <td>
                    <strong>{u.username}</strong>
                  </td>
                  <td>
                    <select
                      className={`role-select role-${u.role}`}
                      value={u.role}
                      disabled={updatingUser === u.id}
                      onChange={(e) => handleRoleChange(u.id, e.target.value)}
                    >
                      <option value="job_seeker">Job Seeker</option>
                      <option value="recruiter">Recruiter</option>
                      <option value="admin">Administrator</option>
                    </select>
                  </td>
                  <td>
                    {u.role === "job_seeker" ? (
                      <span className="assoc-badge candidate">
                        👤 {u.candidate_code || "Linked Candidate"}
                      </span>
                    ) : u.role === "recruiter" ? (
                      <span className="assoc-badge recruiter">
                        💼 {u.job_count} Jobs Created
                      </span>
                    ) : (
                      <span className="assoc-badge admin">
                        🛡️ System Admin
                      </span>
                    )}
                  </td>
                  <td className="text-muted">
                    {u.created_at ? new Date(u.created_at).toLocaleDateString() : "System"}
                  </td>
                  <td>
                    <button
                      onClick={() => handleDeleteUser(u.id, u.username)}
                      disabled={updatingUser === u.id || u.username === "admin"}
                      className="btn-delete"
                      title={u.username === "admin" ? "Default admin cannot be deleted" : "Delete user"}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* SCREENING SYSTEM AUDIT SUMMARY */}
      <section className="admin-section">
        <div className="section-header">
          <div>
            <h2>Screening Engine Decision Breakdown</h2>
            <p>System-wide screening distributions and scoring quality</p>
          </div>
        </div>

        <div className="audit-grid">
          <div className="audit-metric-box">
            <span className="audit-val text-green">{evalStats.shortlisted || 0}</span>
            <span className="audit-lbl">Shortlisted (Score ≥ 75 & Match ≥ 70)</span>
          </div>

          <div className="audit-metric-box">
            <span className="audit-val text-amber">{evalStats.review || 0}</span>
            <span className="audit-lbl">Manual Review (Intermediate)</span>
          </div>

          <div className="audit-metric-box">
            <span className="audit-val text-red">{evalStats.rejected || 0}</span>
            <span className="audit-lbl">Rejected (Score &lt; 50 or Match &lt; 40)</span>
          </div>

          <div className="audit-metric-box">
            <span className="audit-val text-blue">{evalStats.average_score || 0}%</span>
            <span className="audit-lbl">Average Resume Score Across Dataset</span>
          </div>
        </div>
      </section>
    </div>
  );
}

export default AdminDashboard;
