import React, { Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { ShieldCheck } from "lucide-react";

import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import { AuthPanel } from "./components/AuthPanel.jsx";
import { PublicAnalyzer } from "./components/PublicAnalyzer.jsx";
import "./styles/app.css";

const Dashboard = lazy(() => import("./components/Dashboard.jsx").then((module) => ({ default: module.Dashboard })));

function App() {
  const { user, logout } = useAuth();
  const [showAuth, setShowAuth] = React.useState(false);

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark"><ShieldCheck size={22} /></span>
          <div>
            <strong>TrustLens</strong>
            <small>Scam and phishing safety checks</small>
          </div>
        </div>
        {user ? (
          <div className="user-menu">
            <span>{user.name}</span>
            <button className="ghost-button" onClick={logout}>Logout</button>
          </div>
        ) : null}
      </header>
      {user ? <Suspense fallback={<p className="loading-state">Loading community dashboard...</p>}><Dashboard /></Suspense> : showAuth ? <><button className="back-link" onClick={() => setShowAuth(false)}>Back to scam checker</button><AuthPanel /></> : <PublicAnalyzer onSignIn={() => setShowAuth(true)} />}
    </main>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <AuthProvider>
      <App />
    </AuthProvider>
  </React.StrictMode>
);
