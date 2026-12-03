'use client';

import { PageNode } from '@/atoms/PageNode/PageNode';
import { NodeDataType } from '@/contexts/nodeContext';
import { usePageEditorContext } from '@/contexts/pageEditorContext';
export function PageSelector() {
  const { site, setCurrentPage } = usePageEditorContext();

  function onPageClick(page: NodeDataType) {
    if (!site) return;
    const cleanPath = page.path.split(site.node.path + '/home/home')[1];
    setCurrentPage(cleanPath.length ? cleanPath : '/');
  }

  if (!site) return <></>;

  return (
    <aside>
      <ul>
        <PageNode
          path={site.rootNode?.path || site.node.path + '/home'}
          defaultExpanded
          hasHierarchy
          onClick={onPageClick}
          onContextClick={() => {}}
        />
      </ul>
    </aside>
  );
}
