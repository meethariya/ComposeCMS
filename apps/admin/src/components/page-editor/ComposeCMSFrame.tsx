'use client';

import { usePageEditorContext } from '@/contexts/pageEditorContext';
import Box from '@mui/material/Box';
import Skeleton from '@mui/material/Skeleton';
import { useEffect, useRef, useState } from 'react';

export const COMPOSECMS_MESSAGE_CHANNEL = 'composecms';

export const COMPOSECMS_MESSAGES = {
  IFRAME_READY: 'IFRAME_READY',
  INITIALIZE_EDITOR: 'INITIALIZE_EDITOR',
} as const;

export function buildIframeUrl(
  websiteOrigin?: string | null,
  currentPage?: string | null
): URL | undefined {
  if (!websiteOrigin || !currentPage) {
    return undefined;
  }

  try {
    const rawOrigin = websiteOrigin.trim();
    const normalizedOrigin = /^https?:\/\//i.test(rawOrigin) ? rawOrigin : `https://${rawOrigin}`;

    const baseUrl = new URL(normalizedOrigin);
    if (!['http:', 'https:'].includes(baseUrl.protocol) || !baseUrl.hostname) {
      return undefined;
    }

    const pagePath = currentPage.trim();

    if (
      !pagePath.startsWith('/') ||
      pagePath.startsWith('//') ||
      /^[a-zA-Z][a-zA-Z\d+\-.]*:/.test(pagePath)
    ) {
      return undefined;
    }

    const finalUrl = new URL(pagePath, baseUrl.origin);

    if (finalUrl.origin !== baseUrl.origin) {
      return undefined;
    }

    finalUrl.searchParams.set('composecmsEditor', 'true');

    return finalUrl;
  } catch {
    return undefined;
  }
}

function PageEditorIframeSkeleton() {
  return (
    <Box
      role="status"
      aria-label="Loading ComposeCMS Page Editor"
      sx={{
        width: '100%',
        height: '100%',
        minHeight: 400,
        p: 2,
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        gap: 2,
      }}
    >
      <Skeleton variant="rounded" width="100%" height={44} />
      <Skeleton variant="rounded" width="100%" sx={{ flex: 1, minHeight: 280, height: 'auto' }} />
    </Box>
  );
}

export function ComposeCMSFrame() {
  const { currentPage, editingHost } = usePageEditorContext();

  const iframeRef = useRef<HTMLIFrameElement>(null);
  const [listenerReady, setListenerReady] = useState(false);
  const [editorReady, setEditorReady] = useState(false);

  const cleanUrl = buildIframeUrl(editingHost, currentPage);

  // Reset editorReady when target URL or page changes
  useEffect(() => {
    queueMicrotask(() => {
      setEditorReady(false);
    });
  }, [cleanUrl]);

  useEffect(() => {
    function handleMessage(event: MessageEvent) {
      if (!cleanUrl) return;

      const iframe = iframeRef.current;

      // Validate the website origin.
      if (event.origin !== cleanUrl.origin) return;

      // Validate that the message came from our iframe.
      if (event.source !== iframe?.contentWindow) return;

      const message = event.data;

      if (
        typeof message !== 'object' ||
        message === null ||
        message.channel !== COMPOSECMS_MESSAGE_CHANNEL ||
        message.type !== COMPOSECMS_MESSAGES.IFRAME_READY
      ) {
        return;
      }

      setEditorReady(true);

      // Tell the website to enter editor mode.
      iframe.contentWindow?.postMessage(
        {
          channel: COMPOSECMS_MESSAGE_CHANNEL,
          type: COMPOSECMS_MESSAGES.INITIALIZE_EDITOR,
        },
        cleanUrl.origin
      );
    }

    window.addEventListener('message', handleMessage);

    // Mount iframe only after the listener is registered.
    queueMicrotask(() => {
      setListenerReady(true);
    });

    return () => {
      window.removeEventListener('message', handleMessage);
    };
  }, [cleanUrl]);

  const showSkeleton = !listenerReady || !cleanUrl || !editorReady;

  return (
    <Box
      sx={{
        position: 'relative',
        marginTop: '1rem',
        height: '100%',
        width: '100%',
      }}
    >
      {showSkeleton && (
        <Box
          sx={{
            position: 'absolute',
            inset: 0,
            zIndex: 1,
            bgcolor: 'background.paper',
            marginTop: '-1rem', // offsets parent marginTop inside the overlay
          }}
        >
          <PageEditorIframeSkeleton />
        </Box>
      )}

      {listenerReady && cleanUrl && (
        <iframe
          ref={iframeRef}
          src={cleanUrl.toString()}
          title="ComposeCMS Page Editor"
          loading="lazy"
          width="100%"
          height="100%"
          style={{
            border: 'none',
            display: 'block',
          }}
        />
      )}
    </Box>
  );
}
