import LaunchIcon from '@mui/icons-material/Launch';
import { Box, Button, Checkbox, Typography } from '@mui/material';

type Props = {
  label: string;
  value: null | undefined | string | boolean | number | Date | { id: string; displayName: string };
};

export default function MetadataRow(props: Props) {
  return (
    <Box
      sx={{
        display: 'flex',
        justifyContent: 'flex-start',
        gap: '0.5rem',
        alignItems: 'flex-start',
        flexWrap: 'nowrap',
      }}
    >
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
    const formatted = new Intl.DateTimeFormat(undefined, {
      dateStyle: 'medium',
      timeStyle: 'short',
    }).format(value);
    return <Typography variant="body2">{formatted}</Typography>;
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
