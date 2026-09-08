'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import { MouseEvent } from 'react';
import styles from './ContentTree.module.scss';

export default function ContentTree() {
  const nodeContext = useNodeContext();

  function loadData(node: NodeDataType, event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault();
    event.stopPropagation();

    if (nodeContext.node && nodeContext.node.id === node.id) return;

    nodeContext.setNode(node);
  }

  return (
    <aside className={styles.tree}>
      <ul className={styles.rootList}>
        <ContentNode defaultExpanded hasHierarchy onClick={loadData} />
      </ul>
    </aside>
  );
}
