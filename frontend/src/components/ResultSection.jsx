import React, { useState } from 'react';
import TestCaseCard from './TestCaseCard.jsx';

function ResultSection({ result, onClear }) {
  const [copied, setCopied] = useState(false);
  const [expandAllKey, setExpandAllKey] = useState(0);
  const [allExpanded, setAllExpanded] = useState(false);

  if (!result) return null;

  const { test_cases: testCases = [], category_counts: counts = {}, metadata = {} } = result;
  const formattedJson = JSON.stringify(result, null, 2);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(formattedJson);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([formattedJson], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    const safeEndpoint = (metadata.endpoint || 'api')
      .replace(/[^a-zA-Z0-9_-]+/g, '_')
      .replace(/^_+|_+$/g, '');
    link.href = url;
    link.download = `testpilot_${(metadata.method || 'api').toLowerCase()}_${safeEndpoint || 'suite'}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const handleToggleExpandAll = () => {
    setAllExpanded((prev) => !prev);
    setExpandAllKey((k) => k + 1);
  };

  return (
    <section className="results-section" aria-label="Generated Test Cases">
      <div className="results-header">
        <div>
          <h2 className="results-heading">Generated Test Suite</h2>
          <p className="results-subheading">
            {metadata.method} {metadata.endpoint} · Model: {metadata.model}
            {metadata.is_mock ? ' (Phase 1 Mock)' : ''}
          </p>
        </div>
        <div className="results-actions">
          <button type="button" className="action-btn" onClick={handleToggleExpandAll}>
            {allExpanded ? 'Collapse All' : 'Expand All'}
          </button>
          <button type="button" className="action-btn" onClick={handleCopy}>
            {copied ? 'Copied!' : 'Copy JSON'}
          </button>
          <button type="button" className="action-btn primary-outline" onClick={handleDownload}>
            Download JSON
          </button>
          <button type="button" className="action-btn danger-outline" onClick={onClear}>
            Clear Results
          </button>
        </div>
      </div>

      <div className="summary-grid">
        <div className="summary-card">
          <span className="summary-label">Total Test Cases</span>
          <span className="summary-value">{counts.total ?? testCases.length}</span>
        </div>
        <div className="summary-card positive">
          <span className="summary-label">Positive</span>
          <span className="summary-value">{counts.positive ?? 0}</span>
        </div>
        <div className="summary-card negative">
          <span className="summary-label">Negative</span>
          <span className="summary-value">{counts.negative ?? 0}</span>
        </div>
        <div className="summary-card edge">
          <span className="summary-label">Edge Cases</span>
          <span className="summary-value">{counts.edge_case ?? 0}</span>
        </div>
        <div className="summary-card validation">
          <span className="summary-label">Validation</span>
          <span className="summary-value">{counts.validation ?? 0}</span>
        </div>
      </div>

      {metadata.assumptions && metadata.assumptions.length > 0 && (
        <div className="assumptions-box">
          <strong>Assumptions &amp; Scope:</strong>
          <ul>
            {metadata.assumptions.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="tc-grid" key={expandAllKey}>
        {testCases.map((tc) => (
          <TestCaseCard key={tc.id} testCase={tc} defaultExpanded={allExpanded} />
        ))}
      </div>
    </section>
  );
}

export default ResultSection;
