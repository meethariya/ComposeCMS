'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import styles from './ContentTree.module.scss';

export default function ContentTree() {
  return (
    <aside className={styles.tree}>
      <ul className={styles.rootList}>
        <ContentNode path={'/home'} defaultExpanded />
      </ul>
    </aside>
  );
}
