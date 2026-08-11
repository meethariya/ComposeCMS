'use client';

import { Box, Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import TextInput from '@/components/Forms/Fields/Text';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import ContentEditorSubmit from '@/components/Forms/Submissions/ContentEditorForm/ContenEditorSubmit';
import ContentEditorReset from '@/components/Forms/Submissions/ContentEditorForm/ContentEditorReset';
import { useItemContext } from '@/contexts/itemContext';
import styles from './Editor.module.scss';

export default function Editor() {
  const { item, loading, error } = useItemContext();

  return (
    <section className={styles.editorSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !item ? (
        <div className={styles.plainBg}></div>
      ) : (
        <FormContainer key={item.id}>
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              width: '100%',
              marginBottom: '2rem',
            }}
          >
            <Typography variant="h3">{item.displayName}</Typography>
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'flex-end',
                alignItems: 'center',
                gap: '1rem',
              }}
            >
              <ContentEditorSubmit />
              <ContentEditorReset />
            </Box>
          </Box>
          <TextInput
            name="name"
            label="Name"
            defaultValue={item.name}
            rules={{
              required: 'Name is required',
            }}
          />
          <TextInput name="displayName" label="Display Name" defaultValue={item.displayName} />
          <TextInput name="description" label="Description" defaultValue={item.description ?? ''} />
        </FormContainer>
      )}
    </section>
  );
}
