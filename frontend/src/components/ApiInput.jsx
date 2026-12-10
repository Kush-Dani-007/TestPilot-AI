import React, { useState } from 'react';

const HTTP_METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'];

const METHOD_COLOR_CLASS = {
  GET: 'method-get',
  POST: 'method-post',
  PUT: 'method-put',
  PATCH: 'method-patch',
  DELETE: 'method-delete',
};

function ApiInput({
  method,
  setMethod,
  endpoint,
  setEndpoint,
  description,
  setDescription,
  requestBody,
  setRequestBody,
  onGenerate,
  loading,
  validationError,
}) {
  const [activeTab, setActiveTab] = useState('description');

  const handleSubmit = (e) => {
    e.preventDefault();
    onGenerate();
  };

  return (
    <section className="api-input-card" aria-label="API Test Case Input">
      <form onSubmit={handleSubmit}>
        <div className="input-top-row">
          <div className="method-select-wrapper">
            <select
              aria-label="HTTP Method"
              className={`method-select ${METHOD_COLOR_CLASS[method] || 'method-post'}`}
              value={method}
              onChange={(e) => setMethod(e.target.value)}
            >
              {HTTP_METHODS.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
            <span className="select-chevron" aria-hidden="true">▾</span>
          </div>

          <div className="row-divider" aria-hidden="true" />

          <input
            type="text"
            aria-label="Request URL"
            className="url-input"
            placeholder="Enter request URL  (e.g. /api/users)"
            value={endpoint}
            onChange={(e) => setEndpoint(e.target.value)}
          />

          <button
            type="submit"
            className="generate-btn"
            disabled={loading}
          >
            {loading ? (
              <span className="btn-loading">
                <span className="spinner" aria-hidden="true" />
                Generating...
              </span>
            ) : (
              'Generate'
            )}
          </button>
        </div>

        <div className="tabs-bar" role="tablist" aria-label="API Input Sections">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 'description'}
            className={`tab-btn ${activeTab === 'description' ? 'active' : ''}`}
            onClick={() => setActiveTab('description')}
          >
            Description
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 'body'}
            className={`tab-btn ${activeTab === 'body' ? 'active' : ''}`}
            onClick={() => setActiveTab('body')}
          >
            Body
          </button>
        </div>

        <div className="tab-panel">
          {activeTab === 'description' ? (
            <div className="field-group">
              <div className="field-label-row">
                <label htmlFor="api-description" className="field-label">
                  API DESCRIPTION
                </label>
                <span className="required-badge">REQUIRED</span>
              </div>
              <textarea
                id="api-description"
                className="code-textarea"
                rows={5}
                placeholder={'Describe what this API does.\ne.g. Creates a new user account with name and email fields.'}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>
          ) : (
            <div className="field-group">
              <div className="field-label-row">
                <label htmlFor="request-body" className="field-label">
                  REQUEST BODY
                </label>
                <span className="optional-badge">OPTIONAL · JSON</span>
              </div>
              <textarea
                id="request-body"
                className="code-textarea mono"
                rows={5}
                placeholder={'{\n  "name": "John",\n  "email": "john@example.com"\n}'}
                value={requestBody}
                onChange={(e) => setRequestBody(e.target.value)}
              />
            </div>
          )}

          {validationError && (
            <div className="inline-error" role="alert">
              {validationError}
            </div>
          )}
        </div>
      </form>
    </section>
  );
}

export default ApiInput;
