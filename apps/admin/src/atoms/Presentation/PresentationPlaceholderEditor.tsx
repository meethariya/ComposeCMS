import { GetPlaceholderByKeyDocument } from '@/graphql/queries/placeholder.generated';
import { usePresentationContext } from '@/contexts/presentationContext';
import {
  PlacementOrder,
  UpdatePlacementDocument,
} from '@/graphql/mutations/placementMutations.generated';
import { PresentationPlaceholder } from '@/types/__generated__/graphql';
import { useMutation, useQuery } from '@apollo/client/react';
import { DragDropManager } from '@dnd-kit/dom';
import { isSortable, Sortable } from '@dnd-kit/dom/sortable';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import Box from '@mui/material/Box';
import IconButton from '@mui/material/IconButton';
import Typography from '@mui/material/Typography';
import {
  JSX,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
} from 'react';
import { showError } from '@/utils/snackbar';
import PresentationPlacementEditor, { InsertPlacement } from './PresentationPlacementEditor';

type Props = {
  placeholder: PresentationPlaceholder;
};

function useDragDropManager(): DragDropManager | null {
  const managerRef = useRef<DragDropManager | null>(null);
  const subscribe = useCallback((onStoreChange: () => void) => {
    const manager = new DragDropManager();
    managerRef.current = manager;
    onStoreChange();

    return () => {
      manager.destroy();
      if (managerRef.current === manager) managerRef.current = null;
    };
  }, []);
  const getSnapshot = useCallback(() => managerRef.current, []);
  const getServerSnapshot = useCallback(() => null, []);

  return useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
}

function getOrderForIndex(
  placementsWithoutMoved: PresentationPlaceholder['placements'],
  index: number
): PlacementOrder {
  if (index <= 0) return { position: 'FIRST' };
  if (index >= placementsWithoutMoved.length) return { position: 'LAST' };

  return {
    position: 'AFTER',
    anchorPlacement: placementsWithoutMoved[index - 1].id,
  };
}

function SortablePlacement({
  manager,
  index,
  placeholder,
  allowedRenderingIds,
  closeChildPlaceholders,
}: {
  manager: DragDropManager | null;
  index: number;
  placeholder: PresentationPlaceholder;
  allowedRenderingIds: Set<string>;
  closeChildPlaceholders: boolean;
}): JSX.Element {
  const elementRef = useRef<HTMLDivElement>(null);
  const dragHandleRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    const element = elementRef.current;
    const handle = dragHandleRef.current;
    if (!manager || !element || !handle) return;

    const sortable = new Sortable(
      {
        id: placeholder.placements[index].id,
        index,
        element,
        handle,
      },
      manager
    );

    return () => sortable.destroy();
  }, [index, manager, placeholder.placements]);

  const placement = placeholder.placements[index];

  return (
    <Box ref={elementRef} sx={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <PresentationPlacementEditor
        placement={placement}
        placeholderKey={placeholder.key}
        dragHandleRef={dragHandleRef}
        closeChildPlaceholders={closeChildPlaceholders}
      />
      <InsertPlacement
        placeholderKey={placeholder.key}
        allowedRenderingIds={allowedRenderingIds}
        order={{
          position: index === placeholder.placements.length - 1 ? 'LAST' : 'AFTER',
          anchorPlacement: placement.id,
        }}
      />
    </Box>
  );
}

export default function PresentationPlaceholderEditor({
  placeholder,
}: Props): JSX.Element {
  const { dispatch, itemId } = usePresentationContext();
  const [open, setOpen] = useState(false);
  const [draggedPlacementId, setDraggedPlacementId] = useState<string | null>(null);
  const dragManager = useDragDropManager();
  const [updatePlacement] = useMutation(UpdatePlacementDocument);
  const { data, loading, error } = useQuery(GetPlaceholderByKeyDocument, {
    variables: { key: placeholder.key },
    skip: !open,
  });
  useEffect(() => {
    if (!dragManager) return;

    const removeDragStartListener = dragManager.monitor.addEventListener('dragstart', (event) => {
      const { source } = event.operation;
      if (!isSortable(source)) return;

      setDraggedPlacementId(String(source.id));
    });

    const removeDragEndListener = dragManager.monitor.addEventListener('dragend', (event) => {
      const { source } = event.operation;
      if (!isSortable(source)) return;

      const placementId = String(source.id);
      setDraggedPlacementId(null);
      if (event.canceled) return;

      const oldIndex = placeholder.placements.findIndex((item) => item.id === placementId);
      const newIndex = Math.max(
        0,
        Math.min(source.index, placeholder.placements.length - 1)
      );
      if (oldIndex === -1 || oldIndex === newIndex) return;

      const placementsWithoutMoved = placeholder.placements.filter(
        (item) => item.id !== placementId
      );
      const order = getOrderForIndex(placementsWithoutMoved, newIndex);

      dispatch({
        type: 'REORDER',
        placeholderKey: placeholder.key,
        placementId,
        index: newIndex,
      });

      void (async () => {
        try {
          const result = await updatePlacement({
            variables: {
              id: placementId,
              input: {
                itemId,
                placeholderKey: placeholder.key,
                order,
              },
            },
          });

          if (result.error) {
            dispatch({
              type: 'REORDER',
              placeholderKey: placeholder.key,
              placementId,
              index: oldIndex,
            });
            showError(result.error);
          } else if (!result.data?.updatePlacement) {
            dispatch({
              type: 'REORDER',
              placeholderKey: placeholder.key,
              placementId,
              index: oldIndex,
            });
            showError('The placement could not be reordered.');
          }
        } catch (error) {
          dispatch({
            type: 'REORDER',
            placeholderKey: placeholder.key,
            placementId,
            index: oldIndex,
          });
          showError(error);
        }
      })();
    });

    return () => {
      removeDragStartListener();
      removeDragEndListener();
    };
  }, [dispatch, dragManager, itemId, placeholder.key, placeholder.placements, updatePlacement]);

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
          marginBottom: open ? 1 : 0,
          alignItems: 'center',
        }}
      >
        <Typography variant="body2" sx={{ marginBottom: 0 }}>
          {placeholder.key}
        </Typography>
        <IconButton
          onClick={() => setOpen(!open)}
          aria-label={open ? 'close' : 'open'}
          sx={{
            height: 24,
            width: 24,
            padding: 1,
          }}
        >
          <PlayArrowIcon
            sx={{
              transition: 'transform 150ms ease-in-out',
              ...(open ? { transform: 'rotate(90deg)' } : { transform: 'rotate(-90deg)' }),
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
            display: open ? 'flex' : 'none',
            flexDirection: 'column',
            gap: '1rem',
            flexWrap: 'nowrap',
          }}
          hidden={!open}
        >
          <InsertPlacement
            placeholderKey={placeholder.key}
            allowedRenderingIds={allowedRenderingIds}
            order={{
              position: 'FIRST',
            }}
          />
          {placeholder.placements.map((placement, index) => (
            <SortablePlacement
              key={placement.id}
              manager={dragManager}
              index={index}
              placeholder={placeholder}
              allowedRenderingIds={allowedRenderingIds}
              closeChildPlaceholders={draggedPlacementId === placement.id}
            />
          ))}
        </Box>
      )}
    </Box>
  );
}
