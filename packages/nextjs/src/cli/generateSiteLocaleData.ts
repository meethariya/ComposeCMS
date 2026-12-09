import nextEnv from '@next/env';
import fs from 'node:fs/promises';
import path from 'node:path';

const OUTPUT_DIR = path.join(process.cwd(), 'src', 'composecms');
const SITES_FILE = path.join(OUTPUT_DIR, 'sites.json');
const LOCALES_FILE = path.join(OUTPUT_DIR, 'locales.json');

interface Site {
  id: string;
  node: {
    name: string;
    displayName: string;
  };
  defaultLocale: {
    id: string;
    code: string;
    name: string;
    languageId: string;
    language: {
      code: string;
      name: string;
    };
  };
  rootNode?: {
    id: string;
    name: string;
    displayName: string;
    path: string;
  };
  domain: string;
}

interface Locale {
  id: string;
  code: string;
  name: string;
  languageId: string;
  language: {
    code: string;
    name: string;
  };
}

const SITES_QUERY = `
  query ComposeCMSSites {
    sites {
      id
      node {
        name
        displayName
      }
      defaultLocale {
        id
        code
        name
        languageId
        language {
          code
          name
        }
      }
      rootNode {
        id
        name
        displayName
        path
      }
      domain
    }
  }
`;

const LOCALES_QUERY = `
  query ComposeCMSLocales {
    locales {
      id
      code
      name
      languageId
      language {
        code
        name
      }
    }
  }
`;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function isLanguage(value: unknown): value is Locale['language'] {
  return isRecord(value) && typeof value.code === 'string' && typeof value.name === 'string';
}

function isLocale(value: unknown): value is Locale {
  return (
    isRecord(value) &&
    typeof value.id === 'string' &&
    typeof value.code === 'string' &&
    typeof value.name === 'string' &&
    typeof value.languageId === 'string' &&
    isLanguage(value.language)
  );
}

function isSite(value: unknown): value is Site {
  return (
    isRecord(value) &&
    typeof value.id === 'string' &&
    isRecord(value.node) &&
    typeof value.node.name === 'string' &&
    typeof value.node.displayName === 'string' &&
    isLocale(value.defaultLocale)
  );
}

function isArrayOf<T>(value: unknown, isItem: (item: unknown) => item is T): value is T[] {
  return Array.isArray(value) && value.every(isItem);
}

function parseGraphQLData(payload: unknown): Record<string, unknown> {
  if (!isRecord(payload)) {
    throw new Error('ComposeCMS authoring GraphQL response was not an object.');
  }

  if (Array.isArray(payload.errors) && payload.errors.length > 0) {
    const messages = payload.errors.flatMap((error) =>
      isRecord(error) && typeof error.message === 'string' ? [error.message] : []
    );
    throw new Error(
      `ComposeCMS authoring GraphQL request failed: ${messages.join('; ') || 'unknown GraphQL error'}`
    );
  }

  if (!isRecord(payload.data)) {
    throw new Error('ComposeCMS authoring GraphQL response did not include data.');
  }

  return payload.data;
}

async function fetchAuthoringData(
  endpoint: string,
  query: string
): Promise<Record<string, unknown>> {
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ query }),
  });

  if (!response.ok) {
    throw new Error(
      `ComposeCMS authoring request failed with HTTP ${response.status} ${response.statusText}`
    );
  }

  return parseGraphQLData(await response.json());
}

export async function generateSiteLocaleData(): Promise<void> {
  nextEnv.loadEnvConfig(process.cwd());

  const endpoint = process.env.COMPOSECMS_AUTHORING_ENDPOINT;
  if (!endpoint) {
    throw new Error('COMPOSECMS_AUTHORING_ENDPOINT must be set to generate sites and locales.');
  }

  const sitesData = await fetchAuthoringData(endpoint, SITES_QUERY);
  const sites = sitesData.sites;
  if (!isArrayOf(sites, isSite)) {
    throw new Error('ComposeCMS authoring GraphQL response contained invalid sites.');
  }

  const localesData = await fetchAuthoringData(endpoint, LOCALES_QUERY);
  const locales = localesData.locales;
  if (!isArrayOf(locales, isLocale)) {
    throw new Error('ComposeCMS authoring GraphQL response contained invalid locales.');
  }

  await fs.mkdir(OUTPUT_DIR, { recursive: true });
  await Promise.all([
    fs.writeFile(SITES_FILE, `${JSON.stringify(sites, null, 2)}\n`, 'utf8'),
    fs.writeFile(LOCALES_FILE, `${JSON.stringify(locales, null, 2)}\n`, 'utf8'),
  ]);

  console.info('ComposeCMS sites and locales generated');
}
