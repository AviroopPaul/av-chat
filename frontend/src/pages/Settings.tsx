import { useState } from 'react';
import { 
  HiOutlineUser, 
  HiOutlineBell, 
  HiOutlinePaintBrush,
  HiOutlineShieldCheck,
  HiOutlineInformationCircle,
  HiOutlineChevronRight
} from 'react-icons/hi2';
import './Settings.css';

interface SettingSection {
  id: string;
  icon: React.ReactNode;
  title: string;
  description: string;
}

const Settings = () => {
  const [activeSection, setActiveSection] = useState('account');

  const sections: SettingSection[] = [
    {
      id: 'account',
      icon: <HiOutlineUser />,
      title: 'Account',
      description: 'Manage your account settings and preferences',
    },
    {
      id: 'notifications',
      icon: <HiOutlineBell />,
      title: 'Notifications',
      description: 'Configure notification preferences',
    },
    {
      id: 'appearance',
      icon: <HiOutlinePaintBrush />,
      title: 'Appearance',
      description: 'Customize the look and feel',
    },
    {
      id: 'privacy',
      icon: <HiOutlineShieldCheck />,
      title: 'Privacy & Security',
      description: 'Manage your data and security settings',
    },
    {
      id: 'about',
      icon: <HiOutlineInformationCircle />,
      title: 'About',
      description: 'App information and version',
    },
  ];

  return (
    <div className="settings-page">
      <div className="page-header">
        <h1>Settings</h1>
        <p>Manage your account and preferences</p>
      </div>

      <div className="settings-layout">
        <div className="settings-menu">
          {sections.map((section) => (
            <button
              key={section.id}
              className={`menu-item ${activeSection === section.id ? 'active' : ''}`}
              onClick={() => setActiveSection(section.id)}
            >
              <div className="menu-icon">{section.icon}</div>
              <div className="menu-text">
                <span className="menu-title">{section.title}</span>
                <span className="menu-description">{section.description}</span>
              </div>
              <HiOutlineChevronRight className="menu-arrow" />
            </button>
          ))}
        </div>

        <div className="settings-content">
          {activeSection === 'account' && (
            <div className="settings-section">
              <h2>Account Settings</h2>
              <div className="settings-group">
                <div className="setting-item">
                  <label>Display Name</label>
                  <input type="text" placeholder="Enter your name" />
                </div>
                <div className="setting-item">
                  <label>Email</label>
                  <input type="email" placeholder="Enter your email" />
                </div>
              </div>
            </div>
          )}

          {activeSection === 'notifications' && (
            <div className="settings-section">
              <h2>Notification Preferences</h2>
              <div className="settings-group">
                <div className="setting-item toggle-item">
                  <div>
                    <label>Push Notifications</label>
                    <p>Receive push notifications for new messages</p>
                  </div>
                  <label className="toggle">
                    <input type="checkbox" defaultChecked />
                    <span className="toggle-slider"></span>
                  </label>
                </div>
                <div className="setting-item toggle-item">
                  <div>
                    <label>Email Notifications</label>
                    <p>Receive email updates for important events</p>
                  </div>
                  <label className="toggle">
                    <input type="checkbox" />
                    <span className="toggle-slider"></span>
                  </label>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'appearance' && (
            <div className="settings-section">
              <h2>Appearance</h2>
              <div className="settings-group">
                <div className="setting-item">
                  <label>Theme</label>
                  <p>Current theme: Dark (default)</p>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'privacy' && (
            <div className="settings-section">
              <h2>Privacy & Security</h2>
              <div className="settings-group">
                <div className="setting-item toggle-item">
                  <div>
                    <label>Save Chat History</label>
                    <p>Store your conversation history</p>
                  </div>
                  <label className="toggle">
                    <input type="checkbox" defaultChecked />
                    <span className="toggle-slider"></span>
                  </label>
                </div>
                <div className="setting-item">
                  <label>Data Management</label>
                  <button className="danger-btn">Clear All Data</button>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'about' && (
            <div className="settings-section">
              <h2>About</h2>
              <div className="settings-group">
                <div className="setting-item">
                  <label>Version</label>
                  <p>1.0.0</p>
                </div>
                <div className="setting-item">
                  <label>Built with</label>
                  <p>React, TypeScript, Vite</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Settings;
