// node tools/anim-sheet.mjs clip[,clip...] [--frames 8] [--body samurai|proxy] [--range .1-.4] [--el 8]   contact sheets of the clips -> docs/shots/anim_<clip>.jpg (front three-quarter + side)
import { spawnSync } from 'node:child_process';
const [clips, ...rest] = process.argv.slice(2), r = spawnSync(process.env.BLENDER || '/Applications/Blender.app/Contents/MacOS/Blender', ['-b', '--factory-startup', '-P', 'blender/anims.py', '--', '--sheet', clips, ...rest], { encoding: 'utf8' }), o = r.stdout + r.stderr;
console.log(o.split('\n').filter(l => /^\[sheet|Error|Traceback|line \d/.test(l)).join('\n'));
