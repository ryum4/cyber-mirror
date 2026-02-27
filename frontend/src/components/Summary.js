import React from 'react';
import './Summary.css';

function Summary({ summary, scores, onReset }) {
  return (
    <div className="summary">
      <h3>📊 Synthèse Pédagogique</h3>
      <div className="summary-content">
        {summary.split('\n').map((paragraph, idx) => (
          paragraph.trim() && <p key={idx}>{paragraph}</p>
        ))}
      </div>
      <button className="reset-btn" onClick={onReset}>
        ← Refaire le questionnaire
      </button>
    </div>
  );
}

export default Summary;
