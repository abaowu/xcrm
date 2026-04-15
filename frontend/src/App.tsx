import { Link, Navigate, Route, Routes } from "react-router-dom";
import ClubIntel from "./pages/ClubIntel";
import CustomerDetail from "./pages/CustomerDetail";
import CustomerNew from "./pages/CustomerNew";
import Customers from "./pages/Customers";
import Dashboard from "./pages/Dashboard";

export default function App() {
  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">CRM Agent</div>
        <nav className="nav">
          <Link to="/">Dashboard</Link>
          <Link to="/customers">Customers</Link>
          <Link to="/club-intel">Club intel</Link>
        </nav>
      </header>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/club-intel" element={<ClubIntel />} />
        <Route path="/customers" element={<Customers />} />
        <Route path="/customers/new" element={<CustomerNew />} />
        <Route path="/customers/:id" element={<CustomerDetail />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}
