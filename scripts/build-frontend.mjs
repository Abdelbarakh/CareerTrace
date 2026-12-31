import { readFile, writeFile } from 'node:fs/promises';
import { build } from 'vite';
await build();
const license = await readFile(new URL('../node_modules/react/LICENSE', import.meta.url), 'utf8');
const bundle = await readFile(new URL('../build/react/react-ui.js', import.meta.url), 'utf8');
// React, React DOM and scheduler distribute the same Meta MIT license.
await writeFile(new URL('../docs/react-ui.js', import.meta.url), `/*! React, React DOM and scheduler | ${license.trim()} */\n${bundle}`);
