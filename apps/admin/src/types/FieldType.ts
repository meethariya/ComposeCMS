export enum StorageType {
  STRING = 'string',
  INTEGER = 'integer',
  FLOAT = 'float',
  BOOLEAN = 'boolean',
  JSON = 'json',
  DATETIME = 'datetime',
  UUID = 'uuid',
}

type FieldType = {
  id: string;
  name: string;
  displayName: string;
  description: string | null;
  storageType: StorageType;
};

export default FieldType;
