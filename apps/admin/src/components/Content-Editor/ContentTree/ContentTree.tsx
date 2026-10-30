'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import PublishDialog from '@/atoms/Publish/PublishDialog';
import { useContentTreeContext } from '@/contexts/contentTreeContext';
import { ContentTreeProvider } from '@/providers/ContentTreeProvider';
import styles from './ContentTree.module.scss';
import { ConfirmNodeDeleteDialog, CreateNodeDialog, RenameNodeDialog } from './ContentTreeDialogs';
import { ContentTreeContextMenu, ContentTreeInsertMenu } from './ContentTreeMenu';

export default function ContentTree() {
  return (
    <ContentTreeProvider>
      <ContentTreeView />
    </ContentTreeProvider>
  );
}

function ContentTreeView() {
  const {
    loadData,
    handleContextMenu,
    createNodeType,
    publishDialogOpen,
    setPublishDialogOpen,
    contextMenu,
  } = useContentTreeContext();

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
      <CreateNodeDialog key={createNodeType ?? 'create-node-dialog'} />
      <ConfirmNodeDeleteDialog />
      <RenameNodeDialog />
      <PublishDialog
        open={publishDialogOpen}
        setOpen={setPublishDialogOpen}
        isFolder={contextMenu?.node.nodeType === 'FOLDER'}
        nodeId={contextMenu?.node.id}
      />
    </aside>
  );
}
