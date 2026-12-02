'use client';

import Box from '@mui/material/Box';
import { useEffect, useRef, useState } from 'react';

interface ComposeCMSFrameProps {
  websiteUrl: string;
}

export const COMPOSECMS_MESSAGE_CHANNEL = 'composecms';

export const COMPOSECMS_MESSAGES = {
  IFRAME_READY: 'IFRAME_READY',
  INITIALIZE_EDITOR: 'INITIALIZE_EDITOR',
} as const;

export function ComposeCMSFrame({ websiteUrl }: ComposeCMSFrameProps) {
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const [listenerReady, setListenerReady] = useState(false);

  const websiteOrigin = new URL(websiteUrl).origin;

  useEffect(() => {
    function handleMessage(event: MessageEvent) {
      const iframe = iframeRef.current;

      // Validate the website origin.
      if (event.origin !== websiteOrigin) return;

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

      // Tell the website to enter editor mode.
      iframe.contentWindow?.postMessage(
        {
          channel: COMPOSECMS_MESSAGE_CHANNEL,
          type: COMPOSECMS_MESSAGES.INITIALIZE_EDITOR,
        },
        websiteOrigin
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
  }, [websiteOrigin]);

  if (!listenerReady) return null;

  return (
    <Box sx={{ marginTop: '1rem', height: '100%', width: '100%' }}>
      <iframe
        ref={iframeRef}
        src={websiteUrl}
        title="ComposeCMS Page Editor"
        loading="lazy"
        width="100%"
        height="100%"
        style={{
          border: 'none',
        }}
      />
    </Box>
  );
}
