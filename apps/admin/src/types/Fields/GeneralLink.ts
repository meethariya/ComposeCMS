import { UUID } from 'crypto';

type GeneralLinkValue = {
  type: 'internal' | 'external';
  url: string | null;
  referenceId: UUID | null;
  title: string;
  target: '_self' | '_blank' | '_parent' | '_top' | null;
};

export default GeneralLinkValue;
