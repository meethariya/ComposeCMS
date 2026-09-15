'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import { useContentTreeActions } from '@/hooks/useContentTreeActions';
import styles from './ContentTree.module.scss';
import { ConfirmNodeDeleteDialog, CreateNodeDialog, RenameNodeDialog } from './ContentTreeDialogs';
import { ContentTreeContextMenu, ContentTreeInsertMenu } from './ContentTreeMenu';

export default function ContentTree() {
  const {
    contextMenu,
    canPasteNode,
    deleteDialogOpen,
    renameDialogOpen,
    createNodeType,
    insertAnchorEl,
    copyLoading,
    moveLoading,
    createLoading,
    createItemLoading,
    createMediaLoading,
    loadData,
    handleContextMenu,
    handleClose,
    handleRefresh,
    handleCut,
    handleCopy,
    handlePaste,
    handleRename,
    handleDelete,
    openCreateDialog,
    handleCreateNode,
    handleCreateItem,
    handleCreateMedia,
    setDeleteDialogOpen,
    setRenameDialogOpen,
    setCreateNodeType,
    setInsertAnchorEl,
    refetchNodeQueries,
  } = useContentTreeActions();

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
      <ContentTreeContextMenu
        contextMenu={contextMenu}
        canPasteNode={canPasteNode}
        copyLoading={copyLoading}
        moveLoading={moveLoading}
        createLoading={createLoading}
        createItemLoading={createItemLoading}
        createMediaLoading={createMediaLoading}
        onClose={handleClose}
        onInsert={setInsertAnchorEl}
        onRename={handleRename}
        onRefresh={handleRefresh}
        onCut={handleCut}
        onCopy={handleCopy}
        onPaste={handlePaste}
        onDelete={handleDelete}
      />
      <ContentTreeInsertMenu
        anchorEl={insertAnchorEl}
        contextMenu={contextMenu}
        createLoading={createLoading}
        createItemLoading={createItemLoading}
        createMediaLoading={createMediaLoading}
        onClose={() => setInsertAnchorEl(null)}
        onCreate={openCreateDialog}
      />
      <CreateNodeDialog
        key={createNodeType ?? 'create-node-dialog'}
        nodeType={createNodeType}
        open={createNodeType !== null}
        loading={createLoading || createItemLoading || createMediaLoading}
        onClose={() => setCreateNodeType(null)}
        onSubmit={async (name, templateId, mediaUploaded) => {
          if (!createNodeType) return;

          let created = false;
          switch (createNodeType) {
            case 'ITEM':
              if (!templateId) break;
              created = await handleCreateItem(createNodeType, name, templateId);
              break;
            case 'MEDIA':
              if (!mediaUploaded) break;
              created = await handleCreateMedia(createNodeType, name, mediaUploaded);
              break;
            default:
              created = await handleCreateNode(createNodeType, name);
              break;
          }

          if (created) setCreateNodeType(null);
        }}
      />
      <ConfirmNodeDeleteDialog
        node={contextMenu?.node}
        open={deleteDialogOpen}
        setOpen={setDeleteDialogOpen}
        closeContextMenu={handleClose}
        refetchNodeQueries={refetchNodeQueries}
      />
      <RenameNodeDialog
        key={contextMenu?.node.id ?? 'rename-node-dialog'}
        node={contextMenu?.node}
        open={renameDialogOpen}
        setOpen={setRenameDialogOpen}
        closeContextMenu={handleClose}
        refetchNodeQueries={refetchNodeQueries}
      />
    </aside>
  );
}
