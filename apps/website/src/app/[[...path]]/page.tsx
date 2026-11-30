import Layout from '@/Layout';
import { cmsClient } from '@/lib/cmsClient';
import Providers from '@/Providers';
import type { Page } from '@composecms/sdk/types';
import { notFound } from 'next/navigation';

type PageProps = {
  params: Promise<{
    path?: string[];
  }>;
};

export default async function Page({ params }: PageProps) {
  const { path } = await params;
  const urlPath = `/${path?.join('/') ?? ''}`;

  // Fetch the page data from Sitecore
  let page: Page | undefined = undefined;
  try {
    page = await cmsClient.getPage(urlPath);
    console.log({ page });
  } catch (error) {
    console.error(error);
    notFound();
  }

  // If the page is not found, return a 404
  if (!page) notFound();

  return (
    <Providers page={page}>
      <Layout page={page} />
    </Providers>
  );
}

// This function gets called at build and export time to determine
// pages for SSG ("paths", as tokenized array).
export const generateStaticParams = async () => {
  return [];
};
