import { PresentationPlaceholder } from '@composecms/sdk/types';
import { JSX } from 'react';

type Props = {
  placeholders: PresentationPlaceholder[];
};

const Layout = ({ placeholders }: Props): JSX.Element => {
  const headerPlaceholder = placeholders.find((p) => p.key === 'headless-header');
  const mainPlaceholder = placeholders.find((p) => p.key === 'headless-main');
  const footerPlaceholder = placeholders.find((p) => p.key === 'headless-footer');

  return (
    <>
      {headerPlaceholder && <header></header>}
      {mainPlaceholder && <main></main>}
      {footerPlaceholder && <footer></footer>}
    </>
  );
};

export default Layout;
