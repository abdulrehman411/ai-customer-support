'use client';

interface DraftTextareaProps {
  draft: string;
  onDraftChange: (draft: string) => void;
}

const DraftTextarea = ({ draft, onDraftChange }: DraftTextareaProps) => {
  return (
    <div className="bg-white dark:bg-[#1C1F27] border border-gray-200 dark:border-[#3b4354] rounded-xl shadow-sm">
      <div className="p-4 border-b border-gray-200 dark:border-[#3b4354] flex justify-between items-center">
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>
            edit_note
          </span>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Draft Reply</h2>
        </div>
        <div className="flex items-center gap-2 text-gray-500 dark:text-gray-400">
          <p className="text-sm">Feedback:</p>
          <button className="p-1 rounded-md hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors">
            <span className="material-symbols-outlined text-lg">thumb_up</span>
          </button>
          <button className="p-1 rounded-md hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors">
            <span className="material-symbols-outlined text-lg">thumb_down</span>
          </button>
        </div>
      </div>
      <div className="p-6">
        <div className="prose prose-sm max-w-none dark:prose-invert prose-p:text-gray-600 dark:prose-p:text-gray-300 prose-headings:text-gray-800 dark:prose-headings:text-gray-100">
          <textarea
            className="w-full min-h-[300px] bg-transparent text-gray-800 dark:text-gray-200 focus:outline-none resize-none prose prose-sm max-w-none"
            value={draft}
            onChange={(e) => onDraftChange(e.target.value)}
            style={{ whiteSpace: 'pre-wrap' }}
          />
        </div>
      </div>
      <div className="p-4 bg-gray-50 dark:bg-black/20 border-t border-gray-200 dark:border-[#3b4354] rounded-b-xl flex justify-between items-center flex-wrap gap-4">
        <div className="flex items-center gap-4">
          <button className="flex items-center gap-2 text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary dark:hover:text-primary transition-colors">
            <span className="material-symbols-outlined text-lg">undo</span>
            <span>Undo</span>
          </button>
          <button className="flex items-center gap-2 text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary dark:hover:text-primary transition-colors">
            <span className="material-symbols-outlined text-lg">redo</span>
            <span>Redo</span>
          </button>
        </div>
        <div className="flex items-center gap-2">
          <button className="flex min-w-[84px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-gray-200 dark:bg-[#282e39] text-gray-800 dark:text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-gray-300 dark:hover:bg-[#3a414e] transition-colors">
            <span className="truncate">Save Draft</span>
          </button>
          <button className="flex min-w-[84px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors gap-2">
            <span className="material-symbols-outlined text-base">send</span>
            <span className="truncate">Send Reply</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default DraftTextarea;

