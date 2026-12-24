// Keep Taste's browser artifacts out of the target project. No package install needed.
import {existsSync, mkdtempSync, realpathSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'

const usage = 'node check-layout.mjs <本地 HTML 或回环 URL> [--kind site|dashboard|product|software|portfolio|place] [--mobile|--quick|--edges|--at 375x812] [--task steps.json] [--against report.json] [--full]'
const [page, ...rest] = process.argv.slice(2)
function stop(message) { console.error(message); process.exit(2) }
if (page === '--help') { console.log(usage); process.exit(0) }
if (!page || page.startsWith('-')) stop(usage)
const look = fileURLToPath(new URL('../../design-taste-frontend/scripts/look.mjs', import.meta.url))
if (!existsSync(look)) stop('找不到同级的 design-taste-frontend/scripts/look.mjs')
const remote = /^[a-z][a-z0-9+.-]*:/i.test(page)
if (remote) {
  const u = URL.parse(page)
  if (!u || !['http:', 'https:'].includes(u.protocol) || u.username || u.password ||
      !['localhost', '127.0.0.1', '[::1]'].includes(u.hostname)) stop('仅接受本地 HTML 或回环地址')
} else if (!/\.html?$/i.test(page) || !existsSync(page)) stop('找不到本地 HTML 文件')
const args = [look, remote ? page : resolve(page)]
const mobile = rest.includes('--mobile')
if (mobile && rest.some(x => ['--quick','--edges','--at'].includes(x))) stop(usage)
for (let i=0; i<rest.length; i++) {
  const key = rest[i]
  if (key === '--mobile') continue
  args.push(key)
  if (['--quick','--edges','--full'].includes(key)) continue
  const pathArg = ['--task','--against'].includes(key)
  if (!pathArg && !['--at','--kind'].includes(key)) stop(usage)
  const val = rest[++i]
  if (!val || val.startsWith('-')) stop(usage)
  if (key === '--task' && remote) stop('交互脚本仅用于可信的离线 HTML')
  if (pathArg && !existsSync(val)) stop('未找到输入文件 '+val)
  args.push(pathArg ? resolve(val) : val)
}
const sizes = mobile ? ['320', '375x667', '390', '430x932', '844x390'] : [null]
let status = 0
for (const size of sizes) {
  const cwd = mkdtempSync(join(realpathSync(tmpdir()), 'frontend-check-'))
  if (size) console.log('Web 视口', size)
  const result = spawnSync(process.execPath, size ? [...args, '--at', size] : args,
    {cwd, stdio: 'inherit'})
  const report = join(cwd, '.taste-skill', 'look', 'report.json')
  const ready = existsSync(report)
  if (ready) console.log('检查报告 ' + report)
  else console.error(result.error?.message || '没有生成检查报告')
  status = Math.max(status, ready ? (result.status ?? 2) : 2)
  if (status >= 2) break
}
process.exitCode = status
