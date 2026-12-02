import { HiOutlineBars3, HiOutlineBell } from 'react-icons/hi2';

export default function Header({ title, subtitle, collapsed, onToggle }) {
  return (
    <header className={`header ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <div className="header-left">
        <button type="button" className="header-toggle" onClick={onToggle} aria-label="Toggle navigation">
          <HiOutlineBars3 />
        </button>
        <div>
          <div className="header-title">{title || 'Dashboard'}</div>
          {subtitle && <div className="header-subtitle">{subtitle}</div>}
        </div>
      </div>
      <div className="header-right">
        <button type="button" className="header-icon-btn" aria-label="Public status notifications">
          <HiOutlineBell />
          <span className="header-badge" />
        </button>
        <div className="header-user-info" aria-label="Public EcoSort workspace">
          <div className="header-avatar">E</div>
          <div>
            <div className="header-user-name">EcoSort Public</div>
            <div className="header-user-role">Read-only analytics</div>
          </div>
        </div>
      </div>
    </header>
  );
}
