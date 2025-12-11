'use client';

import { useState } from 'react';
import Link from 'next/link';
import DraftTextarea from './DraftTextarea';
import AIAssistantPanel from './AIAssistantPanel';
import RelatedContext from './RelatedContext';

interface DraftEditorProps {
  ticketId: string;
}

const DraftEditor = ({ ticketId }: DraftEditorProps) => {
  const [draft, setDraft] = useState(
    `Hello Jane,

Thank you for reaching out to us about the billing issue on your account. I've reviewed your recent invoice and can see the discrepancy you mentioned.

It appears there was an error in our system that applied an incorrect charge. I have now corrected this for you and issued a credit of $25.50 to your account. This will be reflected on your next invoice.

We apologize for any inconvenience this may have caused. Please let me know if you have any other questions or if there's anything else I can assist you with.

Best regards,
Alex Green
Support Team`
  );

  // Mock data - in real app, fetch from API
  const replyData = {
    confidence: 0.92,
    reasoning: 'Matched keywords from knowledge base article #1138. Similar to previous high-rated ticket #72401.',
    intent: ['Billing Problem'],
    priority: 'High',
    sentiment: 'Negative',
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex flex-wrap gap-2 mb-6">
        <Link href="/" className="text-[#9da6b9] text-sm font-medium leading-normal hover:text-primary">
          Inbox
        </Link>
        <span className="text-[#9da6b9] text-sm font-medium leading-normal">/</span>
        <Link
          href={`/editor/${ticketId}`}
          className="text-[#9da6b9] text-sm font-medium leading-normal hover:text-primary"
        >
          Ticket #{ticketId}
        </Link>
        <span className="text-[#9da6b9] text-sm font-medium leading-normal">/</span>
        <span className="text-gray-800 dark:text-white text-sm font-medium leading-normal">
          Edit Draft
        </span>
      </div>

      <div className="flex flex-wrap justify-between gap-3 mb-8">
        <div className="flex flex-col gap-2">
          <h1 className="text-gray-900 dark:text-white text-3xl font-bold tracking-tight">
            Editing Reply for Ticket #{ticketId} - 'Issue with Billing'
          </h1>
          <p className="text-gray-500 dark:text-[#9da6b9] text-base font-normal leading-normal">
            Review and edit the AI-generated response before sending.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 flex flex-col gap-6">
          <DraftTextarea draft={draft} onDraftChange={setDraft} />
          <div className="flex flex-1 gap-3 flex-wrap justify-start">
            <button className="flex min-w-[84px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors gap-2">
              <span className="material-symbols-outlined text-base">send</span>
              <span className="truncate">Send Reply</span>
            </button>
            <button className="flex min-w-[84px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-gray-200 dark:bg-[#282e39] text-gray-800 dark:text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-gray-300 dark:hover:bg-[#3a414e] transition-colors">
              <span className="truncate">Save Draft</span>
            </button>
          </div>
        </div>

        <div className="lg:col-span-1 flex flex-col gap-6">
          <AIAssistantPanel replyData={replyData} />
          <RelatedContext ticketId={ticketId} />
        </div>
      </div>
    </div>
  );
};

export default DraftEditor;

