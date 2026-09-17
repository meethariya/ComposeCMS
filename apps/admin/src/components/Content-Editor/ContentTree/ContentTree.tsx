'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import styles from './ContentTree.module.scss';
import { ConfirmNodeDeleteDialog, CreateNodeDialog, RenameNodeDialog } from './ContentTreeDialogs';
import { ContentTreeContextMenu, ContentTreeInsertMenu } from './ContentTreeMenu';
import { ContentTreeProvider, useContentTreeContext } from './contentTreeContext';

export default function ContentTree() {
  return (
    <ContentTreeProvider>
      <ContentTreeView />
    </ContentTreeProvider>
  );
}

function ContentTreeView() {
  const { loadData, handleContextMenu } = useContentTreeContext();

  return (
    <aside className={styles.tree}>
      <ul className={styles.rootList}>
        <ContentNode
          defaultExpanded
          hasHierarchy
          onClick={loadData}
          onContextClick={handleContextMenu}
        />
      </ul>
      <ContentTreeContextMenu />
      <ContentTreeInsertMenu />
      <CreateNodeDialog />
      <ConfirmNodeDeleteDialog />
      <RenameNodeDialog />
    </aside>
  );
}
