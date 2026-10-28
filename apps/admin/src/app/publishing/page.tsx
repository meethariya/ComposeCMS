import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'ComposeCMS | Publishing',
  description: 'Publishing queue for Opensource CMS tool for educational purpose.',
};

export default function Home() {
  return <div className="publishing"></div>;
}
