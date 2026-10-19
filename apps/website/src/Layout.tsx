import { renderingRegistry } from '@/composecms/renderingRegistry';
import { Placeholder } from '@composecms/sdk/components';
import { Presentation } from '@composecms/sdk/types';
import { JSX } from 'react';

type Props = {
  presentation: Presentation;
};

const Layout = ({ presentation }: Props): JSX.Element => {
  const placeholders = presentation.placeholders;

  const headerPlaceholder = placeholders.find((p) => p.key === 'headless-header');
  const mainPlaceholder = placeholders.find((p) => p.key === 'headless-main');
  const footerPlaceholder = placeholders.find((p) => p.key === 'headless-footer');

  return (
    <>
      {headerPlaceholder && (
        <header>
          <Placeholder
            phKey="headless-header"
            presentation={presentation}
            registry={renderingRegistry}
          />
        </header>
      )}
      {mainPlaceholder && (
        <main>
          <Placeholder
            phKey="headless-main"
            presentation={presentation}
            registry={renderingRegistry}
          />
        </main>
      )}
      {footerPlaceholder && (
        <footer>
          <Placeholder
            phKey="headless-footer"
            presentation={presentation}
            registry={renderingRegistry}
          />
        </footer>
      )}
    </>
  );
};

export default Layout;
