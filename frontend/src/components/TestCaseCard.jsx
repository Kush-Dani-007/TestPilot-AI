import React, { useState } from 'react';

function getCategoryClass(category) {
  const c = (category || '').toLowerCase();
  if (c.includes('positive')) return 'cat-positive';
  if (c.includes('negative')) return 'cat-negative';
  if (c.includes('edge') || c.includes('boundary')) return 'cat-edge';
  if (c.includes('validation')) return 'cat-validation';
  if (c.includes('security') || c.includes('auth')) return 'cat-security';
  return 'cat-default';
}

function getPriorityClass(priority) {
  const p = (priority || '').toLowerCase();
  if (p === 'high') return 'prio-high';
  if (p === 'low') return 'prio-low';
  return 'prio-medium';
}

function formatJsonBlock(value) {
  if (value === null || value === undefined) return 'None';
  if (typeof value === 'string') return value;
  try {
    return JSON.stringify(value, null, 2);
  } catch {
    return String(value);
  }
}

function TestCaseCard({ testCase, defaultExpanded = false }) {
  const [expanded, setExpanded] = useState(defaultExpanded);

  return (
    <article className={`tc-card ${getCategoryClass(testCase.category)}`}>
      <div className="tc-card-top">
        <div className="tc-id-row">
          <span className="tc-id">{testCase.id}</span>
          <span className={`tc-badge ${getCategoryClass(testCase.category)}`}>
            {testCase.category}
          </span>
          <span className={`tc-prio ${getPriorityClass(testCase.priority)}`}>
            {testCase.priority}
          </span>
        </div>
        <span className="tc-status-code">HTTP {testCase.expected_status_code}</span>
      </div>

      <h3 className="tc-title">{testCase.title}</h3>
      <p className="tc-desc">{testCase.description}</p>

      <button
        type="button"
        className="tc-toggle-btn"
        onClick={() => setExpanded((prev) => !prev)}
        aria-expanded={expanded}
      >
        {expanded ? 'Hide Payload & Expected Response ▲' : 'Show Payload & Expected Response ▼'}
      </button>

      {expanded && (
        <div className="tc-details">
          <div className="tc-code-block">
            <span className="tc-code-label">REQUEST PAYLOAD</span>
            <pre>{formatJsonBlock(testCase.request_payload)}</pre>
          </div>
          <div className="tc-code-block">
            <span className="tc-code-label">EXPECTED RESPONSE</span>
            <pre>{formatJsonBlock(testCase.expected_response)}</pre>
          </div>
        </div>
      )}
    </article>
  );
}

export default TestCaseCard;
