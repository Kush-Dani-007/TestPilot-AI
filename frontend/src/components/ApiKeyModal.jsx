import React, { useEffect, useState } from 'react';

function ApiKeyModal({ isOpen, currentKey, onSave, onClose }) {
  const [keyInput, setKeyInput] = useState('');
  const [showKey, setShowKey] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (isOpen) {
      setKeyInput(currentKey || '');
      setShowKey(false);
      setError('');
    }
  }, [isOpen, currentKey]);

  if (!isOpen) return null;

  const handleSave = (e) => {
    e.preventDefault();
    const trimmed = keyInput.trim();
    if (!trimmed) {
      setError('Please enter a valid Groq API Key.');
      return;
    }
    onSave(trimmed);
    onClose();
  };

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="api-key-modal-title">
      <div className="modal-card">
        <div className="modal-header">
          <h2 id="api-key-modal-title" className="modal-title">
            Configure Groq API Key
          </h2>
          <button
            type="button"
            className="modal-close-btn"
            aria-label="Close modal"
            onClick={onClose}
          >
            ✕
          </button>
        </div>

        <form onSubmit={handleSave}>
          <div className="modal-body">
            <label htmlFor="groq-api-key-input" className="field-label">
              GROQ API KEY
            </label>
            <div className="key-input-wrapper">
              <input
                id="groq-api-key-input"
                type={showKey ? 'text' : 'password'}
                className="modal-input"
                placeholder="gsk_..."
                value={keyInput}
                onChange={(e) => {
                  setKeyInput(e.target.value);
                  if (error) setError('');
                }}
                autoFocus
              />
              <button
                type="button"
                className="toggle-visibility-btn"
                onClick={() => setShowKey((prev) => !prev)}
              >
                {showKey ? 'Hide' : 'Show'}
              </button>
            </div>
            {error && <p className="modal-error" role="alert">{error}</p>}
            <p className="modal-hint">
              Your key is kept only in memory for this session and is never saved to localStorage.
            </p>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn-primary">
              Save
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default ApiKeyModal;
