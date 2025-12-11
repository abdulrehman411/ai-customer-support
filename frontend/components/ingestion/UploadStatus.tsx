'use client';

interface Upload {
  id: string;
  filename: string;
  status: 'uploading' | 'completed' | 'error';
  progress?: number;
  chunksCreated?: number;
  errorMessage?: string;
}

interface UploadStatusProps {
  uploads: Upload[];
}

const UploadStatus = ({ uploads }: UploadStatusProps) => {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'uploading':
        return (
          <div className="flex-shrink-0 size-8 flex items-center justify-center rounded-full bg-gray-100 dark:bg-gray-800">
            <span className="material-symbols-outlined text-yellow-500 animate-spin" style={{ fontSize: '20px' }}>
              sync
            </span>
          </div>
        );
      case 'completed':
        return (
          <div className="flex-shrink-0 size-8 flex items-center justify-center rounded-full bg-green-100 dark:bg-green-900/40">
            <span className="material-symbols-outlined text-green-500" style={{ fontSize: '20px' }}>
              check_circle
            </span>
          </div>
        );
      case 'error':
        return (
          <div className="flex-shrink-0 size-8 flex items-center justify-center rounded-full bg-red-100 dark:bg-red-900/40">
            <span className="material-symbols-outlined text-red-500" style={{ fontSize: '20px' }}>
              error
            </span>
          </div>
        );
      default:
        return null;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'error':
        return 'text-red-700 dark:text-red-400';
      default:
        return 'text-text-light-primary dark:text-text-dark-primary';
    }
  };

  if (uploads.length === 0) {
    return (
      <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark p-6 h-full sticky top-10">
        <h2 className="text-lg font-semibold text-text-light-primary dark:text-text-dark-primary pb-4">
          Upload Status
        </h2>
        <p className="text-text-light-secondary dark:text-text-dark-secondary text-sm">
          No uploads yet. Upload files to see their status here.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark p-6 h-full sticky top-10">
      <h2 className="text-lg font-semibold text-text-light-primary dark:text-text-dark-primary pb-4">
        Upload Status
      </h2>
      <div className="space-y-4">
        {uploads.map((upload) => (
          <div key={upload.id} className="flex items-center gap-4">
            {getStatusIcon(upload.status)}
            <div className="flex-grow">
              <p className={`text-sm font-medium ${getStatusText(upload.status)}`}>
                {upload.filename}
              </p>
              {upload.status === 'uploading' && (
                <>
                  <div className="flex items-center gap-2 mt-1">
                    <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-1">
                      <div
                        className="bg-primary h-1 rounded-full"
                        style={{ width: `${upload.progress || 0}%` }}
                      />
                    </div>
                    <span className="text-xs font-mono text-text-light-secondary dark:text-text-dark-secondary">
                      {upload.progress}%
                    </span>
                  </div>
                </>
              )}
              {upload.status === 'completed' && (
                <p className="text-xs text-text-light-secondary dark:text-text-dark-secondary mt-1">
                  Complete{upload.chunksCreated ? ` - ${upload.chunksCreated} chunks` : ''}
                </p>
              )}
              {upload.status === 'error' && (
                <p className="text-xs text-red-600 dark:text-red-500 mt-1">
                  Error: {upload.errorMessage || 'File type not supported.'}
                </p>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default UploadStatus;

