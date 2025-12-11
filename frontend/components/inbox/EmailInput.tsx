'use client';

import { useState, useRef } from 'react';

interface EmailInputProps {
  onAnalyze: (emailText: string) => void;
  isLoading: boolean;
}

const EmailInput = ({ onAnalyze, isLoading }: EmailInputProps) => {
  const [emailText, setEmailText] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && file.name.endsWith('.eml')) {
      const text = await file.text();
      setEmailText(text);
    } else {
      alert('Please upload a .eml file');
    }
  };

  const handleAnalyze = () => {
    if (emailText.trim()) {
      onAnalyze(emailText);
    }
  };

  return (
    <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark shadow-subtle dark:shadow-subtle-dark">
      <div className="p-4 sm:p-6">
        <label className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary" htmlFor="email-input">
          Email Content
        </label>
        <textarea
          id="email-input"
          aria-label="Email content input"
          className="w-full mt-2 h-40 bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark rounded-lg text-text-light-primary dark:text-text-dark-primary placeholder:text-text-light-secondary dark:placeholder:text-text-dark-secondary p-3 focus:outline-none focus:ring-2 focus:ring-primary/50 resize-none text-sm"
          placeholder="Paste the full email content here..."
          value={emailText}
          onChange={(e) => setEmailText(e.target.value)}
        />
      </div>
      <div className="px-4 sm:px-6 pb-4 flex flex-col sm:flex-row items-center gap-4">
        <button
          onClick={handleAnalyze}
          disabled={!emailText.trim() || isLoading}
          className="flex-1 sm:flex-none w-full sm:w-auto flex min-w-[84px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-5 bg-primary text-white text-sm font-bold leading-normal tracking-wide hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span className="truncate">{isLoading ? 'Analyzing...' : 'Analyze Email'}</span>
        </button>
        <div className="flex items-center gap-3 text-text-light-secondary dark:text-text-dark-secondary">
          <div className="h-px w-6 bg-border-light dark:bg-border-dark"></div>
          <span className="text-sm">Or</span>
          <div className="h-px w-6 bg-border-light dark:bg-border-dark"></div>
        </div>
        <input
          type="file"
          ref={fileInputRef}
          accept=".eml"
          onChange={handleFileUpload}
          className="hidden"
        />
        <button
          onClick={() => fileInputRef.current?.click()}
          className="flex min-w-[84px] w-full sm:w-auto cursor-pointer items-center justify-center gap-2 overflow-hidden rounded-lg h-10 px-4 bg-gray-100 dark:bg-gray-800/50 text-text-light-primary dark:text-text-dark-primary text-sm font-medium leading-normal hover:bg-gray-200 dark:hover:bg-gray-800 transition-colors border border-border-light dark:border-border-dark"
        >
          <span className="material-symbols-outlined text-base">upload_file</span>
          <span className="truncate">Upload .eml File</span>
        </button>
      </div>
    </div>
  );
};

export default EmailInput;

