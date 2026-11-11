export const COMPOSECMS_MESSAGE_CHANNEL = 'composecms';

export const COMPOSECMS_ADMIN_ORIGIN = 'http://localhost:4000';

export const COMPOSECMS_MESSAGES = {
  IFRAME_READY: 'IFRAME_READY',
  INITIALIZE_EDITOR: 'INITIALIZE_EDITOR',
} as const;

export interface ComposeCMSMessage {
  channel: typeof COMPOSECMS_MESSAGE_CHANNEL;
  type: (typeof COMPOSECMS_MESSAGES)[keyof typeof COMPOSECMS_MESSAGES];
}
