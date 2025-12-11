'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const Sidebar = () => {
  const pathname = usePathname();

  const menuItems = [
    { path: '/', icon: 'inbox', label: 'Inbox' },
    { path: '/ingestion', icon: 'upload_file', label: 'Data Sources' },
    { path: '/knowledge-base', icon: 'book', label: 'Knowledge Base' },
    { path: '/analytics', icon: 'bar_chart', label: 'Analytics' },
    { path: '/settings', icon: 'settings', label: 'Settings' },
    { path: '/profile', icon: 'account_circle', label: 'Profile' },
  ];

  return (
    <aside className="flex flex-col w-64 bg-[#111318] p-4 border-r border-gray-800 shrink-0">
      <div className="flex flex-col gap-4">
        <div className="flex items-center gap-3 p-2">
          <div className="bg-primary rounded-full size-10 flex items-center justify-center">
            <span className="material-symbols-outlined text-white text-2xl">support_agent</span>
          </div>
          <div className="flex flex-col">
            <h1 className="text-white text-base font-medium leading-normal">AI Support</h1>
            <p className="text-[#9da6b9] text-sm font-normal leading-normal">Customer Triage</p>
          </div>
        </div>
        <div className="flex flex-col gap-1 mt-4">
          {menuItems.map((item) => {
            const isActive = pathname === item.path;
            return (
              <Link
                key={item.path}
                href={item.path}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                  isActive
                    ? 'bg-[#282e39] text-white'
                    : 'hover:bg-[#282e39] text-gray-400 hover:text-white'
                }`}
              >
                <span className="material-symbols-outlined text-2xl">{item.icon}</span>
                <p className="text-sm font-medium leading-normal">{item.label}</p>
              </Link>
            );
          })}
        </div>
      </div>
      <div className="mt-auto">
        <Link
          href="/"
          className="flex w-full cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors"
        >
          <span className="truncate">New Ticket</span>
        </Link>
      </div>
    </aside>
  );
};

export default Sidebar;

