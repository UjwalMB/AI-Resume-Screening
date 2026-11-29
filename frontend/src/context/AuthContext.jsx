import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import api from "../api";

export const AuthContext = createContext(null);

/**
 * Normalizes role variations to canonical roles:
 * - "job_seeker" (accepts "jobseeker", "job_seeker", "candidate")
 * - "recruiter"  (accepts "recruiter", "hiring_manager")
 * - "admin"      (accepts "admin", "administrator")
 * Returns null for invalid, falsy, or unknown roles.
 * Unknown roles must NEVER be granted Recruiter access.
 */
export function normalizeRole(role) {
  if (!role) return null;
  const r = String(role).trim().toLowerCase().replace(/[-\s]+/g, "_");
  if (r === "jobseeker" || r === "job_seeker" || r === "candidate") {
    return "job_seeker";
  }
  if (r === "recruiter" || r === "hiring_manager") {
    return "recruiter";
  }
  if (r === "admin" || r === "administrator") {
    return "admin";
  }
  return null;
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("token"));

  const [user, setUser] = useState(() => {
    // 1. Try reading complete structured user object
    const savedUser = localStorage.getItem("user");
    if (savedUser) {
      try {
        const parsed = JSON.parse(savedUser);
        if (parsed && typeof parsed === "object") {
          const validatedRole = normalizeRole(parsed.role);
          if (validatedRole) {
            return {
              ...parsed,
              role: validatedRole
            };
          }
        }
      } catch (e) {
        console.warn("Failed to parse cached user object from localStorage:", e);
      }
    }

    // 2. Fallback to individual keys
    const savedRole = localStorage.getItem("role");
    const savedUsername = localStorage.getItem("username");
    const savedId = localStorage.getItem("user_id");
    const currentToken = localStorage.getItem("token");

    const validatedRole = normalizeRole(savedRole);
    if (currentToken && savedUsername && validatedRole) {
      return {
        id: savedId ? Number(savedId) : null,
        user_id: savedId ? Number(savedId) : null,
        username: savedUsername,
        name: savedUsername,
        email: localStorage.getItem("email") || "",
        role: validatedRole,
        token: currentToken
      };
    }

    return null;
  });

  // Track initial authentication verification if token exists
  const [loading, setLoading] = useState(() => {
    return Boolean(localStorage.getItem("token"));
  });

  // Background verification & synchronization with backend /auth/me
  useEffect(() => {
    const currentToken = localStorage.getItem("token");
    if (!currentToken) {
      setLoading(false);
      return;
    }

    api.get("/auth/me")
      .then((res) => {
        if (res.data && res.data.authenticated) {
          const verifiedRole = normalizeRole(res.data.role || res.data.user?.role);
          if (!verifiedRole) {
            console.error("Server returned unrecognized role, logging out:", res.data);
            logout();
            return;
          }

          const verifiedUsername = res.data.username || res.data.user?.username || "User";
          const verifiedId = res.data.user_id || res.data.user?.id || null;

          const updatedUser = {
            id: verifiedId,
            user_id: verifiedId,
            username: verifiedUsername,
            name: res.data.user?.name || verifiedUsername,
            email: res.data.user?.email || localStorage.getItem("email") || "",
            role: verifiedRole,
            token: currentToken
          };

          setUser(updatedUser);
          localStorage.setItem("user", JSON.stringify(updatedUser));
          localStorage.setItem("role", verifiedRole);
          localStorage.setItem("username", verifiedUsername);
          if (verifiedId) {
            localStorage.setItem("user_id", String(verifiedId));
          }
        } else {
          logout();
        }
      })
      .catch((err) => {
        console.warn("Session re-verification failed:", err);
        // If 401 Unauthorized, invalidate session
        if (err.response?.status === 401) {
          logout();
        }
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const login = useCallback((authData) => {
    if (!authData || !authData.token) {
      console.error("Invalid login data provided to AuthContext:", authData);
      return null;
    }

    const authToken = authData.token;
    const rawRole =
      authData.role ||
      authData.user?.role ||
      (authData.username === "admin" || authData.token === "admin-token" ? "admin" : null);
    const canonicalRole = normalizeRole(rawRole);

    if (!canonicalRole) {
      console.error("Unknown or invalid role in login data:", rawRole);
      return null;
    }

    const username = authData.username || authData.user?.username || "User";
    const userId = authData.user_id || authData.user?.id || null;
    const email = authData.user?.email || authData.email || "";

    const userObj = {
      id: userId,
      user_id: userId,
      username: username,
      name: authData.user?.name || username,
      email: email,
      role: canonicalRole,
      token: authToken
    };

    // Update React State immediately (triggers instant re-render across the entire app)
    setToken(authToken);
    setUser(userObj);
    setLoading(false);

    // Synchronously write to localStorage
    localStorage.setItem("token", authToken);
    localStorage.setItem("authenticated", "true");
    localStorage.setItem("role", canonicalRole);
    localStorage.setItem("username", username);
    localStorage.setItem("user", JSON.stringify(userObj));
    if (userId) {
      localStorage.setItem("user_id", String(userId));
    }
    if (email) {
      localStorage.setItem("email", email);
    }

    return canonicalRole;
  }, []);

  const logout = useCallback(() => {
    // Clear React State immediately
    setToken(null);
    setUser(null);
    setLoading(false);

    // Thoroughly remove all authentication artifacts from storage
    localStorage.removeItem("token");
    localStorage.removeItem("authToken");
    localStorage.removeItem("authenticated");
    localStorage.removeItem("username");
    localStorage.removeItem("role");
    localStorage.removeItem("user_id");
    localStorage.removeItem("email");
    localStorage.removeItem("user");
    localStorage.removeItem("rememberMe");
    try {
      sessionStorage.clear();
    } catch (e) {
      // ignore
    }
  }, []);

  const currentRole = user ? normalizeRole(user.role) : null;
  const isAuthenticated = Boolean(token && user && currentRole);

  const value = {
    token,
    user,
    role: currentRole,
    isAuthenticated,
    isJobSeeker: currentRole === "job_seeker",
    isRecruiter: currentRole === "recruiter",
    isAdmin: currentRole === "admin",
    login,
    logout,
    loading
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
