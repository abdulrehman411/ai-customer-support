'use client';

import { useState, useEffect } from 'react';
import { exportReply, sendEmail } from '@/lib/api';

interface ReplyData {
  draft?: string;
  confidence?: number;
  reasoning?: string;
  intent?: string[];
  priority?: string;
  sentiment?: string;
  citations?: any[];
}

interface ReplyEditorProps {
  replyData: ReplyData | null;
  onToneChange?: (tone: string) => void;
  originalEmailText?: string;
}

const ReplyEditor = ({ replyData, onToneChange, originalEmailText }: ReplyEditorProps) => {
  const [selectedTone, setSelectedTone] = useState('friendly');
  const [draft, setDraft] = useState(replyData?.draft || '');
  const [recipientEmail, setRecipientEmail] = useState('');
  const [emailSubject, setEmailSubject] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [sendStatus, setSendStatus] = useState<{ type: 'success' | 'error' | null; message: string }>({ type: null, message: '' });

  // Update draft when replyData changes
  useEffect(() => {
    if (replyData?.draft) {
      setDraft(replyData.draft);
    }
  }, [replyData]);

  // Extract recipient email from original email text
  useEffect(() => {
    if (originalEmailText && !recipientEmail) {
      // Try to extract email from "From:" or "Reply-To:" headers
      const fromMatch = originalEmailText.match(/From:\s*([^\r\n]+)/i);
      const replyToMatch = originalEmailText.match(/Reply-To:\s*([^\r\n]+)/i);
      
      if (replyToMatch) {
        const emailMatch = replyToMatch[1].match(/[\w\.-]+@[\w\.-]+\.\w+/);
        if (emailMatch) {
          setRecipientEmail(emailMatch[0]);
        }
      } else if (fromMatch) {
        const emailMatch = fromMatch[1].match(/[\w\.-]+@[\w\.-]+\.\w+/);
        if (emailMatch) {
          setRecipientEmail(emailMatch[0]);
        }
      }
    }
  }, [originalEmailText, recipientEmail]);

  // Extract subject from original email text
  useEffect(() => {
    if (originalEmailText && !emailSubject) {
      const subjectMatch = originalEmailText.match(/Subject:\s*([^\r\n]+)/i);
      if (subjectMatch) {
        // Add "Re: " prefix if not already present
        const subject = subjectMatch[1].trim();
        setEmailSubject(subject.startsWith('Re:') ? subject : `Re: ${subject}`);
      }
    }
  }, [originalEmailText, emailSubject]);

  const tones = ['Friendly', 'Formal', 'Concise'];

  const handleToneChange = (tone: string) => {
    const toneLower = tone.toLowerCase();
    setSelectedTone(toneLower);
    if (onToneChange) {
      onToneChange(toneLower);
    }
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(draft);
    // TODO: Show toast notification
  };

  const handleExport = async (format: string) => {
    try {
      const blob = await exportReply(
        draft,
        format,
        {
          intent: replyData?.intent?.join(', '),
          priority: replyData?.priority,
          sentiment: replyData?.sentiment,
          confidence: replyData?.confidence,
        }
      );
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `reply.${format === 'json' ? 'json' : format === 'html' ? 'html' : 'md'}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Export failed:', error);
    }
  };

  const handleSendEmail = async () => {
    if (!recipientEmail.trim()) {
      setSendStatus({ type: 'error', message: 'Please enter a recipient email address' });
      return;
    }
    if (!emailSubject.trim()) {
      setSendStatus({ type: 'error', message: 'Please enter an email subject' });
      return;
    }
    if (!draft.trim()) {
      setSendStatus({ type: 'error', message: 'Please enter a message to send' });
      return;
    }

    setIsSending(true);
    setSendStatus({ type: null, message: '' });

    try {
      const result = await sendEmail(recipientEmail, emailSubject, draft);
      if (result.success) {
        setSendStatus({ type: 'success', message: result.message || 'Email sent successfully!' });
        // Clear status after 3 seconds
        setTimeout(() => {
          setSendStatus({ type: null, message: '' });
        }, 3000);
      } else {
        setSendStatus({ type: 'error', message: result.message || 'Failed to send email' });
      }
    } catch (error: any) {
      console.error('Send email failed:', error);
      setSendStatus({
        type: 'error',
        message: error.response?.data?.detail || error.message || 'Failed to send email. Please check your SMTP configuration.'
      });
    } finally {
      setIsSending(false);
    }
  };

  if (!replyData) return null;

  return (
    <div className="bg-card-light dark:bg-card-dark rounded-xl p-6 border border-border-light dark:border-border-dark h-full flex flex-col shadow-subtle dark:shadow-subtle-dark">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4 mb-5">
        <h2 className="text-text-light-primary dark:text-text-dark-primary text-lg font-semibold leading-tight">
          Draft Reply
        </h2>
        <div className="flex items-center gap-2 p-1.5 border border-border-light dark:border-border-dark rounded-lg">
          <div className="flex items-center gap-1.5">
            <span className="font-bold text-sm text-green-600 dark:text-green-400">
              {((replyData.confidence || 0) * 100).toFixed(0)}%
            </span>
            <span className="text-sm text-text-light-secondary dark:text-text-dark-secondary">
              Confidence
            </span>
          </div>
          <div className="relative group">
            <span className="material-symbols-outlined text-text-light-secondary dark:text-text-dark-secondary text-base cursor-pointer">
              info
            </span>
            <div className="absolute bottom-full mb-2 w-48 p-2 text-xs text-white bg-gray-900 rounded-md opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none left-1/2 -translate-x-1/2">
              {replyData.reasoning || 'High confidence due to clear keyword match in knowledge base.'}
            </div>
          </div>
        </div>
      </div>
      <div className="flex flex-col gap-4 mb-4">
        <div className="flex items-center gap-3">
          <label className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary shrink-0">
            Tone:
          </label>
          <div className="flex items-center gap-1 bg-gray-100 dark:bg-gray-900/70 p-1 rounded-lg">
            {tones.map((tone) => (
              <button
                key={tone}
                onClick={() => handleToneChange(tone)}
                className={`px-3 py-1 text-sm font-medium rounded-md transition-colors ${
                  selectedTone === tone.toLowerCase()
                    ? 'text-text-light-primary dark:text-text-dark-primary bg-white dark:bg-gray-700 shadow-sm'
                    : 'text-text-light-secondary dark:text-text-dark-secondary hover:text-text-light-primary dark:hover:text-text-dark-primary'
                }`}
              >
                {tone}
              </button>
            ))}
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary block mb-1">
              To:
            </label>
            <input
              type="email"
              value={recipientEmail}
              onChange={(e) => setRecipientEmail(e.target.value)}
              placeholder="recipient@example.com"
              className="w-full px-3 py-2 bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark rounded-lg text-text-light-primary dark:text-text-dark-primary text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
            />
          </div>
          <div>
            <label className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary block mb-1">
              Subject:
            </label>
            <input
              type="text"
              value={emailSubject}
              onChange={(e) => setEmailSubject(e.target.value)}
              placeholder="Email subject"
              className="w-full px-3 py-2 bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark rounded-lg text-text-light-primary dark:text-text-dark-primary text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
            />
          </div>
        </div>
        {sendStatus.type && (
          <div className={`p-3 rounded-lg text-sm ${
            sendStatus.type === 'success'
              ? 'bg-green-50 dark:bg-green-900/20 text-green-700 dark:text-green-400 border border-green-200 dark:border-green-800'
              : 'bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-400 border border-red-200 dark:border-red-800'
          }`}>
            {sendStatus.message}
          </div>
        )}
      </div>
      <div className="flex-grow p-4 bg-background-light dark:bg-background-dark rounded-lg border border-border-light dark:border-border-dark min-h-[300px]">
        <textarea
          className="w-full h-full bg-transparent text-text-light-primary dark:text-text-dark-primary/90 text-sm leading-relaxed resize-none focus:outline-none"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
        />
      </div>
      <div className="flex flex-col sm:flex-row gap-3 mt-6">
        <button
          onClick={handleCopy}
          className="flex-1 flex min-w-[84px] cursor-pointer items-center justify-center gap-2 overflow-hidden rounded-lg h-10 px-4 bg-gray-100 dark:bg-gray-800/50 text-text-light-primary dark:text-text-dark-primary text-sm font-medium leading-normal hover:bg-gray-200 dark:hover:bg-gray-800 transition-colors border border-border-light dark:border-border-dark"
        >
          <span className="material-symbols-outlined text-lg">content_copy</span>
          <span className="truncate">Copy to Clipboard</span>
        </button>
        <button
          onClick={handleSendEmail}
          disabled={isSending || !recipientEmail.trim() || !emailSubject.trim() || !draft.trim()}
          className="flex-1 flex min-w-[84px] cursor-pointer items-center justify-center gap-2 overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-wide hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span className="material-symbols-outlined text-lg">{isSending ? 'hourglass_empty' : 'send'}</span>
          <span className="truncate">{isSending ? 'Sending...' : 'Send Reply'}</span>
        </button>
      </div>
    </div>
  );
};

export default ReplyEditor;

