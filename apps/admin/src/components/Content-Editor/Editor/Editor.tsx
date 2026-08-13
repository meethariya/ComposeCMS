'use client';

import { Box, Divider, Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import FieldResolver, { getValidationRules } from '@/atoms/FieldResolver/FieldResolver';
import FieldWrapper from '@/atoms/FieldWrapper/FieldWrapper';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import ContentEditorSubmit from '@/components/Forms/Submissions/ContentEditorForm/ContenEditorSubmit';
import ContentEditorReset from '@/components/Forms/Submissions/ContentEditorForm/ContentEditorReset';
import { useItemContext } from '@/contexts/itemContext';
import buildItemDefaultValues from '@/utils/buildItemDefaultValues';
import styles from './Editor.module.scss';

export default function Editor() {
  const { item, loading, error } = useItemContext();

  const defaultValues = buildItemDefaultValues(item);

  return (
    <section className={styles.editorSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !item ? (
        <div className={styles.plainBg}></div>
      ) : (
        <FormContainer key={`form-${item.id}`} defaultValues={defaultValues}>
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
          <FieldWrapper
            displayName="Name"
            description="Name of the item"
            isShared
            isUnversioned
            id={item.id + '-name'}
            name="item_name"
            isRequired
          >
            <TextField
              name="item_name"
              id={item.id + '-name'}
              rules={{
                required: 'Name is required',
              }}
            />
          </FieldWrapper>
          <FieldWrapper
            displayName="Display name"
            description="Display name of the item"
            isShared
            isUnversioned
            id={item.id + '-display-name'}
            name="item_display_name"
            isRequired
          >
            <TextField name="item_display_name" id={item.id + '-display-name'} />
          </FieldWrapper>
          <FieldWrapper
            displayName="Description"
            name="item_description"
            description="Description of the item"
            isRequired={false}
            isShared
            isUnversioned
            id={item.id + '-description'}
          >
            <TextArea name="item_description" id={item.id + '-description'} />
          </FieldWrapper>
          <FieldWrapper
            displayName="Sort Order"
            name="item_sort_order"
            description="Ascending order"
            isRequired={true}
            isShared
            isUnversioned
            id={item.id + '-sort_order'}
          >
            <NumberInput name="item_sort_order" id={item.id + '-sort_order'} />
          </FieldWrapper>
          <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
          <Typography variant="h4" sx={{ marginBottom: '2rem' }}>
            Fields
          </Typography>
          <Box
            className="field-iterator"
            sx={{
              display: 'flex',
              flexDirection: 'column',
              flexWrap: 'wrap',
              justifyContent: 'flex-start',
              alignItems: 'flex-start',
            }}
          >
            {item.fields.map((field) => {
              return (
                <FieldResolver
                  key={field.id}
                  id={field.id}
                  description={field.templateField.description}
                  isShared={field.templateField.isShared}
                  isUnversioned={field.templateField.isUnversioned}
                  isRequired={field.templateField.isRequired}
                  displayName={field.templateField.displayName ?? field.templateField.name}
                  name={field.templateField.name}
                  source={field.templateField.source}
                  type={field.templateField.fieldType}
                  disabled={false}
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
