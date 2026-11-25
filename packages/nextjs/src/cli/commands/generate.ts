import { generateRegistry } from '@/rendering/generateRegistry';
import { generateSiteLocaleData } from '@/cli/generateSiteLocaleData';

export async function generate(): Promise<void> {
  await generateRegistry();
  await generateSiteLocaleData();
}
