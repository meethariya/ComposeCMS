import Header from '@/components/Header/Header';
import { inter } from '@/fonts/inter';
import type { Metadata } from 'next';

import Providers from './providers';

import '@/assets/scss/global.scss';

export const metadata: Metadata = {
  title: 'ComposeCMS',
  description: 'Opensource CMS tool for educational purpose.',
};

export default function RootLayout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="en" className={`${inter.variable}`}>
      <body>
        <Providers>
          <Header />
          <main>{children}</main>
          <footer></footer>
        </Providers>
      </body>
    </html>
  );
}
