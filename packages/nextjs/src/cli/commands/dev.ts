import { watch } from '../../rendering/generateRegistry';

export async function dev(): Promise<void> {
  await watch();

  console.log('ComposeCMS is watching components for changes.');
}
