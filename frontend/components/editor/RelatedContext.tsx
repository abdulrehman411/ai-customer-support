'use client';

interface RelatedContextProps {
  ticketId: string;
}

const RelatedContext = ({ ticketId }: RelatedContextProps) => {
  // Mock conversation history - in real app, fetch from API
  const conversation = [
    {
      author: 'Jane Doe',
      timestamp: '2 hours ago',
      message: "Hi, I was looking at my last invoice and I think there's a mistake. I was charged for the Pro plan twice. Can you please look into this?",
      type: 'customer',
    },
    {
      author: 'System Note',
      timestamp: '1 hour ago',
      message: 'AI detected potential billing error. Cross-referenced with subscription service. Confirmed double-charge event.',
      type: 'system',
    },
  ];

  return (
    <div className="bg-white dark:bg-[#1C1F27] border border-gray-200 dark:border-[#3b4354] rounded-xl shadow-sm p-5">
      <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Related Context</h3>
      <div className="space-y-4 max-h-64 overflow-y-auto pr-2">
        {conversation.map((msg, idx) => (
          <div
            key={idx}
            className={`text-sm p-3 rounded-lg border ${
              msg.type === 'system'
                ? 'bg-primary/10 border-primary/20'
                : 'bg-background-light dark:bg-background-dark border-gray-200 dark:border-[#3b4354]'
            }`}
          >
            <p
              className={`font-semibold ${
                msg.type === 'system' ? 'text-primary' : 'text-gray-800 dark:text-gray-200'
              }`}
            >
              {msg.author} <span className="text-gray-400 font-normal">- {msg.timestamp}</span>
            </p>
            <p
              className={`mt-1 ${
                msg.type === 'system'
                  ? 'text-gray-600 dark:text-gray-300'
                  : 'text-gray-600 dark:text-gray-400'
              }`}
            >
              {msg.message}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default RelatedContext;

