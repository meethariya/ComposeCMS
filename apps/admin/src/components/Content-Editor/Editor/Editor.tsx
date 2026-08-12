'use client';

import { Box, Divider, Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import FieldResolver, { getValidationRules } from '@/atoms/FieldResolver/FieldResolver';
import TextField from '@/components/Forms/Fields/Text/Text';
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
        <FormContainer key={`form-${item.id}`}>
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
          <TextField
            name="name"
            label="Name"
            defaultValue={item.name}
            description="Name of the item"
            isShared
            isUnversioned
            rules={{
              required: 'Name is required',
            }}
          />
          <TextField
            name="displayName"
            label="Display Name"
            defaultValue={item.displayName}
            description="Display name of the item"
            isShared
            isUnversioned
          />
          <TextField
            name="description"
            label="Description"
            defaultValue={item.description}
            description="Description of the item"
            isShared
            isUnversioned
          />
          <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
          <Typography variant="h4" sx={{ marginBottom: '2rem' }}>
            Fields
          </Typography>
          <Box
            className="field-iterator"
            sx={{
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem',
              flexWrap: 'nowrap',
              justifyContent: 'flex-start',
              alignItems: 'flex-start',
            }}
          >
            {item.fields.map((field) => {
              return (
                <FieldResolver
                  key={field.id}
                  description={field.templateField.description}
                  isShared={field.templateField.isShared}
                  isUnversioned={field.templateField.isUnversioned}
                  label={field.templateField.displayName ?? field.templateField.name}
                  name={field.templateField.name}
                  source={field.templateField.source}
                  type={field.templateField.fieldType}
                  disabled={false}
                  value={field.value}
                  rules={getValidationRules(field.templateField)}
                />
              );
            })}
          </Box>
        </FormContainer>
      )}
    </section>
  );
}
