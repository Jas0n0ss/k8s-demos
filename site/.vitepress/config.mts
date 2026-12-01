import { defineConfig } from 'vitepress'
import sidebar from './generated/sidebar.json'

const REPO = 'https://github.com/Jas0n0ss/k8s-demos'
const BASE = process.env.SITE_BASE || '/k8s-demos/'

// 与 GitHub 相同的标题锚点规则，保证仓库里写的 #锚点 在网站上同样有效
function githubSlug(s: string): string {
  return s
    .trim()
    .toLowerCase()
    .replace(/[^\p{L}\p{M}\p{N}\p{Pc}\- ]/gu, '')
    .replace(/ /g, '-')
}

// ```mermaid 代码块交给客户端组件渲染
function mermaidFence(md: any) {
  const fence = md.renderer.rules.fence.bind(md.renderer.rules)
  md.renderer.rules.fence = (tokens: any, idx: number, options: any, env: any, self: any) => {
    const token = tokens[idx]
    if (token.info.trim() === 'mermaid') {
      return `<Mermaid code="${encodeURIComponent(token.content)}" />`
    }
    return fence(tokens, idx, options, env, self)
  }
}

export default defineConfig({
  lang: 'zh-CN',
  title: 'K8s Demos',
  description: '从裸金属到生产可用的 Kubernetes 实践：部署、网络、存储、备份、GitOps、可观测性与安全',
  base: BASE,
  srcDir: 'content',
  cleanUrls: true,
  lastUpdated: false,
  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: `${BASE}logo.svg` }],
    ['meta', { name: 'theme-color', content: '#326ce5' }],
  ],
  markdown: {
    anchor: { slugify: githubSlug },
    config: (md) => mermaidFence(md),
    lineNumbers: false,
  },
  themeConfig: {
    logo: '/logo.svg',
    nav: [
      { text: '学习路线', link: '/docs/learning-path' },
      { text: '集群部署', link: '/install/' },
      { text: '组件目录', link: '/docs/catalog' },
      { text: '周边', items: [
        { text: '周边技术栈', link: '/docs/stack' },
        { text: 'K8s 周边大全', link: '/docs/ecosystem' },
        { text: '仓库统计', link: '/docs/STATS' },
        { text: '更新动态', link: '/changelog' },
      ] },
    ],
    sidebar,
    outline: { level: [2, 3], label: '本页目录' },
    socialLinks: [{ icon: 'github', link: REPO }],
    editLink: {
      // 该函数会被序列化到浏览器端，不能引用外部变量
      pattern: ({ frontmatter }) => `https://github.com/Jas0n0ss/k8s-demos/edit/main/${frontmatter.source ?? ''}`,
      text: '在 GitHub 上编辑此页',
    },
    search: {
      provider: 'local',
      options: {
        miniSearch: {
          options: {
            // 中文没有空格分词，用浏览器内置的 Intl.Segmenter 切词
            tokenize: (text: string) => {
              const seg = new Intl.Segmenter('zh-CN', { granularity: 'word' })
              return Array.from(seg.segment(text))
                .filter((s) => s.isWordLike)
                .map((s) => s.segment)
            },
          },
        },
        translations: {
          button: { buttonText: '搜索', buttonAriaLabel: '搜索' },
          modal: {
            noResultsText: '没有找到相关结果',
            resetButtonTitle: '清除',
            footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' },
          },
        },
      },
    },
    docFooter: { prev: '上一篇', next: '下一篇' },
    darkModeSwitchLabel: '外观',
    sidebarMenuLabel: '目录',
    returnToTopLabel: '回到顶部',
    footer: {
      message: '示例中的 IP、域名和 ChangeMe 密码均为实验环境的值。',
      copyright: 'k8s-demos',
    },
  },
})
