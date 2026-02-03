import { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  HiOutlineEnvelope, 
  HiOutlineCloudArrowUp,
  HiOutlineCheckCircle, 
  HiOutlineXCircle,
  HiOutlineEye,
  HiOutlineEyeSlash
} from 'react-icons/hi2';
import './Integrations.css';

const API_URL = import.meta.env.PROD ? '/api' : 'http://localhost:8000/api';

interface Integration {
  name: string;
  configured: boolean;
}

const Integrations = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([]);
  const [gmailClientId, setGmailClientId] = useState('');
  const [gmailClientSecret, setGmailClientSecret] = useState('');
  const [gmailRefreshToken, setGmailRefreshToken] = useState('');
  const [showSecrets, setShowSecrets] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadIntegrations();
  }, []);

  const loadIntegrations = async () => {
    try {
      const response = await axios.get(`${API_URL}/integrations`);
      setIntegrations(response.data);
    } catch (error) {
      console.error("Error loading integrations:", error);
    }
  };

  const handleConfigureGmail = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await axios.post(`${API_URL}/integrations/gmail`, {
        client_id: gmailClientId,
        client_secret: gmailClientSecret,
        refresh_token: gmailRefreshToken,
      });
      loadIntegrations();
      setGmailClientId('');
      setGmailClientSecret('');
      setGmailRefreshToken('');
    } catch (error) {
      console.error("Error configuring Gmail:", error);
    } finally {
      setSaving(false);
    }
  };

  const gmailIntegration = integrations.find(int => int.name === 'gmail');
  const driveIntegration = integrations.find(int => int.name === 'google_drive');

  return (
    <div className="integrations-page">
      <div className="page-header">
        <h1>Integrations</h1>
        <p>Connect your accounts to enhance your chat experience</p>
      </div>

      <div className="integrations-grid">
        <div className="integration-card">
          <div className="card-header">
            <div className="card-icon gmail">
              <HiOutlineEnvelope />
            </div>
            <div className="card-info">
              <h3>Gmail</h3>
              <div className={`status ${gmailIntegration?.configured ? 'connected' : 'disconnected'}`}>
                {gmailIntegration?.configured ? (
                  <>
                    <HiOutlineCheckCircle />
                    <span>Connected</span>
                  </>
                ) : (
                  <>
                    <HiOutlineXCircle />
                    <span>Not Connected</span>
                  </>
                )}
              </div>
            </div>
          </div>

          <div className="card-body">
            <p className="card-description">
              Connect your Gmail account to send and receive emails through the chat interface.
            </p>

            {gmailIntegration?.configured ? (
              <div className="integration-configured">
                <p className="configured-message">
                  Gmail is connected and ready. Credentials are loaded from your environment or saved configuration.
                </p>
              </div>
            ) : (
              <form onSubmit={handleConfigureGmail} className="config-form">
                <div className="form-group">
                  <label htmlFor="clientId">Client ID</label>
                  <input
                    id="clientId"
                    type="text"
                    value={gmailClientId}
                    onChange={(e) => setGmailClientId(e.target.value)}
                    placeholder="Enter your Google OAuth Client ID"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="clientSecret">
                    Client Secret
                    <button 
                      type="button" 
                      className="toggle-visibility"
                      onClick={() => setShowSecrets(!showSecrets)}
                    >
                      {showSecrets ? <HiOutlineEyeSlash /> : <HiOutlineEye />}
                    </button>
                  </label>
                  <input
                    id="clientSecret"
                    type={showSecrets ? 'text' : 'password'}
                    value={gmailClientSecret}
                    onChange={(e) => setGmailClientSecret(e.target.value)}
                    placeholder="Enter your Client Secret"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="refreshToken">Refresh Token</label>
                  <input
                    id="refreshToken"
                    type={showSecrets ? 'text' : 'password'}
                    value={gmailRefreshToken}
                    onChange={(e) => setGmailRefreshToken(e.target.value)}
                    placeholder="Enter your Refresh Token"
                    required
                  />
                </div>

                <button type="submit" className="save-btn" disabled={saving}>
                  {saving ? 'Saving...' : 'Save Configuration'}
                </button>
              </form>
            )}
          </div>
        </div>

        <div className="integration-card">
          <div className="card-header">
            <div className="card-icon drive">
              <HiOutlineCloudArrowUp />
            </div>
            <div className="card-info">
              <h3>Google Drive</h3>
              <div className={`status ${driveIntegration?.configured ? 'connected' : 'disconnected'}`}>
                {driveIntegration?.configured ? (
                  <>
                    <HiOutlineCheckCircle />
                    <span>Connected</span>
                  </>
                ) : (
                  <>
                    <HiOutlineXCircle />
                    <span>Not Connected</span>
                  </>
                )}
              </div>
            </div>
          </div>
          <div className="card-body">
            <p className="card-description">
              Uses the same Google credentials as Gmail. Connect Gmail above to enable Drive—recent files can be used in chat.
            </p>
            {driveIntegration?.configured && (
              <div className="integration-configured">
                <p className="configured-message">
                  Google Drive is connected. Ask about your recent files or documents in chat.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Placeholder for future integrations */}
        <div className="integration-card coming-soon">
          <div className="card-header">
            <div className="card-icon placeholder">
              <span>+</span>
            </div>
            <div className="card-info">
              <h3>More Integrations</h3>
              <span className="coming-soon-badge">Coming Soon</span>
            </div>
          </div>
          <div className="card-body">
            <p className="card-description">
              More integrations like Google Calendar, Slack, and others will be available soon.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Integrations;
