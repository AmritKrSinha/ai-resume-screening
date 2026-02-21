import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import MatchScore from '../components/MatchScore';
import ResumeHighlights from '../components/ResumeHighlights';
import ChatInterface from '../components/ChatInterface';
import LoadingSpinner from '../components/LoadingSpinner';
import { calculateMatch } from '../services/api';
import { MatchResponse } from '../types';
import toast from 'react-hot-toast';

interface LocationState {
  resumeId: string;
  jobId: string;
  resumeData: any;
  jobData: any;
}

const AnalysisPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state as LocationState;
  const [loading, setLoading] = useState(true);
  const [matchData, setMatchData] = useState<MatchResponse | null>(null);

  useEffect(() => {
    // Check if state exists
    if (!state) {
      toast.error('No data found. Please upload files first.');
      navigate('/');
      return;
    }

    if (!state?.resumeId || !state?.jobId) {
      toast.error('Missing resume or job information');
      navigate('/');
      return;
    }

    const fetchMatch = async () => {
      try {
        setLoading(true);
        
        // Log the data being sent
        console.log('🔍 Sending to backend:', {
          resume_id: state.resumeId,
          job_id: state.jobId,
        });
        
        const result = await calculateMatch({
          resume_id: state.resumeId,
          job_id: state.jobId,
        });
        
        console.log('✅ Received from backend:', result);
        setMatchData(result);
        toast.success('Match calculated successfully!');
        
      } catch (error: any) {
        console.error('❌ Match calculation error:', error);
        
        // Better error message
        const errorMsg = error.response?.data?.detail || 
                        error.message || 
                        'Failed to calculate match';
        toast.error(errorMsg);
        
      } finally {
        setLoading(false);
      }
    };

    fetchMatch();
  }, [state, navigate]);

  if (!state) {
    return (
      <div className="error-container">
        <div className="error-content">
          <h2 className="error-title">No Data Found</h2>
          <p className="error-message">Please upload files from the home page</p>
          <button
            onClick={() => navigate('/')}
            className="btn-primary"
          >
            <i className="fas fa-home" style={{ marginRight: '0.5rem' }}></i>
            Go to Home
          </button>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="loading-container">
        <div className="loading-content">
          <LoadingSpinner size="lg" />
          <p className="loading-text">Analyzing match...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <div className="container" style={{ padding: '2rem 1rem' }}>
        {/* Header */}
        <div className="analysis-header">
          <h1 className="analysis-title">Analysis Results</h1>
          <p className="analysis-subtitle">
            <i className="fas fa-file-pdf" style={{ marginRight: '0.5rem', color: '#2563eb' }}></i>
            {state.resumeData.filename} 
            <span style={{ margin: '0 0.5rem' }}>•</span>
            <i className="fas fa-briefcase" style={{ marginRight: '0.5rem', color: '#2563eb' }}></i>
            {state.jobData.filename}
          </p>
        </div>

        {/* Main Grid */}
        <div className="analysis-grid">
          {/* Left Column - Match Score */}
          <div>
            {matchData && (
              <>
                <MatchScore score={matchData.score} breakdown={matchData.breakdown} />
                
                {/* Strengths & Gaps */}
                <div className="card" style={{ marginTop: '2rem' }}>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '1rem' }}>
                    <i className="fas fa-chart-pie" style={{ marginRight: '0.5rem', color: '#2563eb' }}></i>
                    Analysis
                  </h3>
                  
                  {/* Strengths */}
                  <div className="strengths-section">
                    <h4 className="strengths-title">
                      <i className="fas fa-check-circle" style={{ marginRight: '0.5rem' }}></i>
                      Strengths
                    </h4>
                    <div className="strengths-list">
                      {matchData.strengths && matchData.strengths.length > 0 ? (
                        matchData.strengths.map((strength, idx) => (
                          <div key={idx} className="strength-item">
                            <span className="strength-bullet">•</span>
                            <span>{strength}</span>
                          </div>
                        ))
                      ) : (
                        <p style={{ color: '#6b7280', fontStyle: 'italic' }}>No specific strengths identified</p>
                      )}
                    </div>
                  </div>

                  {/* Gaps */}
                  <div className="gaps-section">
                    <h4 className="gaps-title">
                      <i className="fas fa-times-circle" style={{ marginRight: '0.5rem' }}></i>
                      Gaps
                    </h4>
                    <div>
                      {matchData.gaps && matchData.gaps.length > 0 ? (
                        matchData.gaps.map((gap, idx) => (
                          <div key={idx} className="gap-item">
                            <span className="gap-bullet">•</span>
                            <span>{gap}</span>
                          </div>
                        ))
                      ) : (
                        <p style={{ color: '#6b7280', fontStyle: 'italic' }}>No significant gaps found</p>
                      )}
                    </div>
                  </div>
                </div>

                {/* AI Insights */}
                <div className="insight-card" style={{ marginTop: '2rem' }}>
                  <h4 className="insight-title">
                    <i className="fas fa-lightbulb" style={{ marginRight: '0.5rem' }}></i>
                    AI Insight
                  </h4>
                  <p className="insight-text">{matchData.insights}</p>
                </div>
              </>
            )}
          </div>

          {/* Middle Column - Resume Highlights */}
          <div>
            <ResumeHighlights
              skills={state.resumeData.skills || []}
              experience={state.resumeData.experience_years || 0}
              filename={state.resumeData.filename}
            />
          </div>

          {/* Right Column - Chat Interface */}
          <div>
            <ChatInterface resumeId={state.resumeId} />
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisPage;