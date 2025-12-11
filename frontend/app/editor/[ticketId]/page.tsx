import Layout from '@/components/layout/Layout';
import DraftEditor from '@/components/editor/DraftEditor';

interface PageProps {
  params: {
    ticketId: string;
  };
}

export default function EditorPage({ params }: PageProps) {
  return (
    <Layout>
      <DraftEditor ticketId={params.ticketId} />
    </Layout>
  );
}

