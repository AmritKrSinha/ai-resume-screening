import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { FileUploadProps } from '../types';
import { uploadResume, uploadJob } from '../services/api';
import LoadingSpinner from './LoadingSpinner';
import toast from 'react-hot-toast';

const FileUpload: React.FC<FileUploadProps> = ({ onUploadSuccess, type }) => {
  const [uploading, setUploading] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      toast.error('Please upload a PDF file');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB');
      return;
    }

    setUploading(true);
    setPreview(file.name);

    try {
      const uploadFn = type === 'resume' ? uploadResume : uploadJob;
      const result = await uploadFn(file);
      
      toast.success(`${type === 'resume' ? 'Resume' : 'Job description'} uploaded successfully!`);
      onUploadSuccess(result);
      
    } catch (error: any) {
      console.error('Upload error:', error);
      toast.error(error.response?.data?.detail || 'Upload failed. Please try again.');
      setPreview(null);
    } finally {
      setUploading(false);
    }
  }, [type, onUploadSuccess]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
  });

  return (
    <div className="upload-container">
      <div
        {...getRootProps()}
        className={`upload-area ${isDragActive ? 'dragging' : ''} ${uploading ? 'uploading' : ''}`}
      >
        <input {...getInputProps()} />
        
        <div className="text-center">
          {uploading ? (
            <>
              <LoadingSpinner size="lg" />
              <p className="upload-text">Uploading and processing...</p>
              {preview && (
                <p className="upload-subtext">
                  <i className="fas fa-file-pdf mr-2"></i>
                  {preview}
                </p>
              )}
            </>
          ) : (
            <>
              <div className="upload-icon">
                <i className="fas fa-cloud-upload-alt fa-3x"></i>
              </div>
              <p className="upload-text">
                {isDragActive
                  ? 'Drop your file here'
                  : `Drag & drop your ${type === 'resume' ? 'resume' : 'job description'} PDF`}
              </p>
              <p className="upload-subtext">
                or <span className="text-primary">browse</span>
              </p>
              <p className="upload-hint">
                PDF only • Max 10MB
              </p>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default FileUpload;