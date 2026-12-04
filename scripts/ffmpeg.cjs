const { spawnSync } = require('node:child_process');
const executable = require('ffmpeg-static');
if (!executable) { console.error('FFmpeg is unavailable on this platform.'); process.exit(1); }
const result = spawnSync(executable, process.argv.slice(2), { stdio: 'inherit' });
if (result.error) { console.error(result.error.message); process.exit(1); }
process.exit(result.status ?? 1);
