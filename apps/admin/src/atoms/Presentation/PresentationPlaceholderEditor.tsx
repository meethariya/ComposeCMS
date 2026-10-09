import { GetPlaceholderByKeyDocument } from '@/graphql/queries/placeholder.generated';
import { PresentationPlaceholder } from '@/types/__generated__/graphql';
import { useQuery } from '@apollo/client/react';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import Box from '@mui/material/Box';
import IconButton from '@mui/material/IconButton';
import Typography from '@mui/material/Typography';
import { JSX, useMemo, useState } from 'react';
import PresentationPlacementEditor, { InsertPlacement } from './PresentationPlacementEditor';

type Props = {
  placeholder: PresentationPlaceholder;
};

export default function PresentationPlaceholderEditor({ placeholder }: Props): JSX.Element {
  const [expanded, setExpanded] = useState(false);
  const { data, loading, error } = useQuery(GetPlaceholderByKeyDocument, {
    variables: { key: placeholder.key },
    skip: !expanded,
  });
  const allowedRenderingIds = useMemo(
    () => new Set(data?.placeholder?.allowedRenderings.map((rendering) => rendering.node.id) ?? []),
    [data?.placeholder?.allowedRenderings]
  );

  return (
    <Box
      component="article"
      sx={{
        p: 1,
        border: 1,
        borderStyle: 'dashed',
        borderColor: 'divider',
        bgcolor: 'action.hover',
      }}
    >
      <Box
        className="placeholderHeader"
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          marginBottom: expanded ? 1 : 0,
          alignItems: 'center',
        }}
      >
        <Typography variant="body2" sx={{ marginBottom: 0 }}>
          {placeholder.key}
        </Typography>
        <IconButton
          onClick={() => setExpanded(!expanded)}
          aria-label={expanded ? 'close' : 'open'}
          sx={{
            height: 24,
            width: 24,
            padding: 1,
          }}
        >
          <PlayArrowIcon
            sx={{
              transition: 'transform 150ms ease-in-out',
              ...(expanded ? { transform: 'rotate(90deg)' } : { transform: 'rotate(-90deg)' }),
            }}
          />
        </IconButton>
      </Box>
      {loading ? (
        <Typography variant="body2">Loading allowed renderings...</Typography>
      ) : error ? (
        <Typography color="error" variant="body2">
          Error loading allowed renderings: {error.message}
        </Typography>
      ) : (
        <Box
          sx={{
            display: expanded ? 'flex' : 'none',
            flexDirection: 'column',
            gap: '1rem',
            flexWrap: 'nowrap',
          }}
          hidden={!expanded}
        >
          <InsertPlacement
            placeholderKey={placeholder.key}
            allowedRenderingIds={allowedRenderingIds}
            order={{
              position: 'FIRST',
            }}
          />
          {placeholder.placements.map((placement, index) => {
            const lastIndex = placeholder.placements.length - 1 === index;
            return (
              <Box
                key={placement.id}
                sx={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
              >
                <PresentationPlacementEditor
                  placement={placement}
                  placeholderKey={placeholder.key}
                />
                <InsertPlacement
                  placeholderKey={placeholder.key}
                  allowedRenderingIds={allowedRenderingIds}
                  order={{
                    position: lastIndex ? 'LAST' : 'AFTER',
                    anchorPlacement: placement.id,
                  }}
                />
              </Box>
            );
          })}
        </Box>
      )}
    </Box>
  );
}
