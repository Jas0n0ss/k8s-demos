// 把仓库里分散的 README / 文档同步成 VitePress 内容目录，并重写链接：
//   - 指向已收录页面的链接 -> 站内路由
//   - 指向 YAML、脚本等文件的链接 -> GitHub 源文件
// 同时生成侧边栏和「更新动态」页面。
import fs from 'node:fs'
import path from 'node:path'
import { execSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const ROOT = path.resolve(SITE, '..')
const OUT = path.join(SITE, 'content')
const GEN = path.join(SITE, '.vitepress', 'generated')
const REPO = 'https://github.com/Jas0n0ss/k8s-demos'

// 侧边栏分组：[分组名, [源文件, 可选标题]]
const SECTIONS = [
  ['开始', [
    ['README.md', '项目概览'],
    ['docs/learning-path.md'],
    ['docs/catalog.md'],
    ['docs/review.md'],
  ]],
  ['集群部署', [
    ['install/README.md', '部署工具对比'],
    ['install/kubeadm/README.md', 'kubeadm'],
    ['install/kubespray/README.md', 'Kubespray'],
    ['install/rke2/README.md', 'RKE2'],
    ['install/k3s/README.md', 'k3s'],
    ['install/talos/README.md', 'Talos Linux'],
    ['install/cluster-api/README.md', 'Cluster API'],
  ]],
  ['网络', [
    ['network/README.md', '网络指南'],
    ['network/metallb/README.md', 'MetalLB'],
    ['network/traefik/README.md', 'Traefik'],
    ['network/gateway-api/README.md', 'Gateway API'],
    ['network/ingress-nginx/README.md', 'ingress-nginx'],
  ]],
  ['存储', [
    ['storage/README.md', '存储指南'],
    ['storage/local-path-storage/README.md', 'local-path'],
    ['storage/nfs-provisioner/README.md', 'NFS provisioner'],
    ['storage/longhorn/README.md', 'Longhorn'],
  ]],
  ['备份与运维', [
    ['backup/velero/README.md', 'Velero + SeaweedFS'],
    ['ops/etcd-backup/README.md', 'etcd 备份与恢复'],
  ]],
  ['GitOps 与平台', [
    ['gitops/argocd/README.md', 'Argo CD'],
    ['rancher/README.md', 'Rancher'],
    ['apps/harbor/README.md', 'Harbor'],
  ]],
  ['可观测性', [
    ['apps/prometheus/README.md', 'Prometheus + Grafana'],
    ['observability/loki/README.md', 'Loki + Alloy'],
  ]],
  ['安全', [
    ['security/kyverno/README.md', 'Kyverno'],
    ['security/trivy-operator/README.md', 'Trivy Operator'],
  ]],
  ['应用', [
    ['apps/README.md', '应用总览'],
    ['apps/lunatv/README.md', 'LunaTV'],
  ]],
  ['资料', [
    ['docs/stack.md'],
    ['docs/ecosystem.md'],
    ['docs/STATS.md'],
  ]],
]

// 源文件 -> 站内路由
function routeOf(src) {
  if (src === 'README.md') return '/overview'
  if (src.endsWith('/README.md')) return '/' + src.slice(0, -'README.md'.length)
  return '/' + src.replace(/\.md$/, '')
}

// 站内路由 -> 内容文件
function fileOf(route) {
  if (route.endsWith('/')) return path.join(OUT, route, 'index.md')
  return path.join(OUT, route + '.md')
}

const pages = new Map()
for (const [, items] of SECTIONS) for (const [src] of items) pages.set(src, routeOf(src))

function githubUrl(rel) {
  const abs = path.join(ROOT, rel)
  const kind = fs.existsSync(abs) && fs.statSync(abs).isDirectory() ? 'tree' : 'blob'
  return `${REPO}/${kind}/main/${rel}`
}

const warnings = []

function resolveLink(target, src) {
  if (/^(https?:|mailto:|#)/.test(target)) return target
  const [p, hash] = target.split('#')
  const rel = path.posix.normalize(path.posix.join(path.posix.dirname(src), p)).replace(/\/$/, '')
  const anchor = hash ? '#' + hash : ''
  if (pages.has(rel)) return pages.get(rel) + anchor
  if (pages.has(rel + '/README.md')) return pages.get(rel + '/README.md') + anchor
  if (rel === '.' || rel === '') return '/overview' + anchor
  if (fs.existsSync(path.join(ROOT, rel))) return githubUrl(rel) + anchor
  warnings.push(`${src}: 找不到链接目标 ${target}`)
  return target
}

// 只改写代码块之外的 markdown 链接
function rewrite(md, src) {
  const parts = md.split(/(^```[\s\S]*?^```)/m)
  return parts
    .map((part) =>
      part.startsWith('```')
        ? part
        : part.replace(/\]\(([^)\s]+)\)/g, (_, t) => `](${resolveLink(t, src)})`),
    )
    .join('')
}

function firstHeading(md) {
  const m = md.match(/^#\s+(.+)$/m)
  return m ? m[1].trim() : ''
}

fs.rmSync(OUT, { recursive: true, force: true })
fs.mkdirSync(OUT, { recursive: true })
fs.mkdirSync(GEN, { recursive: true })

const sidebar = []
for (const [group, items] of SECTIONS) {
  const links = []
  for (const [src, title] of items) {
    const abs = path.join(ROOT, src)
    if (!fs.existsSync(abs)) {
      warnings.push(`缺少源文件 ${src}`)
      continue
    }
    const raw = fs.readFileSync(abs, 'utf8')
    const route = pages.get(src)
    const front = `---\nsource: ${src}\n---\n\n`
    const out = fileOf(route)
    fs.mkdirSync(path.dirname(out), { recursive: true })
    fs.writeFileSync(out, front + rewrite(raw, src))
    links.push({ text: title || firstHeading(raw) || src, link: route })
  }
  sidebar.push({ text: group, collapsed: false, items: links })
}
sidebar.push({ text: '更新动态', items: [{ text: '最近更新', link: '/changelog' }] })
fs.writeFileSync(path.join(GEN, 'sidebar.json'), JSON.stringify(sidebar, null, 2))

// 首页与静态资源
fs.copyFileSync(path.join(SITE, 'home.md'), path.join(OUT, 'index.md'))
fs.cpSync(path.join(SITE, 'public'), path.join(OUT, 'public'), { recursive: true })

// 更新动态：按日期汇总提交记录（跳过机器人提交）
let log = ''
try {
  log = execSync('git log --no-merges --date=short --pretty=format:%ad%x09%an%x09%s -n 200', { cwd: ROOT }).toString()
} catch {
  warnings.push('无法读取 git log，更新动态为空')
}
const byDate = new Map()
for (const line of log.split('\n').filter(Boolean)) {
  const [date, author, subject] = line.split('\t')
  if (/\[skip ci\]/.test(subject) || /github-actions/.test(author)) continue
  if (!byDate.has(date)) byDate.set(date, [])
  byDate.get(date).push(subject)
}
let changelog = '---\noutline: false\n---\n\n# 更新动态\n\n仓库的提交记录，按日期汇总。完整历史见 [GitHub](' + REPO + '/commits/main)。\n\n'
for (const [date, subjects] of byDate) {
  changelog += `## ${date}\n\n` + subjects.map((s) => `- ${s.replace(/</g, '&lt;')}`).join('\n') + '\n\n'
}
fs.writeFileSync(path.join(OUT, 'changelog.md'), changelog)

const count = [...pages.keys()].length
console.log(`synced ${count} pages -> ${path.relative(ROOT, OUT)}`)
if (warnings.length) {
  console.warn(warnings.map((w) => '  warn: ' + w).join('\n'))
  if (process.env.STRICT_LINKS) process.exit(1)
}
