import FileValue from '@/types/Fields/File';
import GeneralLinkValue from '@/types/Fields/GeneralLink';
import ImageValue from '@/types/Fields/Image';

export function booleanTypeCaster(value: unknown): boolean | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'boolean') return value;

  if (typeof value === 'string' || typeof value === 'bigint' || typeof value === 'number')
    return Boolean(value);

  return null;
}

export function dateTypeCaster(value: unknown): Date | null {
  if (value === undefined || value === null) return null;

  if (value instanceof Date) return value;

  if (typeof value === 'string' || typeof value === 'number') {
    const date = new Date(value);
    if (isNaN(date.getTime())) return null;

    return date;
  }

  return null;
}

export function dateTimeTypeCaster(value: unknown): Date | null {
  if (value === undefined || value === null) return null;

  if (value instanceof Date) return value;

  if (typeof value === 'string' || typeof value === 'number') {
    const date = new Date(value);
    if (isNaN(date.getTime())) return null;

    return date;
  }

  return null;
}

export function numberTypeCaster(value: unknown): number | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'number') return value;

  if (typeof value === 'string' || typeof value === 'bigint') {
    const number = Number(value);
    if (isNaN(number)) return null;

    return number;
  }

  return null;
}

export function textTypeCaster(value: unknown): string {
  if (value === undefined || value === null) return '';

  if (typeof value === 'string') return value;

  if (typeof value === 'number' || typeof value === 'bigint') return String(value);

  if (typeof value === 'object') return JSON.stringify(value, undefined, 4);

  return '';
}

export function droplinkTypeCaster(value: unknown): string | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'string') return value;

  if (typeof value === 'number' || typeof value === 'bigint') return String(value);

  if (Array.isArray(value) && value.length) return droplinkTypeCaster(value[0]);

  return null;
}

export function multilistTypeCaster(value: unknown): string[] | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'string') return [value];

  if (typeof value === 'number' || typeof value === 'bigint') return [String(value)];

  if (Array.isArray(value) && value.length) {
    const results: string[] = [];
    for (let i = 0; i < value.length; i++) {
      const result = multilistTypeCaster(value[i]);
      if (result !== null) {
        results.push(...result);
      }
    }
    return results.length > 0 ? results : null;
  }

  if (typeof value === 'object') {
    const values: string[] = [];
    for (const key in value) {
      if (Object.prototype.hasOwnProperty.call(value, key) && key === 'id') {
        const result = multilistTypeCaster((value as Record<string, unknown>)[key]);
        if (result !== null) {
          values.push(...result);
        }
      }
    }
    return values.length > 0 ? values : null;
  }

  return null;
}

export function imageTypeCaster(value: unknown): ImageValue | null {
  if (typeof value !== 'object' || value === null) return null;

  const record = value as Record<string, unknown>;
  const source = record.source;
  if (source !== 'url' && source !== 'base64') return null;

  const stringOrNull = (property: string): string | null =>
    typeof record[property] === 'string' ? record[property] : null;
  const numberOrNull = (property: string): number | null =>
    typeof record[property] === 'number' ? record[property] : null;

  return {
    source,
    image_url: stringOrNull('image_url'),
    image_base64: stringOrNull('image_base64'),
    alt: stringOrNull('alt') ?? '',
    width: numberOrNull('width'),
    height: numberOrNull('height'),
    ratio: numberOrNull('ratio'),
  };
}

export function fileTypeCaster(value: unknown): FileValue | null {
  if (typeof value !== 'object' || value === null) return null;

  const record = value as Record<string, unknown>;
  const stringOrNull = (property: string): string | null =>
    typeof record[property] === 'string' ? record[property] : null;
  const numberOrNull = (property: string): number | null =>
    typeof record[property] === 'number' ? record[property] : null;

  const fileUrl = stringOrNull('file_url');
  const filename = stringOrNull('filename');
  if (!fileUrl || !filename) return null;

  return {
    file_url: fileUrl,
    filename,
    size: numberOrNull('size'),
    mime_type: stringOrNull('mime_type'),
  };
}

export function generalLinkTypeCaster(value: unknown): GeneralLinkValue | null {
  if (typeof value !== 'object' || value === null) return null;

  const record = value as Record<string, unknown>;
  const type = record.type;
  if (type !== 'internal' && type !== 'external') return null;

  const target = record.target;
  if (
    target !== null &&
    target !== undefined &&
    !['_self', '_blank', '_parent', '_top'].includes(target as string)
  ) {
    return null;
  }

  const referenceId = record.reference_id;
  const isUuid =
    typeof referenceId === 'string' &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(referenceId);

  return {
    type,
    url: typeof record.url === 'string' ? record.url : null,
    reference_id: isUuid ? (referenceId as unknown as GeneralLinkValue['reference_id']) : null,
    title: typeof record.title === 'string' ? record.title : '',
    target: (target as GeneralLinkValue['target']) ?? null,
  };
}
