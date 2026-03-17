import { NavLink, Route, Routes } from 'react-router-dom';
import DashboardPage from './pages/DashboardPage';
import AssistantPage from './pages/AssistantPage';

export default function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1>Job Application Assistant</h1>
          <p>Track applications and use AI-guided intake workflows.</p>
        </div>
        <nav>
          <NavLink to="/" end className={({ isActive }) => (isActive ? 'active-link' : '')}>
            Dashboard
          </NavLink>
          <NavLink to="/assistant" className={({ isActive }) => (isActive ? 'active-link' : '')}>
            Assistant
          </NavLink>
        </nav>
      </header>

      <main className="main-content">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/assistant" element={<AssistantPage />} />
        </Routes>
      </main>
    </div>
  );
}
