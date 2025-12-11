'use client';

interface Citation {
  source: string;
  doc_id: string;
  content: string;
  relevance_score: number;
  section?: string;
  timestamp?: string;
}

interface RAGCitationsProps {
  citations: Citation[];
}

const RAGCitations = ({ citations }: RAGCitationsProps) => {
  if (!citations || citations.length === 0) return null;

  return (
    <div className="bg-card-light dark:bg-card-dark rounded-xl p-6 border border-border-light dark:border-border-dark shadow-subtle dark:shadow-subtle-dark">
      <h2 className="text-text-light-primary dark:text-text-dark-primary text-lg font-semibold leading-tight mb-5">
        Knowledge Base Citations
      </h2>
      <div className="flex flex-col gap-4">
        {citations.map((citation, index) => (
          <div
            key={index}
            className="p-4 rounded-lg bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark"
          >
            <h4 className="font-semibold text-text-light-primary dark:text-text-dark-primary text-sm">
              {citation.source}
            </h4>
            <p className="text-sm text-text-light-secondary dark:text-text-dark-secondary mt-1">
              {citation.content.substring(0, 150)}...
            </p>
            <a
              href="#"
              className="text-sm text-primary hover:underline mt-3 inline-block font-medium"
              onClick={(e) => {
                e.preventDefault();
                // TODO: Implement view full document
              }}
            >
              View full document
            </a>
          </div>
        ))}
      </div>
    </div>
  );
};

export default RAGCitations;

