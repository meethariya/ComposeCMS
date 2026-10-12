import { cmsClient } from '@/lib/cmsClient';
import { ComposeCMSProvider } from '@composecms/sdk';
import { notFound } from 'next/navigation';
import Layout from '../layout';

type PageProps = {
  params: Promise<{
    path?: string[];
  }>;
};

export default async function Page({ params }: PageProps) {
  const { path } = await params;
  const urlPath = `/${path?.join('/') ?? ''}`;

  // Fetch the page data from Sitecore
  const page = await cmsClient.getPage(urlPath);

  // If the page is not found, return a 404
  if (!page || !page.presentation) {
    notFound();
  }

  return (
    <ComposeCMSProvider page={page.presentation}>
      <Layout placeholders={page.presentation.placeholders} />
    </ComposeCMSProvider>
  );
}

// This function gets called at build and export time to determine
// pages for SSG ("paths", as tokenized array).
export const generateStaticParams = async () => {
  return [];
};
