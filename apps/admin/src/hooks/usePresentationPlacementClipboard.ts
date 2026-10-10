'use client';

import ClipboardData from '@/types/ClipboardDataType';
import { useCallback } from 'react';

type PlacementClipboardData = Extract<ClipboardData, { type: 'composecms-placement' }>;
type PlacementClipboardOperation = PlacementClipboardData['operation'];

function isPlacementClipboardData(data: unknown): data is PlacementClipboardData {
  if (!data || typeof data !== 'object') return false;

  const clipboardData = data as Partial<PlacementClipboardData>;
  return (
    clipboardData.type === 'composecms-placement' &&
    (clipboardData.operation === 'copy' || clipboardData.operation === 'cut') &&
    typeof clipboardData.placementId === 'string' &&
    typeof clipboardData.placeholderKey === 'string' &&
    typeof clipboardData.itemId === 'string'
  );
}

export async function readPresentationPlacementClipboard(): Promise<PlacementClipboardData | null> {
  const text = await navigator.clipboard.readText();
  let data: unknown;

  try {
    data = JSON.parse(text);
  } catch {
    return null;
  }

  return isPlacementClipboardData(data) ? data : null;
}

export function usePresentationPlacementClipboard(
  placementId: string,
  placeholderKey: string,
  itemId: string
) {
  const getClipboardPlacement = useCallback(async () => {
    return readPresentationPlacementClipboard();
  }, []);

  const writeClipboardPlacement = useCallback(
    async (operation: PlacementClipboardOperation) => {
      const data: PlacementClipboardData = {
        type: 'composecms-placement',
        operation,
        placementId,
        placeholderKey,
        itemId,
      };
      await navigator.clipboard.writeText(JSON.stringify(data));
    },
    [itemId, placementId, placeholderKey]
  );

  const handleCopy = useCallback(
    () => writeClipboardPlacement('copy'),
    [writeClipboardPlacement]
  );
  const handleCut = useCallback(
    () => writeClipboardPlacement('cut'),
    [writeClipboardPlacement]
  );
  const canPaste = useCallback(async () => !!(await getClipboardPlacement()), [
    getClipboardPlacement,
  ]);
  const handlePaste = getClipboardPlacement;

  return { handleCopy, handleCut, handlePaste, canPaste };
}
