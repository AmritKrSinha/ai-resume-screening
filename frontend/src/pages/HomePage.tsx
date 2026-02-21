import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import FileUpload from '../components/FileUpload';
import { UploadResponse } from '../types';
import toast from 'react-hot-toast';

const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const [resume, setResume] = useState<UploadResponse | null>(null);
  const [job, setJob] = useState<UploadResponse | null>(null);

  const handleResumeUpload = (data: UploadResponse) => {
    setResume(data);
    toast.success('Resume uploaded successfully!');
  };

  const handleJobUpload = (data: UploadResponse) => {
    setJob(data);
    toast.success('Job description uploaded successfully!');
  };

  const handleAnalyze = () => {
    if (resume && job) {
      navigate('/analysis', {
        state: {
          resumeId: resume.id,
          jobId: job.id,
          resumeData: resume,
          jobData: job,
        },
      });
    } else {
      toast.error('Please upload both resume and job description');
    }
  };

  // Safely get skills count with null check
  const getSkillsCount = (data: UploadResponse | null) => {
    return data?.skills?.length || 0;
  };

  // Safely get experience years with null check
  const getExperienceYears = (data: UploadResponse | null) => {
    return data?.experience_years || 0;
  };

  return (
    <div className="homepage">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="container">
          <div className="hero-content">
            <h1 className="hero-title">
              AI-Powered Resume Screening
            </h1>
            <p className="hero-subtitle">
              Upload a resume and job description to get instant match scores, 
              insights, and AI-powered Q&A about candidates.
            </p>
            <div className="hero-buttons">
              <button 
                className="btn-primary btn-large"
                onClick={() => document.getElementById('upload-section')?.scrollIntoView({ behavior: 'smooth' })}
              >
                <i className="fas fa-cloud-upload-alt"></i>
                Get Started
              </button>
              <button className="btn-secondary btn-large">
                <i className="fas fa-play"></i>
                Watch Demo
              </button>
            </div>
          </div>
          <div className="hero-image">
            <img 
              src="https://illustrations.popsy.co/white/resume.svg" 
              alt="Resume screening illustration"
              style={{ maxWidth: '100%', height: 'auto' }}
            />
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">Why Choose Our AI Screener?</h2>
            <p className="section-subtitle">
              Powerful features to help you find the best candidates faster
            </p>
          </div>

          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-brain feature-icon"></i>
              </div>
              <h3 className="feature-title">AI-Powered Analysis</h3>
              <p className="feature-description">
                Advanced AI analyzes resumes against job requirements with high accuracy
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-bolt feature-icon"></i>
              </div>
              <h3 className="feature-title">Instant Results</h3>
              <p className="feature-description">
                Get match scores and insights in seconds, not hours
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-comments feature-icon"></i>
              </div>
              <h3 className="feature-title">Interactive Q&A</h3>
              <p className="feature-description">
                Ask questions about candidates and get instant answers
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-chart-pie feature-icon"></i>
              </div>
              <h3 className="feature-title">Detailed Insights</h3>
              <p className="feature-description">
                Understand strengths, gaps, and overall fit for the role
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-shield-alt feature-icon"></i>
              </div>
              <h3 className="feature-title">Secure & Private</h3>
              <p className="feature-description">
                Your documents are encrypted and never shared with third parties
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon-wrapper">
                <i className="fas fa-file-export feature-icon"></i>
              </div>
              <h3 className="feature-title">Export Results</h3>
              <p className="feature-description">
                Save and share analysis reports with your team
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="how-it-works-section">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">How It Works</h2>
            <p className="section-subtitle">
              Three simple steps to screen candidates effectively
            </p>
          </div>

          <div className="steps-container">
            <div className="step-item">
              <div className="step-number">1</div>
              <div className="step-content">
                <div className="step-icon">
                  <i className="fas fa-upload"></i>
                </div>
                <h3 className="step-title">Upload Documents</h3>
                <p className="step-description">
                  Upload the candidate's resume and job description in PDF format
                </p>
              </div>
            </div>

            <div className="step-connector">
              <i className="fas fa-arrow-right"></i>
            </div>

            <div className="step-item">
              <div className="step-number">2</div>
              <div className="step-content">
                <div className="step-icon">
                  <i className="fas fa-magic"></i>
                </div>
                <h3 className="step-title">AI Analysis</h3>
                <p className="step-description">
                  Our AI analyzes skills, experience, and education to calculate match score
                </p>
              </div>
            </div>

            <div className="step-connector">
              <i className="fas fa-arrow-right"></i>
            </div>

            <div className="step-item">
              <div className="step-number">3</div>
              <div className="step-content">
                <div className="step-icon">
                  <i className="fas fa-chart-line"></i>
                </div>
                <h3 className="step-title">Get Insights</h3>
                <p className="step-description">
                  Review match score, strengths, gaps, and chat with AI about the candidate
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Upload Section */}
      <section id="upload-section" className="upload-section">
        <div className="container">
          <div className="upload-card">
            <h2 className="upload-title">Start Screening Now</h2>
            <p className="upload-subtitle">
              Upload your documents and get instant AI-powered insights
            </p>

            <div className="upload-grid">
              <div className="upload-col">
                <div className="upload-header">
                  <span className="upload-badge">Step 1</span>
                  <h3 className="upload-col-title">
                    <i className="fas fa-file-pdf" style={{ color: '#ef4444', marginRight: '0.5rem' }}></i>
                    Upload Resume
                  </h3>
                </div>
                <FileUpload onUploadSuccess={handleResumeUpload} type="resume" />
                {resume && (
                  <div className="upload-success">
                    <div className="success-icon">
                      <i className="fas fa-check-circle"></i>
                    </div>
                    <div className="success-info">
                      <p className="success-filename">{resume.filename}</p>
                      <p className="success-stats">
                        <span>
                          <i className="fas fa-code"></i> 
                          {getSkillsCount(resume)} skills
                        </span>
                        <span>
                          <i className="fas fa-briefcase"></i> 
                          {getExperienceYears(resume)} years exp
                        </span>
                      </p>
                    </div>
                  </div>
                )}
              </div>

              <div className="upload-divider">
                <span>+</span>
              </div>

              <div className="upload-col">
                <div className="upload-header">
                  <span className="upload-badge">Step 2</span>
                  <h3 className="upload-col-title">
                    <i className="fas fa-briefcase" style={{ color: '#2563eb', marginRight: '0.5rem' }}></i>
                    Upload Job Description
                  </h3>
                </div>
                <FileUpload onUploadSuccess={handleJobUpload} type="job" />
                {job && (
                  <div className="upload-success">
                    <div className="success-icon">
                      <i className="fas fa-check-circle"></i>
                    </div>
                    <div className="success-info">
                      <p className="success-filename">{job.filename}</p>
                      <p className="success-stats">
                        <span>
                          <i className="fas fa-code"></i> 
                          {getSkillsCount(job)} required skills
                        </span>
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {resume && job && (
              <div className="analyze-preview">
                <div className="preview-badge">Ready to Analyze!</div>
                <div className="preview-details">
                  <div className="preview-item">
                    <i className="fas fa-file-pdf"></i>
                    <span>{resume.filename}</span>
                  </div>
                  <div className="preview-arrow">
                    <i className="fas fa-arrow-right"></i>
                  </div>
                  <div className="preview-item">
                    <i className="fas fa-briefcase"></i>
                    <span>{job.filename}</span>
                  </div>
                </div>
              </div>
            )}

            <div className="analyze-btn-container">
              <button
                onClick={handleAnalyze}
                disabled={!resume || !job}
                className="analyze-btn"
              >
                <i className="fas fa-magic"></i>
                Analyze Match
                {(!resume || !job) && (
                  <span className="btn-hint">
                    {!resume && !job && ' - Upload both files'}
                    {!resume && job && ' - Upload resume'}
                    {resume && !job && ' - Upload job description'}
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials Section */}
      <section className="testimonials-section">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">Trusted by Recruiters</h2>
            <p className="section-subtitle">
              See what other professionals are saying
            </p>
          </div>

          <div className="testimonials-grid">
            <div className="testimonial-card">
              <div className="testimonial-rating">
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
              </div>
              <p className="testimonial-text">
                "This tool saved me hours of manual resume screening. The AI insights are incredibly accurate!"
              </p>
              <div className="testimonial-author">
                <div className="author-avatar">
                  <i className="fas fa-user-circle"></i>
                </div>
                <div className="author-info">
                  <h4>Sarah Johnson</h4>
                  <p>HR Manager, TechCorp</p>
                </div>
              </div>
            </div>

            <div className="testimonial-card">
              <div className="testimonial-rating">
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
              </div>
              <p className="testimonial-text">
                "The chat feature is a game-changer. I can ask specific questions about candidates and get instant answers."
              </p>
              <div className="testimonial-author">
                <div className="author-avatar">
                  <i className="fas fa-user-circle"></i>
                </div>
                <div className="author-info">
                  <h4>Michael Chen</h4>
                  <p>Technical Recruiter</p>
                </div>
              </div>
            </div>

            <div className="testimonial-card">
              <div className="testimonial-rating">
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
                <i className="fas fa-star"></i>
              </div>
              <p className="testimonial-text">
                "The match score breakdown helps me make data-driven hiring decisions. Highly recommended!"
              </p>
              <div className="testimonial-author">
                <div className="author-avatar">
                  <i className="fas fa-user-circle"></i>
                </div>
                <div className="author-info">
                  <h4>Emily Rodriguez</h4>
                  <p>Talent Acquisition Lead</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="container">
          <div className="cta-card">
            <h2 className="cta-title">Ready to streamline your hiring?</h2>
            <p className="cta-text">
              Join thousands of recruiters who are saving time with AI-powered screening
            </p>
            <button 
              className="btn-primary btn-large"
              onClick={() => document.getElementById('upload-section')?.scrollIntoView({ behavior: 'smooth' })}
            >
              <i className="fas fa-rocket"></i>
              Start Screening Now
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <div className="container">
          <div className="footer-content">
            <div className="footer-logo">
              <h3>AI Resume Screener</h3>
              <p>Making hiring smarter, not harder</p>
            </div>
            <div className="footer-links">
              <div className="footer-column">
                <h4>Product</h4>
                <ul>
                  <li><a href="#">Features</a></li>
                  <li><a href="#">Pricing</a></li>
                  <li><a href="#">API</a></li>
                </ul>
              </div>
              <div className="footer-column">
                <h4>Company</h4>
                <ul>
                  <li><a href="#">About</a></li>
                  <li><a href="#">Blog</a></li>
                  <li><a href="#">Careers</a></li>
                </ul>
              </div>
              <div className="footer-column">
                <h4>Legal</h4>
                <ul>
                  <li><a href="#">Privacy</a></li>
                  <li><a href="#">Terms</a></li>
                  <li><a href="#">Security</a></li>
                </ul>
              </div>
            </div>
          </div>
          <div className="footer-bottom">
            <p>&copy; 2024 AI Resume Screener. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default HomePage;