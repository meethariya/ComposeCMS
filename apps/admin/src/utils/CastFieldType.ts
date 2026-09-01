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

  if (Array.isArray(value) && value.length) return value;

  return null;
}
