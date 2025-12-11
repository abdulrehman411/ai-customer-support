'use client';

import { useState, useRef } from 'react';
import UploadStatus from './UploadStatus';
import { ingestDocument } from '@/lib/api';

const DataIngestion = () => {
  const [uploadStatus, setUploadStatus] = useState<any[]>([]);
  const ticketsFileRef = useRef<HTMLInputElement>(null);
  const knowledgeBaseFileRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (file: File, type: string) => {
    const fileId = Date.now().toString();
    const fileName = file.name;

    // Add to upload status
    setUploadStatus((prev) => [
      ...prev,
      {
        id: fileId,
        filename: fileName,
        status: 'uploading',
        progress: 0,
      },
    ]);

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setUploadStatus((prev) =>
          prev.map((item) =>
            item.id === fileId
              ? { ...item, progress: Math.min(item.progress + 10, 90) }
              : item
          )
        );
      }, 200);

      // Upload file
      const result = await ingestDocument(file);

      clearInterval(progressInterval);

      // Update status to completed
      setUploadStatus((prev) =>
        prev.map((item) =>
          item.id === fileId
            ? {
                ...item,
                status: 'completed',
                progress: 100,
                chunksCreated: result.chunks_created,
              }
            : item
        )
      );
    } catch (error: any) {
      setUploadStatus((prev) =>
        prev.map((item) =>
          item.id === fileId
            ? { ...item, status: 'error', errorMessage: error.message }
            : item
        )
      );
    }
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex flex-wrap justify-between gap-4 mb-10">
        <div className="flex flex-col gap-1">
          <h1 className="text-3xl font-bold leading-tight tracking-tight text-text-light-primary dark:text-text-dark-primary">
            Data Sources
          </h1>
          <p className="text-text-light-secondary dark:text-text-dark-secondary text-base font-normal leading-normal">
            Upload your historical support tickets and knowledge base articles to train the AI.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark p-6">
            <h2 className="text-lg font-semibold text-text-light-primary dark:text-text-dark-primary mb-1">
              Past Support Tickets
            </h2>
            <p className="text-text-light-secondary dark:text-text-dark-secondary text-sm mb-4">
              Upload historical customer conversations.
            </p>
            <input
              type="file"
              ref={ticketsFileRef}
              accept=".csv,.xls,.xlsx"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) handleFileUpload(file, 'tickets');
              }}
              className="hidden"
            />
            <div
              onClick={() => ticketsFileRef.current?.click()}
              className="flex flex-col items-center justify-center gap-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-border-dark px-6 py-10 text-center cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-900/20 transition-colors"
            >
              <div className="flex items-center justify-center size-12 bg-primary/10 dark:bg-primary/20 rounded-full">
                <span className="material-symbols-outlined text-primary dark:text-blue-400 text-3xl">
                  history
                </span>
              </div>
              <div className="flex flex-col">
                <p className="text-sm font-medium text-text-light-primary dark:text-text-dark-primary">
                  <span className="text-primary font-semibold">Click to upload</span> or drag and drop
                </p>
                <p className="text-xs text-text-light-secondary dark:text-text-dark-secondary mt-1">
                  Supports: .csv, .xls
                </p>
              </div>
            </div>
          </div>

          <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark p-6">
            <h2 className="text-lg font-semibold text-text-light-primary dark:text-text-dark-primary mb-1">
              Knowledge Base & FAQs
            </h2>
            <p className="text-text-light-secondary dark:text-text-dark-secondary text-sm mb-4">
              Upload help articles, documentation, and other resources.
            </p>
            <input
              type="file"
              ref={knowledgeBaseFileRef}
              accept=".pdf,.md,.docx,.html,.txt"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) handleFileUpload(file, 'knowledge');
              }}
              className="hidden"
            />
            <div
              onClick={() => knowledgeBaseFileRef.current?.click()}
              className="flex flex-col items-center justify-center gap-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-border-dark px-6 py-10 text-center cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-900/20 transition-colors"
            >
              <div className="flex items-center justify-center size-12 bg-primary/10 dark:bg-primary/20 rounded-full">
                <span className="material-symbols-outlined text-primary dark:text-blue-400 text-3xl">
                  description
                </span>
              </div>
              <div className="flex flex-col">
                <p className="text-sm font-medium text-text-light-primary dark:text-text-dark-primary">
                  <span className="text-primary font-semibold">Click to upload</span> or drag and drop
                </p>
                <p className="text-xs text-text-light-secondary dark:text-text-dark-secondary mt-1">
                  Supports: .pdf, .md, .txt
                </p>
              </div>
            </div>
          </div>
        </div>

        <aside className="lg:col-span-1">
          <UploadStatus uploads={uploadStatus} />
        </aside>
      </div>
    </div>
  );
};

export default DataIngestion;

