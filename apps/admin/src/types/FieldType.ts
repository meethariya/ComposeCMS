export enum StorageType {
  STRING = 'string',
  INTEGER = 'integer',
  FLOAT = 'float',
  BOOLEAN = 'boolean',
  JSON = 'json',
  DATETIME = 'datetime',
  UUID = 'uuid',
}

export enum KnownTypes {
  CHECKBOX = 'checkbox',
  DATE = 'date',
  DATETIME = 'datetime',
  INTEGER = 'integer',
  MULTI_LINE_TEXT = 'multi_line_text',
  NUMBER = 'number',
  RICH_TEXT = 'rich_text',
  SINGLE_LINE_TEXT = 'single_line_text',
  // DROPLINK = 'droplink',
  // DROPTREE = 'droptree',
  // MULTILIST = 'multilist',
  // TREELIST = 'treelist',
  // FILE = 'file',
  // GENERAL_LINK = 'general_link',
  // IMAGE = 'image',
}

type FieldType = {
  id: string;
  name: string;
  displayName: string;
  description: string | null;
  storageType: StorageType;
};

export default FieldType;
