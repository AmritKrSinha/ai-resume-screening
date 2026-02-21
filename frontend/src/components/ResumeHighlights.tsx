import React from 'react';
import { ResumeHighlightsProps } from '../types';

const ResumeHighlights: React.FC<ResumeHighlightsProps> = ({
  skills,
  experience,
  filename,
}) => {
  return (
    <div className="card">
      <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '1rem' }}>
        <i className="fas fa-star" style={{ marginRight: '0.5rem', color: '#2563eb' }}></i>
        Resume Highlights
      </h3>
      
      <div style={{ marginBottom: '1.5rem' }}>
        {/* File Info */}
        <div className="highlight-item">
          <i className="fas fa-file-pdf highlight-icon"></i>
          <div className="highlight-content">
            <h4>Filename</h4>
            <p style={{ fontSize: '1rem', fontWeight: 'normal' }}>{filename}</p>
          </div>
        </div>

        {/* Experience */}
        <div className="highlight-item">
          <i className="fas fa-briefcase highlight-icon"></i>
          <div className="highlight-content">
            <h4>Experience</h4>
            <p>{experience} years</p>
          </div>
        </div>

        {/* Skills */}
        <div className="highlight-item">
          <i className="fas fa-code highlight-icon"></i>
          <div className="highlight-content">
            <h4>Top Skills</h4>
            <div className="skills-container">
              {skills.slice(0, 10).map((skill, index) => (
                <span key={index} className="skill-tag">
                  {skill}
                </span>
              ))}
              {skills.length > 10 && (
                <span className="more-skills">
                  +{skills.length - 10} more
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Education (placeholder) */}
        <div className="highlight-item">
          <i className="fas fa-graduation-cap highlight-icon"></i>
          <div className="highlight-content">
            <h4>Education</h4>
            <p style={{ fontSize: '1rem', fontWeight: 'normal', color: '#6b7280' }}>
              Information extracted from resume
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResumeHighlights;