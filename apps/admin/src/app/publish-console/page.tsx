import CustomizedTable from '@/components/Publish-Console/CustomizedTable';
import FilteringForm from '@/components/Publish-Console/FilteringForm';
import PublishConsoleHeader from '@/components/Publish-Console/PublishConsoleHeader';
import PublishJobDetail from '@/components/Publish-Console/PublishJobDetail';
import { PublishJobProvider } from '@/providers/PublishJobProvider';

import { Box, Container, Paper } from '@mui/material';
import { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'ComposeCMS | Publishing',
  description: 'Publishing queue for Opensource CMS tool for educational purpose.',
};

export default function Home() {
  return (
    <PublishJobProvider>
      <Container component="div" className="publishing">
        <PublishConsoleHeader />
        <Box
          sx={{
            display: 'flex',
            width: '100%',
            gap: '0',
            overflow: 'hidden',
          }}
        >
          <Paper
            elevation={0}
            sx={{
              border: '1px',
              borderStyle: 'solid',
              borderColor: 'divider',
              backgroundColor: 'paper',
              flex: 1,
              minWidth: 0,
              transition: 'flex 0.3s ease-in-out',
            }}
            square={false}
            className="table-wrapper"
          >
            <FilteringForm />
            <CustomizedTable />
          </Paper>
          <PublishJobDetail />
        </Box>
      </Container>
    </PublishJobProvider>
  );
}
