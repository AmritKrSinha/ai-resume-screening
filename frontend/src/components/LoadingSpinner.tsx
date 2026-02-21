import React from 'react';
import { LoadingSpinnerProps } from '../types';

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ size = 'md' }) => {
  const getSizeClass = () => {
    switch(size) {
      case 'sm': return 'spinner-sm';
      case 'md': return 'spinner-md';
      case 'lg': return 'spinner-lg';
      default: return 'spinner-md';
    }
  };

  return (
    <div className="spinner-container">
      <div className={`spinner ${getSizeClass()}`}></div>
    </div>
  );
};

export default LoadingSpinner;