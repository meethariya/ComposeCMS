#!/usr/bin/env node

import { dev } from './commands/dev';
import { generate } from './commands/generate';

const command = process.argv[2];

async function main() {
  switch (command) {
    case 'generate':
      await generate();
      break;

    case 'dev':
      await dev();
      break;

    default:
      console.log(`
ComposeCMS CLI

Usage:
  composecms <command>

Commands:
  generate    Generate the rendering registry, sites, and locales
  dev         Start ComposeCMS development mode
`);
      process.exit(command ? 1 : 0);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
