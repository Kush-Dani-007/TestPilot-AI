import React, { useEffect, useState } from 'react';
import Header from './components/Header.jsx';
import ApiInput from './components/ApiInput.jsx';
import ApiKeyModal from './components/ApiKeyModal.jsx';
import ResultSection from './components/ResultSection.jsx';
import { checkHealth, generateTestCases } from './services/api.js';

function App() {
  const [apiKey, setApiKey] = useState('');
  const [serverKeyConfigured, setServerKeyConfigured] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const [method, setMethod] = useState('POST');
  const [endpoint, setEndpoint] = useState('');
  const [description, setDescription] = useState('');
  const [requestBody, setRequestBody] = useState('');

  const [loading, setLoading] = useState(false);
  const [validationError, setValidationError] = useState('');
  const [apiError, setApiError] = useState('');
  const [result, setResult] = useState(null);

  useEffect(() => {
    checkHealth()
      .then((data) => {
        if (data && data.groq_configured) {
          setServerKeyConfigured(true);
        }
      })
      .catch(() => {
        // Backend may still be starting up
      });
  }, []);

  const showBanner = !apiKey && !serverKeyConfigured;

  const validateInputs = () => {
    const trimmedEndpoint = endpoint.trim();
    const trimmedDesc = description.trim();

    if (!trimmedEndpoint) {
      return 'Please enter an API endpoint or URL (e.g. /api/users).';
    }
    if (!trimmedEndpoint.startsWith('/') && !trimmedEndpoint.startsWith('http://') && !trimmedEndpoint.startsWith('https://')) {
      return 'Endpoint must start with "/" (e.g. /api/users) or "http(s)://".';
    }
    if (!trimmedDesc) {
      return 'API description is required.';
    }
    if (trimmedDesc.length < 5) {
      return 'API description must be at least 5 characters long.';
    }
    if (requestBody.trim()) {
      try {
        const parsed = JSON.parse(requestBody);
        if (typeof parsed !== 'object' || parsed === null) {
          return 'Request body must be a valid JSON object or array.';
        }
      } catch {
        return 'Request body contains invalid JSON. Please check your syntax.';
      }
    }
    return '';
  };

  const handleGenerate = async () => {
    setValidationError('');
    setApiError('');

    const errorMsg = validateInputs();
    if (errorMsg) {
      setValidationError(errorMsg);
      return;
    }

    if (!apiKey && !serverKeyConfigured) {
      setIsModalOpen(true);
      setValidationError('Please set your Groq API Key before generating test cases.');
      return;
    }

    setLoading(true);
    try {
      const data = await generateTestCases({
        method,
        endpoint: endpoint.trim(),
        description: description.trim(),
        requestBody: requestBody.trim() ? JSON.parse(requestBody) : null,
        apiKey,
      });
      setResult(data);
    } catch (err) {
      setApiError(err.message || 'Failed to generate test cases.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-shell">
      <Header
        hasApiKey={Boolean(apiKey)}
        serverKeyConfigured={serverKeyConfigured}
        onOpenModal={() => setIsModalOpen(true)}
      />

      <main className="main-container">
        {showBanner && (
          <div className="api-key-banner" role="status">
            <span className="banner-icon" aria-hidden="true">🔑</span>
            <p className="banner-text">
              Set your{' '}
              <button
                type="button"
                className="banner-link"
                onClick={() => setIsModalOpen(true)}
              >
                Groq API Key
              </button>{' '}
              to start generating test cases.
            </p>
          </div>
        )}

        <ApiInput
          method={method}
          setMethod={setMethod}
          endpoint={endpoint}
          setEndpoint={setEndpoint}
          description={description}
          setDescription={setDescription}
          requestBody={requestBody}
          setRequestBody={setRequestBody}
          onGenerate={handleGenerate}
          loading={loading}
          validationError={validationError}
        />

        {apiError && (
          <div className="api-error-banner" role="alert">
            <strong>Generation Error:</strong> {apiError}
          </div>
        )}

        {loading && (
          <div className="loading-panel" role="status" aria-live="polite">
            <div className="loading-spinner-lg" aria-hidden="true" />
            <p>Analyzing endpoint and generating structured test cases with Groq AI...</p>
          </div>
        )}

        {!loading && result && (
          <ResultSection result={result} onClear={() => setResult(null)} />
        )}
      </main>

      <ApiKeyModal
        isOpen={isModalOpen}
        currentKey={apiKey}
        onSave={(key) => {
          setApiKey(key);
          setValidationError('');
        }}
        onClose={() => setIsModalOpen(false)}
      />
    </div>
  );
}

export default App;
