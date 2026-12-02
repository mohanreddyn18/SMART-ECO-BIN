import { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from '../components/layout/Sidebar';
import Header from '../components/layout/Header';
import { NavLink } from 'react-router-dom';
import { HiOutlineHome, HiOutlineCamera, HiOutlineClock, HiOutlineChartBar, HiOutlineUser } from 'react-icons/hi2';

const PAGE_TITLES = {
  '/dashboard': { title: 'Dashboard', subtitle: 'Overview of your waste management activity' },
  '/detect': { title: 'Waste Detection', subtitle: 'Upload and classify waste images using AI' },
  '/history': { title: 'Classification History', subtitle: 'View your past waste classifications' },
  '/analytics': { title: 'Waste Analytics', subtitle: 'Charts and insights about waste patterns' },
  '/sanitation': { title: 'Data-driven Sanitation Intelligence', subtitle: 'Software-based sanitation status analysis' },
  '/anomalies': { title: 'Anomaly Detection', subtitle: 'Detect unusual patterns in waste data' },
  '/predictions': { title: 'Predictive Insights', subtitle: 'Forecast waste trends from historical data' },
  '/wasteai': { title: 'WasteAI', subtitle: 'AI assistant for waste management questions' },
};

export default function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  const pageInfo = PAGE_TITLES[location.pathname] || { title: 'EcoSort AI', subtitle: '' };

  const handleToggle = () => {
    if (window.innerWidth <= 768) {
      setMobileOpen(!mobileOpen);
    } else {
      setCollapsed(!collapsed);
    }
  };

  return (
    <div className="app-layout">
      <Sidebar
        collapsed={collapsed}
        onToggle={() => setCollapsed(!collapsed)}
        mobileOpen={mobileOpen}
        onMobileClose={() => setMobileOpen(false)}
      />
      <div className={`main-area ${collapsed ? 'sidebar-collapsed' : ''}`}>
        <Header
          title={pageInfo.title}
          subtitle={pageInfo.subtitle}
          collapsed={collapsed}
          onToggle={handleToggle}
        />
        <main className="page-content">
          <Outlet />
        </main>
        <nav className="mobile-bottom-nav" aria-label="Mobile navigation">
          <NavLink to="/dashboard"><HiOutlineHome /><span>Home</span></NavLink>
          <NavLink to="/detect"><HiOutlineCamera /><span>Detect</span></NavLink>
          <NavLink to="/history"><HiOutlineClock /><span>History</span></NavLink>
        </nav>
      </div>
    </div>
  );
}
