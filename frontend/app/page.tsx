'use client';

import { useState } from 'react';
import Layout from '@/components/layout/Layout';
import EmailInput from '@/components/inbox/EmailInput';
import TriageResults from '@/components/inbox/TriageResults';
import RAGCitations from '@/components/inbox/RAGCitations';
import ReplyEditor from '@/components/inbox/ReplyEditor';
import { triageEmail, generateReply } from '@/lib/api';

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [triageData, setTriageData] = useState<any>(null);
  const [citations, setCitations] = useState<any[]>([]);
  const [replyData, setReplyData] = useState<any>(null);
  const [selectedTone, setSelectedTone] = useState('friendly');
  const [emailText, setEmailText] = useState('');

  const handleAnalyze = async (emailText: string) => {
    setIsLoading(true);
    setEmailText(emailText);
    try {
      // Step 1: Triage
      const triage = await triageEmail(emailText);
      setTriageData(triage);

      // Step 2: Generate reply (which includes RAG retrieval)
      const reply = await generateReply(emailText, selectedTone);
      setReplyData(reply);
      setCitations(reply.citations || []);
    } catch (error) {
      console.error('Analysis failed:', error);
      alert('Failed to analyze email. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleToneChange = async (tone: string) => {
    setSelectedTone(tone);
    if (emailText) {
      const reply = await generateReply(emailText, tone);
      setReplyData(reply);
    }
  };

  return (
    <Layout>
      <div className="w-full max-w-7xl mx-auto flex flex-col gap-8">
        <div className="flex flex-wrap justify-between gap-3">
          <div className="flex flex-col gap-1">
            <h1 className="text-text-light-primary dark:text-text-dark-primary text-3xl font-bold tracking-tight">
              AI Triage
            </h1>
            <p className="text-text-light-secondary dark:text-text-dark-secondary text-base font-normal leading-normal">
              Paste an email to generate a summary, find resources, and draft a reply.
            </p>
          </div>
        </div>

        <EmailInput onAnalyze={handleAnalyze} isLoading={isLoading} />

        {(triageData || replyData) && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-1 flex flex-col gap-6">
              {triageData && <TriageResults triageData={triageData} />}
              {citations.length > 0 && <RAGCitations citations={citations} />}
            </div>
            <div className="lg:col-span-2 flex flex-col gap-6">
              {replyData && (
                <ReplyEditor
                  replyData={replyData}
                  onToneChange={handleToneChange}
                  originalEmailText={emailText}
                />
              )}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
