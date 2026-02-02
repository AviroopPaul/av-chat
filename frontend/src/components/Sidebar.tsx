import { NavLink } from 'react-router-dom';
import { 
  HiOutlineChatBubbleLeftRight, 
  HiOutlinePuzzlePiece, 
  HiOutlineCog6Tooth,
  HiOutlineChevronLeft,
  HiOutlineChevronRight,
  HiOutlinePlus,
  HiOutlineTrash
} from 'react-icons/hi2';
import './Sidebar.css';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface Session {
  id: string;
  messages: Message[];
}

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
  sessions: Session[];
  currentSessionId: string | null;
  onSelectSession: (session: Session) => void;
  onDeleteSession: (sessionId: string) => void;
  onNewChat: () => void;
}

const Sidebar = ({ 
  collapsed, 
  onToggle, 
  sessions, 
  currentSessionId, 
  onSelectSession, 
  onDeleteSession, 
  onNewChat 
}: SidebarProps) => {
  
  const getSessionTitle = (session: Session) => {
    if (session.messages.length > 0) {
      const firstMessage = session.messages[0].content;
      return firstMessage.length > 25 ? firstMessage.substring(0, 25) + '...' : firstMessage;
    }
    return 'New Chat';
  };

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <button className="new-chat-btn" onClick={onNewChat} title="New Chat">
          <HiOutlinePlus className="icon" />
          {!collapsed && <span>New Chat</span>}
        </button>
        <button className="toggle-btn" onClick={onToggle} title={collapsed ? 'Expand' : 'Collapse'}>
          {collapsed ? <HiOutlineChevronRight /> : <HiOutlineChevronLeft />}
        </button>
      </div>

      {/* Chat Sessions List */}
      <div className="sessions-section">
        {!collapsed && sessions.length > 0 && (
          <div className="section-label">Recent Chats</div>
        )}
        <div className="sessions-list">
          {sessions.map(session => (
            <div 
              key={session.id} 
              className={`session-row ${currentSessionId === session.id ? 'active' : ''}`}
            >
              <button 
                className="session-item"
                onClick={() => onSelectSession(session)}
                title={getSessionTitle(session)}
              >
                <HiOutlineChatBubbleLeftRight className="icon" />
                {!collapsed && <span>{getSessionTitle(session)}</span>}
              </button>
              {!collapsed && (
                <button
                  type="button"
                  className="session-delete-btn"
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeleteSession(session.id);
                  }}
                  title="Delete chat"
                  aria-label="Delete chat"
                >
                  <HiOutlineTrash />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Bottom Navigation */}
      <div className="sidebar-footer">
        <NavLink to="/integrations" className="footer-link" title="Integrations">
          <HiOutlinePuzzlePiece className="icon" />
          {!collapsed && <span>Integrations</span>}
        </NavLink>
        <NavLink to="/settings" className="footer-link" title="Settings">
          <HiOutlineCog6Tooth className="icon" />
          {!collapsed && <span>Settings</span>}
        </NavLink>
      </div>
    </aside>
  );
};

export default Sidebar;
