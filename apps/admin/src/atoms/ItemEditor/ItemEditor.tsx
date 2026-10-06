'use client';

import DatasetIcon from '@mui/icons-material/Dataset';
import SlideshowIcon from '@mui/icons-material/Slideshow';
import Box from '@mui/material/Box';
import Tab from '@mui/material/Tab';
import Tabs from '@mui/material/Tabs';
import { useState } from 'react';
import ItemFieldEditor from './ItemFields';
import ItemPresentation from './ItemPresentation';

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

export default function ItemEditor() {
  const [value, setValue] = useState(0);

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={value} onChange={(_, v) => setValue(v)} aria-label="Item Editor">
          <Tab icon={<DatasetIcon />} iconPosition="start" label="Fields" {...a11yProps(0)} />
          <Tab
            icon={<SlideshowIcon />}
            iconPosition="start"
            label="Presentation"
            {...a11yProps(1)}
          />
        </Tabs>
      </Box>
      <TabPanel value={value} index={0}>
        <ItemFieldEditor />
      </TabPanel>

      <TabPanel value={value} index={1}>
        <ItemPresentation />
      </TabPanel>
    </Box>
  );
}
