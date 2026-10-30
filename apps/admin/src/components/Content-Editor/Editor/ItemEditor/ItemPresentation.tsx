import { useNodeContext } from '@/contexts/nodeContext';
import { PresentationContext } from '@/contexts/presentationContext';
import { PlacementOrder } from '@/graphql/mutations/placementMutations.generated';
import { GetItemPresentationDocument } from '@/graphql/queries/items.generated';
import {
  Presentation,
  PresentationPlaceholder,
  PresentationPlacement,
} from '@/types/__generated__/graphql';
import PresentationAction from '@/types/PresentationDispatch';
import { useQuery } from '@apollo/client/react';

import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Grid from '@mui/material/Grid';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useReducer, useState } from 'react';
import PresentationPlaceholderEditor from '../../../../atoms/Presentation/PresentationPlaceholderEditor';
import PublishDialog from '../../../../atoms/Publish/PublishDialog';

function findPlaceholder(
  placeholders: PresentationPlaceholder[],
  key: string
): PresentationPlaceholder | undefined {
  for (const placeholder of placeholders) {
    if (placeholder.key === key) {
      return placeholder;
    }

    for (const placement of placeholder.placements) {
      if (placement.placeholders.length === 0) continue;

      const found = findPlaceholder(placement.placeholders, key);

      if (found) {
        return found;
      }
    }
  }

  return undefined;
}

function addPlacement(
  state: Presentation,
  placeholderKey: string,
  placement: PresentationPlacement,
  order: PlacementOrder
): Presentation {
  const nextState = structuredClone(state);

  const placeholder = findPlaceholder(nextState.placeholders, placeholderKey);

  if (!placeholder) {
    console.error(`Placeholder with key ${placeholderKey} not found`);
    return nextState;
  }

  switch (order.position) {
    case 'FIRST':
      placeholder.placements.unshift(placement);
      break;
    case 'AFTER':
      const relativeIndex = placeholder.placements.findIndex((p) => p.id === order.anchorPlacement);
      if (relativeIndex === -1) console.error('Invalid position for the placement');
      else if (relativeIndex === placeholder.placements.length - 1)
        placeholder.placements.push(placement);
      else placeholder.placements.splice(relativeIndex + 1, 0, placement);
      break;
    case 'LAST':
      placeholder.placements.push(placement);
    default:
      break;
  }
  return nextState;
}

function deletePlacement(
  state: Presentation,
  placeholderKey: string,
  placementId: string
): Presentation {
  const nextState = structuredClone(state);

  const placeholder = findPlaceholder(nextState.placeholders, placeholderKey);

  if (!placeholder) {
    console.error(`Placeholder with key ${placeholderKey} not found`);
    return nextState;
  }

  const placementIndex = placeholder.placements.findIndex(
    (placement) => placement.id === placementId
  );

  if (placementIndex === -1) {
    console.error(`Placement with id ${placementId} not found`);
    return nextState;
  }

  const [removedPlacement] = placeholder.placements.splice(placementIndex, 1);
  console.info(`${removedPlacement.rendering.componentName} removed.`);

  return nextState;
}

function movePlacement(
  state: Presentation,
  sourcePlaceholderKey: string,
  targetPlaceholderKey: string,
  placementId: string,
  order: PlacementOrder
): Presentation {
  const nextState = structuredClone(state);
  const sourcePlaceholder = findPlaceholder(nextState.placeholders, sourcePlaceholderKey);
  const targetPlaceholder = findPlaceholder(nextState.placeholders, targetPlaceholderKey);

  if (!sourcePlaceholder) {
    console.error(`Placeholder with key ${sourcePlaceholderKey} not found`);
    return nextState;
  }
  if (!targetPlaceholder) {
    console.error(`Placeholder with key ${targetPlaceholderKey} not found`);
    return nextState;
  }

  const placementIndex = sourcePlaceholder.placements.findIndex(
    (placement) => placement.id === placementId
  );
  if (placementIndex === -1) {
    console.error(`Placement with id ${placementId} not found`);
    return nextState;
  }

  if (order.position === 'AFTER') {
    if (order.anchorPlacement === placementId) {
      console.error('A placement cannot be moved after itself');
      return nextState;
    }
    if (!targetPlaceholder.placements.some((item) => item.id === order.anchorPlacement)) {
      console.error('Invalid position for the placement');
      return nextState;
    }
  }

  const [placement] = sourcePlaceholder.placements.splice(placementIndex, 1);

  switch (order.position) {
    case 'FIRST':
      targetPlaceholder.placements.unshift(placement);
      break;
    case 'AFTER': {
      const anchorIndex = targetPlaceholder.placements.findIndex(
        (item) => item.id === order.anchorPlacement
      );
      targetPlaceholder.placements.splice(anchorIndex + 1, 0, placement);
      break;
    }
    case 'LAST':
      targetPlaceholder.placements.push(placement);
      break;
  }

  return nextState;
}

function updatePlacement(
  state: Presentation,
  placeholderKey: string,
  placementId: string,
  datasource: PresentationPlacement['datasource']
): Presentation {
  const nextState = structuredClone(state);
  const placeholder = findPlaceholder(nextState.placeholders, placeholderKey);

  if (!placeholder) {
    console.error(`Placeholder with key ${placeholderKey} not found`);
    return nextState;
  }

  const existingPlacement = placeholder.placements.find((item) => item.id === placementId);

  if (!existingPlacement) {
    console.error(`Placement with id ${placementId} not found`);
    return nextState;
  }

  existingPlacement.datasource = datasource;
  return nextState;
}

function reorderPlacement(
  state: Presentation,
  placeholderKey: string,
  placementId: string,
  index: number
): Presentation {
  const nextState = structuredClone(state);
  const placeholder = findPlaceholder(nextState.placeholders, placeholderKey);

  if (!placeholder) {
    console.error(`Placeholder with key ${placeholderKey} not found`);
    return nextState;
  }

  const placementIndex = placeholder.placements.findIndex((item) => item.id === placementId);
  if (placementIndex === -1) {
    console.error(`Placement with id ${placementId} not found`);
    return nextState;
  }

  const [placement] = placeholder.placements.splice(placementIndex, 1);
  const targetIndex = Math.max(0, Math.min(index, placeholder.placements.length));
  placeholder.placements.splice(targetIndex, 0, placement);
  return nextState;
}

function presentationReducer(state: Presentation, action: PresentationAction): Presentation {
  switch (action.type) {
    case 'ADD':
      return addPlacement(state, action.placeholderKey, action.placement, action.order);
    case 'UPDATE':
      return updatePlacement(state, action.placeholderKey, action.placementId, action.datasource);
    case 'REORDER':
      return reorderPlacement(state, action.placeholderKey, action.placementId, action.index);
    case 'DELETE':
      return deletePlacement(state, action.placeholderKey, action.placementId);
    case 'MOVE':
      return movePlacement(
        state,
        action.sourcePlaceholderKey,
        action.placeholderKey,
        action.placementId,
        action.order
      );
    default:
      return state;
  }
}

export default function ItemPresentation() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetItemPresentationDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'ITEM',
  });
  const item = data?.item;

  if (loading) return <FormSkeleton />;

  if (error) return <Typography>Error loading item: {JSON.stringify(error.message)}</Typography>;

  if (!node || !item || !item.presentation)
    return <Typography>No layout available for this item</Typography>;

  return (
    <PresentationEditor
      key={item.id}
      itemId={item.id}
      itemNodeId={node.id}
      fetchedPresentation={structuredClone(item.presentation)}
    />
  );
}

function PresentationEditor({
  itemId,
  itemNodeId,
  fetchedPresentation,
}: {
  itemId: string;
  itemNodeId: string;
  fetchedPresentation: Presentation;
}) {
  const [presentation, dispatch] = useReducer(presentationReducer, fetchedPresentation);
  const [open, setOpen] = useState<boolean>(false);

  return (
    <PresentationContext.Provider value={{ itemId, dispatch, itemNodeId }}>
      <Box component="section" sx={{ p: 1, border: 1, borderColor: 'divider' }}>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            flexDirection: 'row',
            p: 1,
          }}
        >
          <Typography sx={{ marginBottom: 1 }} variant="body1">
            Layout
          </Typography>
          <Button variant="contained" onClick={() => setOpen(true)}>
            Publish
          </Button>
          <PublishDialog itemId={itemId} setOpen={setOpen} open={open} isFolder={false} />
        </Box>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: '1rem', flexWrap: 'nowrap' }}>
          {presentation.placeholders.map((placeholder) => {
            return <PresentationPlaceholderEditor key={placeholder.id} placeholder={placeholder} />;
          })}
        </Box>
      </Box>
    </PresentationContext.Provider>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%', mx: 'auto', p: 3 }}>
      {/* Action Buttons */}
      <Stack direction="row" spacing={2} sx={{ justifyContent: 'flex-end' }}>
        <Skeleton variant="rounded" width={100} height={40} />
        <Skeleton variant="rounded" width={120} height={40} />
      </Stack>
      <Stack spacing={3}>
        {/* Form Title & Subtitle */}
        <Box>
          <Skeleton variant="text" width="40%" height={40} />
          <Skeleton variant="text" width="65%" height={20} />
        </Box>

        {/* First Name & Last Name (Side-by-Side) */}
        <Grid container spacing={2}>
          <Grid size={{ xs: 12, sm: 6 }}>
            <Skeleton variant="text" width="30%" height={20} sx={{ mb: 1 }} />
            <Skeleton variant="rounded" height={56} />
          </Grid>
          <Grid size={{ xs: 12, sm: 6 }}>
            <Skeleton variant="text" width="30%" height={20} sx={{ mb: 1 }} />
            <Skeleton variant="rounded" height={56} />
          </Grid>
        </Grid>

        {/* Email Address Input */}
        <Box>
          <Skeleton variant="text" width="25%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={56} />
        </Box>

        {/* Dropdown Select Input */}
        <Box>
          <Skeleton variant="text" width="35%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={56} />
        </Box>

        {/* Multiline Textarea / Message Input */}
        <Box>
          <Skeleton variant="text" width="20%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={120} />
        </Box>

        {/* Checkbox / Agreement Row */}
        <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
          <Skeleton variant="circular" width={24} height={24} />
          <Skeleton variant="text" width="50%" height={20} />
        </Stack>
      </Stack>
    </Box>
  );
}
