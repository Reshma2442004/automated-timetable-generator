import React, { useState } from 'react';
import { Card, Upload, Button, message, Alert, Steps } from 'antd';
import { UploadOutlined, DownloadOutlined, FileExcelOutlined } from '@ant-design/icons';
import api from '../services/api';

const { Dragger } = Upload;

const BulkUpload = () => {
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);

  const downloadTemplate = async () => {
    try {
      const response = await api.get('/auth/download-template/', {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'teacher_upload_template.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      message.success('Template downloaded successfully!');
    } catch (error) {
      message.error('Failed to download template');
    }
  };

  const uploadProps = {
    name: 'file',
    multiple: false,
    accept: '.csv,.xlsx,.xls',
    beforeUpload: () => false,
    onChange: async (info) => {
      const { file } = info;
      
      if (file.status !== 'uploading') {
        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);
        
        try {
          const response = await api.post('/auth/bulk-upload/teachers/', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
          });
          
          setUploadResult(response.data);
          message.success(response.data.message);
        } catch (error) {
          message.error('Upload failed: ' + (error.response?.data?.error || 'Unknown error'));
        } finally {
          setUploading(false);
        }
      }
    }
  };

  return (
    <div>
      <Card 
        title={<span><FileExcelOutlined /> Bulk Upload Teachers</span>}
        style={{ marginBottom: 24 }}
      >
        <Alert
          message="Upload multiple teacher records at once using CSV or Excel files"
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Steps
          direction="vertical"
          current={-1}
          items={[
            {
              title: 'Download Template',
              description: (
                <Button 
                  icon={<DownloadOutlined />} 
                  onClick={downloadTemplate}
                >
                  Download CSV Template
                </Button>
              )
            },
            {
              title: 'Fill Template',
              description: 'Fill in your teacher data following the template structure'
            },
            {
              title: 'Upload File',
              description: (
                <div style={{ marginTop: 16 }}>
                  <Dragger {...uploadProps}>
                    <p className="ant-upload-drag-icon">
                      <UploadOutlined />
                    </p>
                    <p className="ant-upload-text">
                      Click or drag file to upload
                    </p>
                    <p className="ant-upload-hint">
                      Upload your completed CSV or Excel file with teacher data
                    </p>
                  </Dragger>
                  <Button 
                    type="primary" 
                    loading={uploading}
                    style={{ marginTop: 16 }}
                    disabled
                  >
                    {uploading ? 'Uploading...' : 'Upload Teachers'}
                  </Button>
                </div>
              )
            }
          ]}
        />
      </Card>

      {uploadResult && (
        <Card title="Upload Results">
          <Alert
            message={`Successfully created: ${uploadResult.success_count} teachers`}
            type="success"
            showIcon
            style={{ marginBottom: 16 }}
          />
          
          {uploadResult.error_count > 0 && (
            <Alert
              message={`Errors: ${uploadResult.error_count}`}
              description={
                <ul>
                  {uploadResult.errors?.map((error, index) => (
                    <li key={index}>{error}</li>
                  ))}
                </ul>
              }
              type="warning"
              showIcon
            />
          )}
        </Card>
      )}
    </div>
  );
};

export default BulkUpload;
