import Grid from '@mui/material/Grid';
import type { Metadata } from 'next';

import ContentTree from '@/components/Content-Editor/ContentTree/ContentTree';
import Editor from '@/components/Content-Editor/Editor/Editor';
import MetadataSection from '@/components/Content-Editor/Metadata/Metadata';
import NodeProvider from '@/providers/NodeProvider';

export const metadata: Metadata = {
  title: 'ComposeCMS | Content Editor',
  description: 'Content editor for Opensource CMS tool for educational purpose.',
};

export default function Home() {
  return (
    <div className="content-editor">
      <Grid container>
        <NodeProvider>
          <Grid size={{ xs: 12, md: 3, lg: 2 }}>
            <ContentTree />
          </Grid>
          <Grid size={{ xs: 12, md: 6, lg: 7 }}>
            <Editor />
          </Grid>
          <Grid size={{ xs: 12, md: 3, lg: 3 }}>
            <MetadataSection />
          </Grid>
        </NodeProvider>
      </Grid>
    </div>
  );
}
