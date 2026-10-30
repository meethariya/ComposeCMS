import CustomizedTable from '@/components/Publish-Console/CustomizedTable';
import FilteringForm from '@/components/Publish-Console/FilteringForm';
import PublishJobDetail from '@/components/Publish-Console/PublishJobDetail';
import { PublishJobProvider } from '@/providers/PublishJobProvider';

import { Box, Container, Paper, Typography } from '@mui/material';
import { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'ComposeCMS | Publishing',
  description: 'Publishing queue for Opensource CMS tool for educational purpose.',
};

export default function Home() {
  return (
    <Container component="div" className="publishing">
      <Box sx={{ mb: '1.5rem' }}>
        <Box
          sx={{
            display: 'flex',
            flexDirection: 'row',
            gap: '12px',
            justifyContent: 'flex-start',
            alignItems: 'center',
          }}
        >
          <Typography variant="h1" sx={{ mb: '0.5rem' }}>
            Publish Jobs
          </Typography>
          <Typography variant="body2" color="textSecondary">
            248
          </Typography>
        </Box>
        <Typography variant="body2" color="textSecondary">
          Inspect publishing activity, track execution, and investigate errors.
        </Typography>
      </Box>
      <PublishJobProvider>
        <Paper
          elevation={0}
          sx={{
            width: '100%',
            border: '1px',
            borderStyle: 'solid',
            borderColor: 'divider',
            backgroundColor: 'paper',
          }}
          square={false}
          className="table-wrapper"
        >
          <FilteringForm />
          <CustomizedTable />
          <PublishJobDetail />
        </Paper>
      </PublishJobProvider>
    </Container>
  );
}
