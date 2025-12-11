import Sidebar from './Sidebar';

const Layout = ({ children }: { children: React.ReactNode }) => {
  return (
    <div className="relative flex min-h-screen w-full">
      <Sidebar />
      <main className="flex-1 p-6 lg:p-8 overflow-y-auto bg-background-light dark:bg-background-dark">
        {children}
      </main>
    </div>
  );
};

export default Layout;

