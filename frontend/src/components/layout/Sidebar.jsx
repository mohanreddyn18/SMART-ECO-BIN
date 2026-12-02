import { NavLink, useLocation } from 'react-router-dom';
import {
  HiOutlineHome,
  HiOutlineCamera,
  HiOutlineClock,
  HiOutlineChartBar,
  HiOutlineShieldCheck,
  HiOutlineExclamationTriangle,
  HiOutlineLightBulb,
  HiOutlineChatBubbleLeftRight
} from 'react-icons/hi2';

const userNavItems = [
  { section: 'Main', items: [
    { to: '/dashboard', icon: HiOutlineHome, label: 'Dashboard' },
    { to: '/detect', icon: HiOutlineCamera, label: 'Waste Detection' },
    { to: '/history', icon: HiOutlineClock, label: 'Classification History' },
    { to: '/analytics', icon: HiOutlineChartBar, label: 'Waste Analytics' },
  ]},
  { section: 'Intelligence', items: [
    { to: '/sanitation', icon: HiOutlineShieldCheck, label: 'Sanitation Intelligence' },
    { to: '/anomalies', icon: HiOutlineExclamationTriangle, label: 'Anomaly Detection' },
    { to: '/predictions', icon: HiOutlineLightBulb, label: 'Predictive Insights' },
  ]},
  { section: 'AI Assistant', items: [
    { to: '/wasteai', icon: HiOutlineChatBubbleLeftRight, label: 'WasteAI' },
  ]}
];

export default function Sidebar({ collapsed, onToggle, mobileOpen, onMobileClose }) {
  const location = useLocation();
  const navItems = userNavItems;

  return (
    <>
      {mobileOpen && (
        <div className="sidebar-overlay show" onClick={onMobileClose} />
      )}
      <aside className={`sidebar ${collapsed ? 'collapsed' : ''} ${mobileOpen ? 'mobile-open' : ''}`}>
        <div className="sidebar-brand">
          <div className="sidebar-brand-icon">E</div>
          <div className="sidebar-brand-text">
            <span className="sidebar-brand-name">EcoSort AI</span>
            <span className="sidebar-brand-tagline">Smart Waste</span>
          </div>
        </div>

        {navItems.map((section) => (
          <div className="sidebar-section" key={section.section}>
            <div className="sidebar-section-title">{section.section}</div>
            <nav className="sidebar-nav">
              {section.items.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `sidebar-link ${isActive ? 'active' : ''}`
                  }
                  onClick={onMobileClose}
                >
                  <span className="sidebar-link-icon">
                    <item.icon />
                  </span>
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </nav>
          </div>
        ))}

      </aside>
    </>
  );
}
