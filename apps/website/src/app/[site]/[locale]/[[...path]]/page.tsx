import Layout from '@/Layout';
import { cmsClient } from '@/lib/cmsClient';
import Providers from '@/Providers';
import type { Page } from '@composecms/sdk/types';
import { notFound } from 'next/navigation';

type PageProps = {
  params: Promise<{
    site: string;
    locale: string;
    path?: string[];
    [key: string]: string | string[] | undefined;
  }>;
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>;
};

export default async function Page({ params, searchParams }: PageProps) {
  const [{ path, site }, query] = await Promise.all([params, searchParams]);
  const urlPath = `/${path?.join('/') ?? ''}`;
  const isEditorMode = query.composecmsEditor === 'true';

  // Fetch the page data from Sitecore
  let page: Page | undefined = undefined;
  try {
    page = await cmsClient.getPage(urlPath, isEditorMode, site);
  } catch (error) {
    console.warn(error);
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
