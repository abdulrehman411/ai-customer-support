'use client';

import { useState } from 'react';
import { exportReply } from '@/lib/api';

interface ReplyData {
  confidence?: number;
  reasoning?: string;
  intent?: string[];
  priority?: string;
  sentiment?: string;
}

interface AIAssistantPanelProps {
  replyData: ReplyData;
}

const AIAssistantPanel = ({ replyData }: AIAssistantPanelProps) => {
  const [selectedTone, setSelectedTone] = useState('friendly');
  const tones = [
    { name: 'Friendly', icon: 'emoji_emotions' },
    { name: 'Formal', icon: 'business_center' },
    { name: 'Concise', icon: 'compress' },
    { name: 'Empathetic', icon: 'volunteer_activism' },
  ];

  const handleExport = async (format: string) => {
    try {
      // In real app, get draft from parent component
      const draft = 'Sample draft text';
      const blob = await exportReply(draft, format, {
        intent: replyData?.intent?.join(', '),
        priority: replyData?.priority,
        sentiment: replyData?.sentiment,
        confidence: replyData?.confidence,
      });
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

  return (
    <div className="bg-white dark:bg-[#1C1F27] border border-gray-200 dark:border-[#3b4354] rounded-xl shadow-sm p-5">
      <div className="flex items-center gap-2 mb-4">
        <span className="material-symbols-outlined text-primary text-xl">auto_awesome</span>
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">AI Assistant</h3>
      </div>
      <div className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Adjust Tone
          </label>
          <div className="grid grid-cols-2 gap-2">
            {tones.map((tone) => (
              <button
                key={tone.name}
                onClick={() => setSelectedTone(tone.name.toLowerCase())}
                className={`flex items-center justify-center gap-1.5 px-3 py-1.5 text-sm font-medium rounded-lg border transition-all ${
                  selectedTone === tone.name.toLowerCase()
                    ? 'bg-primary/10 dark:bg-primary/20 text-primary border-primary/30 ring-2 ring-primary/20 font-semibold'
                    : 'bg-gray-100 dark:bg-[#282e39] text-gray-600 dark:text-gray-300 border-transparent hover:border-gray-300 dark:hover:border-gray-600 hover:bg-gray-200 dark:hover:bg-[#3a414e]'
                }`}
              >
                <span className="material-symbols-outlined text-base">{tone.icon}</span>
                {tone.name}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Confidence Score
          </label>
          <div className="flex items-center gap-3">
            <div className="relative w-full">
              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2"></div>
              <div
                className="absolute top-0 left-0 bg-success h-2 rounded-full"
                style={{ width: `${(replyData?.confidence || 0) * 100}%` }}
              />
            </div>
            <span className="text-base font-bold text-success">
              {((replyData?.confidence || 0) * 100).toFixed(0)}%
            </span>
          </div>
          <details className="mt-2 group">
            <summary className="text-xs text-gray-500 dark:text-gray-400 cursor-pointer hover:text-primary list-none flex items-center gap-1">
              Why this score?
              <span className="material-symbols-outlined text-sm transform group-open:rotate-180 transition-transform">
                expand_more
              </span>
            </summary>
            <ul className="text-xs text-gray-500 dark:text-gray-400 mt-2 space-y-1.5 pl-4 list-disc">
              {replyData?.reasoning?.split('; ').map((reason, idx) => (
                <li key={idx}>{reason}</li>
              ))}
            </ul>
          </details>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Actions
          </label>
          <div className="flex flex-col space-y-2">
            <button className="group flex w-full items-center justify-center gap-2 rounded-lg h-10 px-4 bg-[#262626] text-white text-sm font-bold border border-[#363636] hover:bg-[#333] transition-colors">
              <svg
                className="w-5 h-5 text-gray-300 group-hover:text-white transition-colors"
                fill="currentColor"
                role="img"
                viewBox="0 0 24 24"
                xmlns="http://www.w3.org/2000/svg"
              >
                <title>Slack</title>
                <path d="M5.042 15.165a2.528 2.528 0 0 1-2.52 2.523A2.528 2.528 0 0 1 0 15.165a2.527 2.527 0 0 1 2.522-2.52h2.52v2.52zM6.313 15.165a2.527 2.527 0 0 1 2.521-2.52h5.042a2.527 2.527 0 0 1 2.521 2.52v5.042a2.527 2.527 0 0 1-2.521 2.52H8.834a2.527 2.527 0 0 1-2.521-2.52v-5.042zM8.834 5.042a2.528 2.528 0 0 1 2.521-2.52A2.528 2.528 0 0 1 13.876 5.042a2.527 2.527 0 0 1-2.521 2.52H8.834v-2.52zM8.834 6.313a2.527 2.527 0 0 1-2.521 2.521V13.88a2.527 2.527 0 0 1-2.52 2.521H.001a2.527 2.527 0 0 1-2.52-2.521V8.834a2.527 2.527 0 0 1 2.52-2.521h5.042zM18.956 8.834a2.528 2.528 0 0 1 2.522-2.52A2.528 2.528 0 0 1 24 8.834a2.527 2.527 0 0 1-2.522 2.52h-2.522V8.834zM17.688 8.834a2.527 2.527 0 0 1-2.523 2.521v5.042a2.527 2.527 0 0 1-2.52 2.521h-5.043a2.527 2.527 0 0 1-2.52-2.521V15.165a2.527 2.527 0 0 1 2.52-2.52h5.043z"></path>
              </svg>
              <span className="truncate">Slack Handoff</span>
            </button>
            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => handleExport('markdown')}
                className="flex w-full items-center justify-center gap-2 rounded-lg h-10 px-4 bg-gray-100 dark:bg-[#282e39] text-gray-800 dark:text-white text-sm font-bold border border-transparent hover:border-gray-300 dark:hover:border-gray-600 hover:bg-gray-200 dark:hover:bg-[#3a414e] transition-all"
              >
                <span className="material-symbols-outlined text-base">download</span>
                <span className="truncate">Markdown</span>
              </button>
              <button
                onClick={() => handleExport('html')}
                className="flex w-full items-center justify-center gap-2 rounded-lg h-10 px-4 bg-gray-100 dark:bg-[#282e39] text-gray-800 dark:text-white text-sm font-bold border border-transparent hover:border-gray-300 dark:hover:border-gray-600 hover:bg-gray-200 dark:hover:bg-[#3a414e] transition-all"
              >
                <span className="material-symbols-outlined text-base">code</span>
                <span className="truncate">HTML</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIAssistantPanel;

