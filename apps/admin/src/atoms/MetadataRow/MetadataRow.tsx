import LaunchIcon from '@mui/icons-material/Launch';
import { Box, Button, Checkbox, Skeleton, Typography } from '@mui/material';

import { formattedDate } from '@/utils/DateUtils';
import styles from './MetadataRow.module.scss';

type Props = {
  label: string;
  value: null | undefined | string | boolean | number | Date | { id: string; displayName: string };
};

export default function MetadataRow(props: Props) {
  return (
    <Box className={styles.metadataRow}>
      <Typography variant="body2">{props.label}:</Typography>
      <ReturnValueHTML {...props} />
    </Box>
  );
}

function ReturnValueHTML(props: Props) {
  const label = props.label;
  const value = props.value;

  function openReferredItem(id: string) {
    console.log(id);
  }

  if (value === undefined || value === null) return <Typography variant="body2">-</Typography>;

  if (value instanceof Date) {
    return <Typography variant="body2">{formattedDate(value)}</Typography>;
  }

  switch (typeof value) {
    case 'boolean':
      return <Checkbox aria-label={label} name={label} disabled checked={value} />;
    case 'object':
      return (
        <Button
          variant="text"
          disableRipple
          endIcon={<LaunchIcon sx={{ fontSize: '0.875rem !important' }} />}
          onClick={() => openReferredItem(value.id)}
          sx={{
            padding: 0,
            minWidth: 0,
            color: 'primary.main', // Uses your theme's default link blue
            '&:hover': {
              backgroundColor: 'transparent',
              textDecoration: 'underline',
              '& .MuiButton-endIcon': {
                transform: 'translate(1px, -1px)',
              },
            },
            '& .MuiButton-endIcon': {
              transition: 'transform 0.2s ease-in-out',
              marginLeft: '6px',
            },
          }}
        >
          <Typography variant="body2">{value.displayName}</Typography>
        </Button>
      );
    case 'number':
    case 'bigint':
    case 'string':
    default:
      return <Typography variant="body2">{value}</Typography>;
  }
}

export function MetadataRowSkeleton({
  labelWidth = '80px',
  valueWidth = '140px',
}: {
  labelWidth?: string;
  valueWidth?: string;
}) {
  return (
    <Box className={styles.metadataRow}>
      {/* Label Skeleton (Matches variant="body2") */}
      <Skeleton variant="text" width={labelWidth} height={20} />

      {/* Value Skeleton */}
      <Skeleton variant="text" width={valueWidth} height={20} />
    </Box>
  );
}
