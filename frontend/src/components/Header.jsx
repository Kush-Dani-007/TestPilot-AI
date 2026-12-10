import React from 'react';

function Header({ hasApiKey, serverKeyConfigured, onOpenModal }) {
  const isConfigured = hasApiKey || serverKeyConfigured;

  return (
    <header className="app-header">
      <div className="header-inner">
        <div className="brand-group">
          <div className="brand-logo" aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M4.5 3L13 8L4.5 13V3Z" fill="#ffffff" />
            </svg>
          </div>
          <div className="brand-text">
            <h1 className="brand-title">
              TestPilot <span className="brand-ai">AI</span>
            </h1>
            <p className="brand-subtitle">AI-Powered REST API Test Case Generator</p>
          </div>
        </div>

        <div className="header-actions">
          <button
            type="button"
            className={`api-key-btn ${isConfigured ? 'configured' : ''}`}
            onClick={onOpenModal}
          >
            <span className={`status-dot ${isConfigured ? 'dot-green' : 'dot-orange'}`} />
            <span>{hasApiKey ? 'API Key Set' : serverKeyConfigured ? 'Server Key Active' : 'Set API Key'}</span>
          </button>
          <span className="version-badge">v1.0</span>
        </div>
      </div>
    </header>
  );
}

export default Header;
