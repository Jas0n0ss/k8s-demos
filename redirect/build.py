#!/usr/bin/env python3
"""生成 GitHub Pages 跳转页：旧站点每个页面跳到 k8s-handbook 的对应文章。"""
import html
from pathlib import Path

TARGET = 'https://k8s-handbook.pages.dev'
OUT = Path(__file__).parent / 'dist'

# 旧路由（相对 /k8s-demos/） -> 手册路由
ROUTES = {
    '': '/',
    'overview': '/',
    'docs/learning-path': '/start/hands-on-path',
    'docs/catalog': '/appendix/lab-environment',
    'docs/review': '/appendix/demos-review',
    'docs/stack': '/appendix/ops-toolbox',
    'docs/ecosystem': '/appendix/ecosystem',
    'docs/STATS': '/',
    'changelog': '/changelog',
    'install/': '/start/install/',
    'install/kubeadm/': '/start/install/kubeadm',
    'install/kubespray/': '/start/install/kubespray',
    'install/rke2/': '/start/install/rke2',
    'install/k3s/': '/start/install/k3s',
    'install/talos/': '/start/install/talos',
    'install/cluster-api/': '/start/install/cluster-api',
    'ops/etcd-backup/': '/start/etcd-backup',
    'network/': '/platform/network-quickref',
    'network/metallb/': '/platform/metallb',
    'network/traefik/': '/platform/traefik',
    'network/gateway-api/': '/tech/gateway-api-lab',
    'network/ingress-nginx/': '/platform/ingress-nginx-migration',
    'storage/': '/platform/storage-quickref',
    'storage/local-path-storage/': '/platform/local-path',
    'storage/nfs-provisioner/': '/platform/nfs-provisioner',
    'storage/longhorn/': '/platform/longhorn',
    'backup/velero/': '/platform/velero',
    'gitops/argocd/': '/tech/argocd-lab',
    'rancher/': '/platform/rancher',
    'apps/': '/part3',
    'apps/harbor/': '/platform/harbor',
    'apps/prometheus/': '/platform/prometheus-stack',
    'apps/lunatv/': '/delivery/lunatv',
    'observability/loki/': '/platform/loki-alloy',
    'security/kyverno/': '/tech/kyverno-lab',
    'security/trivy-operator/': '/tech/trivy-operator',
}

PAGE = '''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>已迁移到 K8s 学习手册</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<meta name="robots" content="noindex">
<script>location.replace({js} + location.hash)</script>
</head>
<body>
<p>本站已合并到 <a href="{url}">K8s 学习手册</a>，正在跳转…</p>
</body>
</html>
'''


def write(path, target):
    url = TARGET + target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE.format(url=html.escape(url), js=repr(url)), encoding='utf-8')


for old, new in ROUTES.items():
    if old == '' or old.endswith('/'):
        write(OUT / old / 'index.html', new)
    else:
        write(OUT / f'{old}.html', new)
        write(OUT / old / 'index.html', new)

# 其他未知路径统一跳到手册首页
write(OUT / '404.html', '/')
print(f'{len(ROUTES)} routes -> {OUT}')
