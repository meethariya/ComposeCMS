import Grid from '@mui/material/Grid';
import type { Metadata } from 'next';

import { ComposeCMSFrame } from '@/components/page-editor/ComposeCMSFrame';
import { PageSelector } from '@/components/page-editor/PageSelector';
import { Ribbon } from '@/components/page-editor/Ribbon';
import PageEditorProvider from '@/providers/PageEditorProvider';
import Box from '@mui/material/Box';

export const metadata: Metadata = {
  title: 'ComposeCMS | Page Editor',
  description: 'Page editor for Opensource CMS tool for educational purpose.',
};

export default function Home() {
  return (
    <Box className="page-editor" sx={{ height: 'calc(100vh - var(--header-height, 60px))' }}>
      <PageEditorProvider>
        <Ribbon />
        <Grid container={true} sx={{ height: '100%' }}>
          <Grid size={{ xs: 12, md: 3, lg: 2 }}>
            <PageSelector />
          </Grid>
          <Grid size={{ xs: 12, md: 6, lg: 7 }}>
            <ComposeCMSFrame />
          </Grid>
          <Grid size={{ xs: 12, md: 3, lg: 3 }}>{/* Field editor /> */}</Grid>
        </Grid>
      </PageEditorProvider>
    </Box>
  );
}
