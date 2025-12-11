import Layout from '@/components/layout/Layout';

export default function ProfilePage() {
  return (
    <Layout>
      <div className="w-full max-w-7xl mx-auto flex flex-col gap-8">
        <div className="flex flex-wrap justify-between gap-3">
          <div className="flex flex-col gap-1">
            <h1 className="text-text-light-primary dark:text-text-dark-primary text-3xl font-bold tracking-tight">
              Profile
            </h1>
            <p className="text-text-light-secondary dark:text-text-dark-secondary text-base font-normal leading-normal">
              Manage your profile and account settings.
            </p>
          </div>
        </div>

        <div className="bg-card-light dark:bg-card-dark rounded-xl border border-border-light dark:border-border-dark p-6">
          <p className="text-text-light-secondary dark:text-text-dark-secondary">
            Profile management coming soon...
          </p>
        </div>
      </div>
    </Layout>
  );
}

