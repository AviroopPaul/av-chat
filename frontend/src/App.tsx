import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Sidebar from './components/Sidebar';
import Chat from './pages/Chat';
import Integrations from './pages/Integrations';
import Settings from './pages/Settings';
import './App.css';

const API_URL = import.meta.env.PROD ? '/api' : 'http://localhost:8000/api';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface Session {
  id: string;
  messages: Message[];
}

function AppContent() {
  const navigate = useNavigate();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [currentSession, setCurrentSession] = useState<Session | null>(null);

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API_URL}/sessions`);
      setSessions(response.data);
      if (response.data.length > 0) {
        setCurrentSession(response.data[0]);
      } else {
        createNewSession();
      }
    } catch (error) {
      console.error("Error loading sessions:", error);
    }
  };

  const createNewSession = async () => {
    try {
      const response = await axios.post(`${API_URL}/sessions`);
      setCurrentSession(response.data);
      loadSessions();
      navigate('/');
    } catch (error) {
      console.error("Error creating session:", error);
    }
  };

  const toggleSidebar = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  const handleSelectSession = (session: Session) => {
    setCurrentSession(session);
    navigate('/');
  };

  const handleDeleteSession = async (sessionId: string) => {
    try {
      await axios.delete(`${API_URL}/sessions/${sessionId}`);
      const wasCurrent = currentSession?.id === sessionId;
      const remaining = sessions.filter(s => s.id !== sessionId);
      setSessions(remaining);
      if (wasCurrent) {
        if (remaining.length > 0) {
          setCurrentSession(remaining[0]);
        } else {
          await createNewSession();
        }
        navigate('/');
      }
    } catch (error) {
      console.error("Error deleting session:", error);
    }
  };

  const updateCurrentSession = (session: Session) => {
    setCurrentSession(session);
    // Update the session in the sessions list too
    setSessions(prev => prev.map(s => s.id === session.id ? session : s));
  };

  return (
    <div className="app-container">
        <Sidebar 
          collapsed={sidebarCollapsed} 
          onToggle={toggleSidebar}
          sessions={sessions}
          currentSessionId={currentSession?.id || null}
          onSelectSession={handleSelectSession}
          onDeleteSession={handleDeleteSession}
          onNewChat={createNewSession}
        />
        <main className="main-content">
          <Routes>
            <Route 
              path="/" 
              element={
                <Chat 
                  currentSession={currentSession}
                  onSessionUpdate={updateCurrentSession}
                />
              } 
            />
            <Route path="/integrations" element={<Integrations />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
    </div>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
