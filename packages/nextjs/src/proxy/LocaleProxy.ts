import type { ComposeCMSLocale } from '../client/ComposeCMSClient';
import {
  getCurrentUrl,
  getPathSegments,
  rewriteResponse,
  setPathSegments,
  type ProxyRequest,
  type RequestProxy,
} from './utils';

function findLocaleByLanguage(
  locales: readonly ComposeCMSLocale[],
  language: string,
): ComposeCMSLocale | undefined {
  const normalizedLanguage = language.toLowerCase();
  return (
    locales.find(({ code }) => code.toLowerCase() === normalizedLanguage) ??
    locales.find(
      ({ language: localeLanguage }) => localeLanguage.code.toLowerCase() === normalizedLanguage,
    ) ??
    locales.find(({ code }) => code.split('-')[0].toLowerCase() === normalizedLanguage.split('-')[0])
  );
}

function getAcceptedLocale(
  locales: readonly ComposeCMSLocale[],
  acceptLanguage: string | null,
): ComposeCMSLocale | undefined {
  if (!acceptLanguage) return undefined;

  const preferredLanguages = acceptLanguage
    .split(',')
    .map((preference, index) => {
      const [language, ...parameters] = preference.trim().split(';');
      const quality = parameters.find((parameter) => parameter.trim().startsWith('q='));
      const weight = quality ? Number(quality.trim().slice(2)) : 1;
      return { language: language.toLowerCase(), weight, index };
    })
    .filter(({ language, weight }) => language !== '*' && weight > 0 && weight <= 1)
    .sort((left, right) => right.weight - left.weight || left.index - right.index);

  for (const { language } of preferredLanguages) {
    const locale = findLocaleByLanguage(locales, language);
    if (locale) return locale;
  }

  return undefined;
}

export class LocaleProxy implements RequestProxy {
  constructor(private readonly locales: readonly ComposeCMSLocale[]) {}

  exec(request: ProxyRequest, response: Response): Response {
    const url = getCurrentUrl(request, response);
    const segments = getPathSegments(url);
    const siteSegment = segments[0];
    if (!siteSegment) {
      throw new Error('LocaleProxy must run after a proxy that adds the site route segment.');
    }

    const requestedLocale = this.locales.find(
      ({ code }) => code.toLowerCase() === segments[1]?.toLowerCase(),
    );
    const locale =
      requestedLocale ??
      getAcceptedLocale(this.locales, request.headers.get('accept-language')) ??
      this.getDefaultLocale();
    const contentPath = requestedLocale ? segments.slice(2) : segments.slice(1);

    setPathSegments(url, [siteSegment, locale.code, ...contentPath]);
    return rewriteResponse(response, url);
  }

  private getDefaultLocale(): ComposeCMSLocale {
    const defaultLocale = process.env.DEFAULT_LOCALE;
    if (!defaultLocale) {
      throw new Error(
        'No locale matches the request. Set DEFAULT_LOCALE to a configured locale code.',
      );
    }

    const locale = this.locales.find(({ code }) => code === defaultLocale);
    if (!locale) {
      throw new Error(`DEFAULT_LOCALE "${defaultLocale}" does not match a configured locale.`);
    }

    return locale;
  }
}
