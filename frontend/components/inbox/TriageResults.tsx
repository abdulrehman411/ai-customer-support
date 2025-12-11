'use client';

interface TriageData {
  intent?: string[];
  priority?: string;
  sentiment?: string;
  summary?: string;
  confidence?: number;
}

interface TriageResultsProps {
  triageData: TriageData | null;
}

const TriageResults = ({ triageData }: TriageResultsProps) => {
  if (!triageData) return null;

  const getPriorityColor = (priority?: string) => {
    const colors: Record<string, string> = {
      Low: 'bg-green-100 dark:bg-green-900/50 text-green-800 dark:text-green-300',
      Medium: 'bg-yellow-100 dark:bg-yellow-900/50 text-yellow-800 dark:text-yellow-300',
      High: 'bg-red-100 dark:bg-red-900/50 text-red-800 dark:text-red-300',
      Critical: 'bg-red-100 dark:bg-red-900/50 text-red-800 dark:text-red-300',
    };
    return colors[priority || 'Medium'] || colors.Medium;
  };

  const getIntentColor = (index: number) => {
    const colors = [
      'bg-blue-100 dark:bg-blue-900/50 text-blue-800 dark:text-blue-300',
      'bg-yellow-100 dark:bg-yellow-900/50 text-yellow-800 dark:text-yellow-300',
      'bg-purple-100 dark:bg-purple-900/50 text-purple-800 dark:text-purple-300',
    ];
    return colors[index % colors.length];
  };

  return (
    <div className="bg-card-light dark:bg-card-dark rounded-xl p-6 border border-border-light dark:border-border-dark shadow-subtle dark:shadow-subtle-dark">
      <h2 className="text-text-light-primary dark:text-text-dark-primary text-lg font-semibold leading-tight mb-5">
        AI Analysis
      </h2>
      <div className="flex flex-col gap-5">
        {triageData.summary && (
          <div>
            <h3 className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary mb-2">
              Summary
            </h3>
            <p className="text-sm text-text-light-primary dark:text-text-dark-primary/90">
              {triageData.summary}
            </p>
          </div>
        )}
        <div>
          <h3 className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary mb-2">
            Intent
          </h3>
          <div className="flex flex-wrap gap-2">
            {triageData.intent?.map((intent, index) => (
              <span
                key={index}
                className={`inline-flex items-center rounded-full px-3 py-1 text-sm font-medium ${getIntentColor(index)}`}
              >
                {intent}
              </span>
            ))}
          </div>
        </div>
        <div>
          <h3 className="text-sm font-medium text-text-light-secondary dark:text-text-dark-secondary mb-2">
            Priority
          </h3>
          <span
            className={`inline-flex items-center rounded-full px-3 py-1 text-sm font-medium ${getPriorityColor(triageData.priority)}`}
          >
            {triageData.priority}
          </span>
        </div>
      </div>
    </div>
  );
};

export default TriageResults;

