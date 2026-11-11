'use client';

import {
  COMPOSECMS_ADMIN_ORIGIN,
  COMPOSECMS_MESSAGE_CHANNEL,
  COMPOSECMS_MESSAGES,
} from '@/editor/message';
import { Page } from '@/types/__generated__/graphql';
import { useEffect, useState, type ReactNode } from 'react';
import { ComposeCMSContext } from './ComposeCMSContext';

export interface ComposeCMSProviderProps {
  page: Page;
  children: ReactNode;
}

export function ComposeCMSProvider({ page, children }: ComposeCMSProviderProps) {
  const [isEditor, setIsEditor] = useState(false);

  useEffect(() => {
    // Don't initialize editor mode when the website
    // is opened directly outside an iframe.
    if (window.parent === window) return;

    function handleMessage(event: MessageEvent) {
      // Only accept messages from ComposeCMS Admin.
      if (event.origin !== COMPOSECMS_ADMIN_ORIGIN) return;

      // Only accept messages from the immediate parent window.
      if (event.source !== window.parent) return;

      const message = event.data;

      if (
        typeof message !== 'object' ||
        message === null ||
        message.channel !== COMPOSECMS_MESSAGE_CHANNEL
      ) {
        return;
      }

      setIsEditor(message.type === COMPOSECMS_MESSAGES.INITIALIZE_EDITOR);
    }

    // Register listener before announcing readiness.
    window.addEventListener('message', handleMessage);

    window.parent.postMessage(
      {
        channel: COMPOSECMS_MESSAGE_CHANNEL,
        type: COMPOSECMS_MESSAGES.IFRAME_READY,
      },
      COMPOSECMS_ADMIN_ORIGIN
    );

    return () => {
      window.removeEventListener('message', handleMessage);
    };
  }, []);

  return (
    <ComposeCMSContext.Provider
      value={{
        context: page.context,
        route: page.route,
        isEditor: isEditor,
      }}
    >
      {children}
    </ComposeCMSContext.Provider>
  );
}
