import Layout from '@/Layout';
import { cmsClient } from '@/lib/cmsClient';
import Providers from '@/Providers';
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
  let page = undefined;
  try {
    page = await cmsClient.getPage(urlPath);
  } catch (error) {
    console.error(error);
    notFound();
  }

  // If the page is not found, return a 404
  if (!page || !page.presentation) {
    notFound();
  }

  return (
    <Providers presentation={page.presentation}>
      <Layout placeholders={page.presentation.placeholders} />
    </Providers>
  );
}

// This function gets called at build and export time to determine
// pages for SSG ("paths", as tokenized array).
// export const generateStaticParams = async () => {
//   return [];
// };
