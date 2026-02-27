import React from 'react';
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Legend, Tooltip, ResponsiveContainer } from 'recharts';
import './ResultsRadar.css';

function ResultsRadar({ scores }) {
  const thematicNames = {
    passwords: '🔐 Mots de passe',
    web_browsing: '🌐 Navigation web',
    emails: '📧 Emails/Phishing',
    social_media: '👥 Réseaux sociaux'
  };

  // Préparer les données pour le radar
  const radarData = Object.entries(scores.thematic_scores).map(([key, value]) => ({
    name: thematicNames[key] || key,
    value: (value / 10) * 100, // Convertir en pourcentage
    fullMark: 100
  }));

  // Déterminer la couleur du risque
  const getRiskColor = (level) => {
    const colors = {
      'low': '#22c55e',
      'moderate': '#eab308',
      'high': '#ef4444'
    };
    return colors[level] || '#666';
  };

  const getRiskLabel = (level) => {
    const labels = {
      'low': 'Faible',
      'moderate': 'Modéré',
      'high': 'Élevé'
    };
    return labels[level] || level;
  };

  return (
    <div className="results-radar">
      <div className="score-summary">
        <h3>Score Global de Risque</h3>
        <div className="score-display">
          <div className="score-circle" style={{ borderColor: getRiskColor(scores.risk_level) }}>
            <span className="score-number">{scores.global_score.toFixed(1)}</span>
            <span className="score-label">/100</span>
          </div>
          <div className="risk-info">
            <p className="risk-level" style={{ color: getRiskColor(scores.risk_level) }}>
              {getRiskLabel(scores.risk_level)}
            </p>
          </div>
        </div>
      </div>

      <div className="radar-container">
        <ResponsiveContainer width="100%" height={400}>
          <RadarChart data={radarData}>
            <PolarGrid stroke="#e5e7eb" />
            <PolarAngleAxis dataKey="name" />
            <PolarRadiusAxis angle={90} domain={[0, 100]} />
            <Radar 
              name="Score de risque" 
              dataKey="value" 
              stroke={getRiskColor(scores.risk_level)}
              fill={getRiskColor(scores.risk_level)}
              fillOpacity={0.6}
            />
            <Tooltip 
              formatter={(value) => `${value.toFixed(1)}%`}
              contentStyle={{ backgroundColor: '#fff', border: '1px solid #ccc' }}
            />
            <Legend />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      <div className="thematic-breakdown">
        <h4>Détail par thématique</h4>
        {Object.entries(scores.thematic_scores).map(([key, value]) => (
          <div key={key} className="thematic-item">
            <span className="thematic-name">{thematicNames[key]}</span>
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{ 
                  width: `${(value / 10) * 100}%`,
                  backgroundColor: getRiskColor(value > 6.7 ? 'high' : value > 3.3 ? 'moderate' : 'low')
                }}
              />
            </div>
            <span className="thematic-score">{value.toFixed(1)}/10</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ResultsRadar;
