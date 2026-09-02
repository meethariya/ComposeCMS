'use client';

import { useNodeContext } from '@/contexts/nodeContext';
import { GetTemplateByNodeIdDocument } from '@/graphql/queries/templates.generated';
import { useQuery } from '@apollo/client/react';
import DatasetIcon from '@mui/icons-material/Dataset';
import SettingsSuggestIcon from '@mui/icons-material/SettingsSuggest';

import Box from '@mui/material/Box';
import Tab from '@mui/material/Tab';
import Tabs from '@mui/material/Tabs';
import { useState } from 'react';
import TemplateDesigner from './TemplateDesigner';
import TemplateSettings from './TemplateSettings';

type TabPanelProps = {
  children: React.ReactNode;
  value: number;
  index: number;
};

function TabPanel({ children, value, index }: TabPanelProps) {
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`template-editor-tabpanel-${index}`}
      aria-labelledby={`template-editor-tab-${index}`}
    >
      {value === index && <Box sx={{ pt: 2 }}>{children}</Box>}
    </div>
  );
}

function a11yProps(index: number) {
  return {
    id: `template-editor-tab-${index}`,
    'aria-controls': `template-editor-tabpanel-${index}`,
  };
}

export default function TemplateEditor() {
  const [value, setValue] = useState(0);

  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateByNodeIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'TEMPLATE',
  });

  const template = data?.template;

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={value} onChange={(_, v) => setValue(v)} aria-label="Template Editor">
          <Tab icon={<DatasetIcon />} iconPosition="start" label="Fields" {...a11yProps(0)} />
          <Tab
            icon={<SettingsSuggestIcon />}
            iconPosition="start"
            label="Settings"
            {...a11yProps(1)}
          />
        </Tabs>
      </Box>
      <TabPanel value={value} index={0}>
        <TemplateDesigner error={error} loading={loading} template={template} />
      </TabPanel>

      <TabPanel value={value} index={1}>
        <TemplateSettings error={error} loading={loading} template={template} />
      </TabPanel>
    </Box>
  );
}
