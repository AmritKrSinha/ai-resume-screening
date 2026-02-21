import React from 'react';
import { MatchScoreProps } from '../types';

const MatchScore: React.FC<MatchScoreProps> = ({ score, breakdown }) => {
  const getScoreClass = (score: number) => {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
  };

  const scoreClass = getScoreClass(score);

  return (
    <div className="card">
      <h3 className="text-center mb-4" style={{ fontSize: '1.25rem', fontWeight: 600 }}>Match Analysis</h3>
      
      <div className="score-container">
        <div className={`score-circle ${scoreClass}`}>
          <span className={`score-number ${scoreClass}`}>
            {Math.round(score)}%
          </span>
        </div>
        <p className="score-label">Overall Match Score</p>
      </div>

      <div>
        <h4 style={{ fontWeight: 500, marginBottom: '1rem', color: '#374151' }}>Score Breakdown</h4>
        
        <div className="progress-item">
          <div className="progress-header">
            <span className="progress-label">Skills Match</span>
            <span className="progress-value">{Math.round(breakdown.skills_match)}%</span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${breakdown.skills_match}%` }}
            ></div>
          </div>
        </div>

        <div className="progress-item">
          <div className="progress-header">
            <span className="progress-label">Semantic Similarity</span>
            <span className="progress-value">{Math.round(breakdown.semantic_match)}%</span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${breakdown.semantic_match}%` }}
            ></div>
          </div>
        </div>

        <div className="progress-item">
          <div className="progress-header">
            <span className="progress-label">Experience Match</span>
            <span className="progress-value">{Math.round(breakdown.experience_match)}%</span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${breakdown.experience_match}%` }}
            ></div>
          </div>
        </div>

        <div className="progress-item">
          <div className="progress-header">
            <span className="progress-label">Education Match</span>
            <span className="progress-value">{Math.round(breakdown.education_match)}%</span>
          </div>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${breakdown.education_match}%` }}
            ></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MatchScore;