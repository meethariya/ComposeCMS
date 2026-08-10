import { UUID } from 'crypto';

export type StorageType = 'string' | 'integer' | 'float' | 'boolean' | 'json' | 'datetime' | 'uuid';

type FieldType = {
  id: UUID;
  name: string;
  displayName: string;
  description: string | null;
  storageType: StorageType;
};

export default FieldType;
