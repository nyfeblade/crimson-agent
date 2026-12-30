#!/usr/bin/env node
// npx only needs this launcher. There are no package installation hooks.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { createHash } = require('node:crypto');
const { spawnSync, spawn } = require('node:child_process');
const { version } = require('../package.json');
const installer = path.join(__dirname, '..', 'install.sh');

function resolveBinary() {
  const target = process.platform + '-' + process.arch;
  const script = fs.readFileSync(installer, 'utf8');
  const match = script.match(new RegExp('arch=' + target + '\\s+pin=([a-f0-9]{64})'));
  if (!match) throw new Error('Use macOS arm64 or Linux x64/arm64. On Windows run inside WSL2 or Docker.');
  const cache = process.env.XDG_CACHE_HOME || path.join(os.homedir(), '.cache');
  const dir = path.resolve(cache, 'crimson-agent', version, target);
  const exe = path.join(dir, 'crimson');
  if (!fs.existsSync(exe)) {
    const r = spawnSync('sh', [installer, '--bin-dir', dir], { stdio: ['ignore', 2, 2] });
    if (r.error) throw r.error;
    if (r.status !== 0 && !fs.existsSync(exe)) throw new Error('Installation failed.');
  }
  if (!fs.lstatSync(exe).isFile() ||
      createHash('sha256').update(fs.readFileSync(exe)).digest('hex') !== match[1]) {
    throw new Error('Unexpected executable in ' + dir + '. Check your cache before retrying.');
  }
  return exe;
}

function fail(error) {
  console.error('crimson:', error.message);
  process.exitCode = 1;
}

try {
  const env = process.platform === 'darwin'
    ? { MallocSpaceEfficient: '1', ...process.env }
    : process.env;
  const child = spawn(resolveBinary(), process.argv.slice(2), { stdio: 'inherit', env });
  const forward = ['SIGINT', 'SIGTERM', 'SIGHUP'];
  for (const signal of forward) process.once(signal, () => child.kill(signal));
  child.once('error', fail);
  child.once('exit', (code, signal) => {
    process.exitCode = signal ? 128 + os.constants.signals[signal] : code;
  });
} catch (error) {
  fail(error);
}
