#!/usr/bin/env python3
"""生成仓库分类统计。

输出：
  - docs/STATS.md            完整统计报告
  - README.md 中 <!-- STATS:START --> ... <!-- STATS:END --> 之间的摘要（可选，没有标记则跳过）

只依赖标准库，CI 与本地都可直接运行：
    python3 scripts/gen-stats.py          # 写文件
    python3 scripts/gen-stats.py --check  # 只检查是否需要更新（CI 用）
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 分类配置：(分类 emoji+名称, [(组件名, 路径, 一句话说明, 来源)])
# 来源: "self" = 本仓库原创实践；"vendor" = 收录的上游示例
CATEGORIES = [
    ("集群部署 Install", [
        ("kubeadm", "install/kubeadm", "官方工具手动搭建 HA 集群", "self"),
        ("Kubespray", "install/kubespray", "Ansible 批量部署", "self"),
        ("RKE2", "install/rke2", "加固发行版", "self"),
        ("k3s", "install/k3s", "轻量发行版", "self"),
        ("Talos", "install/talos", "不可变 Kubernetes OS", "self"),
        ("Cluster API", "install/cluster-api", "声明式集群生命周期", "self"),
    ]),
    ("运维 Ops", [
        ("etcd 备份", "ops/etcd-backup", "定时快照与恢复演练", "self"),
    ]),
    ("网络 Network", [
        ("MetalLB", "network/metallb", "裸金属 LoadBalancer（L2 模式）", "self"),
        ("Traefik", "network/traefik", "Ingress / IngressRoute、TLS、灰度权重路由", "self"),
        ("Gateway API", "network/gateway-api", "Traefik 实现的 HTTPRoute 示例", "self"),
        ("ingress-nginx", "network/ingress-nginx", "已退役，存量清单与迁移指南", "self"),
    ]),
    ("存储 Storage", [
        ("local-path-provisioner", "storage/local-path-storage", "节点本地盘动态供给", "self"),
        ("NFS subdir provisioner", "storage/nfs-provisioner", "NFS 动态 StorageClass（RWX）", "self"),
        ("Longhorn", "storage/longhorn", "分布式块存储，多副本与快照", "self"),
    ]),
    ("备份 Backup", [
        ("Velero + SeaweedFS", "backup/velero", "资源与 PV 数据备份到 S3", "self"),
    ]),
    ("GitOps", [
        ("Argo CD", "gitops/argocd", "App of Apps，以本仓库为事实来源", "self"),
    ]),
    ("集群管理 Platform", [
        ("Rancher", "rancher", "多集群管理 + cert-manager 私有 CA", "self"),
    ]),
    ("镜像仓库 Registry", [
        ("Harbor", "apps/harbor", "私有镜像仓库 + Traefik 大文件上传中间件", "self"),
    ]),
    ("可观测性 Observability", [
        ("kube-prometheus-stack", "apps/prometheus", "Prometheus + Grafana + Alertmanager", "self"),
        ("Loki + Alloy", "observability/loki", "日志与集群事件采集", "self"),
    ]),
    ("安全 Security", [
        ("Kyverno", "security/kyverno", "准入策略即代码", "self"),
        ("Trivy Operator", "security/trivy-operator", "持续漏洞与配置扫描", "self"),
    ]),
    ("自托管应用 Self-hosted", [
        ("LunaTV", "apps/lunatv", "影视聚合应用 + Kvrocks + NFS 持久化", "self"),
    ]),
    ("示例应用 Samples（上游收录）", [
        ("kubernetes-sample-apps", "apps/kubernetes-sample-apps",
         "DigitalOcean 示例：bookinfo / emojivoto / podinfo / 2048 / online boutique", "vendor"),
        ("alibabacloud-microservice-demo", "apps/alibabacloud-microservice-demo",
         "阿里云微服务示例：Dubbo / Spring Cloud Alibaba / Nacos / MSE", "vendor"),
    ]),
]

YAML_EXT = {".yaml", ".yml"}
SCRIPT_EXT = {".sh", ".py"}
SECRET_EXT = {".key", ".pem"}
KIND_RE = re.compile(r"^kind:\s*([A-Za-z0-9]+)\s*$")
IMAGE_RE = re.compile(r"^\s*-?\s*image:\s*['\"]?([^\s'\"#]+)")
HELM_RE = re.compile(r"helm repo add\s+(\S+)\s+(https?://\S+)")


def iter_files(path: Path):
    for p in sorted(path.rglob("*")):
        if p.is_file() and ".git" not in p.parts and p.name != ".DS_Store":
            yield p


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def scan(path: Path) -> dict:
    s = {"files": 0, "yaml": 0, "scripts": 0, "docs": 0, "secrets": [],
         "kinds": Counter(), "images": set(), "helm": {}, "ext": Counter()}
    for p in iter_files(path):
        s["files"] += 1
        ext = p.suffix.lower() or "(none)"
        s["ext"][ext] += 1
        text = None
        if ext in YAML_EXT:
            s["yaml"] += 1
            text = read(p)
            for line in text.splitlines():
                m = KIND_RE.match(line)
                if m:
                    s["kinds"][m.group(1)] += 1
                m = IMAGE_RE.match(line)
                if m and "{{" not in m.group(1):
                    s["images"].add(m.group(1))
        elif ext in SCRIPT_EXT:
            s["scripts"] += 1
        elif ext == ".md":
            s["docs"] += 1
            text = read(p)
        elif ext in SECRET_EXT:
            s["secrets"].append(p.relative_to(ROOT).as_posix())
        if ext in {".md", ".sh"}:
            text = text if text is not None else read(p)
            for name, url in HELM_RE.findall(text):
                s["helm"][name] = url.rstrip("`")
    return s


def merge(total: dict, s: dict) -> None:
    for k in ("files", "yaml", "scripts", "docs"):
        total[k] += s[k]
    total["secrets"] += s["secrets"]
    total["kinds"].update(s["kinds"])
    total["images"] |= s["images"]
    total["helm"].update(s["helm"])
    total["ext"].update(s["ext"])


def empty() -> dict:
    return {"files": 0, "yaml": 0, "scripts": 0, "docs": 0, "secrets": [],
            "kinds": Counter(), "images": set(), "helm": {}, "ext": Counter()}


def build():
    rows, cat_rows = [], []
    self_total, vendor_total = empty(), empty()
    for cat, comps in CATEGORIES:
        cat_s = empty()
        for name, rel, desc, src in comps:
            s = scan(ROOT / rel)
            rows.append((cat, name, rel, desc, src, s))
            merge(cat_s, s)
            merge(self_total if src == "self" else vendor_total, s)
        cat_rows.append((cat, len(comps), cat_s))
    return rows, cat_rows, self_total, vendor_total


def fmt_kinds(c: Counter, n: int = 6) -> str:
    return ", ".join(f"{k}×{v}" for k, v in c.most_common(n)) or "—"


def render_summary(rows, cat_rows, self_t, vendor_t) -> str:
    n_self = sum(1 for r in rows if r[4] == "self")
    n_vendor = len(rows) - n_self
    out = [
        "| 指标 | 原创实践 | 上游示例 |",
        "| --- | ---: | ---: |",
        f"| 组件数 | {n_self} | {n_vendor} |",
        f"| 文件数 | {self_t['files']} | {vendor_t['files']} |",
        f"| YAML 清单 | {self_t['yaml']} | {vendor_t['yaml']} |",
        f"| K8s 资源对象 | {sum(self_t['kinds'].values())} | {sum(vendor_t['kinds'].values())} |",
        f"| 资源类型（Kind） | {len(self_t['kinds'])} | {len(vendor_t['kinds'])} |",
        f"| 引用的 Helm 仓库 | {len(self_t['helm'])} | {len(vendor_t['helm'])} |",
        "",
        "| 分类 | 组件 | 文件 | YAML | 资源对象 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for cat, n, s in cat_rows:
        out.append(f"| {cat} | {n} | {s['files']} | {s['yaml']} | {sum(s['kinds'].values())} |")
    out.append("")
    out.append("> 由 `scripts/gen-stats.py` 自动生成，详见 [docs/STATS.md](docs/STATS.md)。")
    return "\n".join(out)


def render_full(rows, cat_rows, self_t, vendor_t) -> str:
    out = ["# 仓库统计报告", "",
           "> 本文件由 [`scripts/gen-stats.py`](../scripts/gen-stats.py) 自动生成，请勿手改。",
           "> 每次推送到 `main` 时由 GitHub Actions 刷新。", "",
           "## 总览", "", render_summary(rows, cat_rows, self_t, vendor_t).replace("docs/STATS.md", "STATS.md"), "",
           "## 组件明细", "",
           "| 分类 | 组件 | 路径 | 来源 | 文件 | YAML | 脚本 | 文档 | 主要资源 |",
           "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |"]
    for cat, name, rel, desc, src, s in rows:
        src_label = "原创" if src == "self" else "上游"
        out.append(f"| {cat} | **{name}** | [`{rel}`](../{rel}) | {src_label} | {s['files']} | "
                   f"{s['yaml']} | {s['scripts']} | {s['docs']} | {fmt_kinds(s['kinds'], 4)} |")

    out += ["", "## 原创实践：资源类型分布", "",
            "| Kind | 数量 |", "| --- | ---: |"]
    for k, v in self_t["kinds"].most_common():
        out.append(f"| `{k}` | {v} |")

    out += ["", "## 原创实践：引用的 Helm 仓库", "", "| 仓库名 | 地址 |", "| --- | --- |"]
    for name, url in sorted(self_t["helm"].items()):
        out.append(f"| `{name}` | {url} |")

    out += ["", "## 原创实践：引用的容器镜像", ""]
    for img in sorted(self_t["images"]):
        out.append(f"- `{img}`")

    out += ["", "## 上游示例：资源类型 Top 15", "", "| Kind | 数量 |", "| --- | ---: |"]
    for k, v in vendor_t["kinds"].most_common(15):
        out.append(f"| `{k}` | {v} |")

    allx = self_t["ext"] + vendor_t["ext"]
    out += ["", "## 全仓库文件类型 Top 15", "", "| 扩展名 | 数量 |", "| --- | ---: |"]
    for k, v in allx.most_common(15):
        out.append(f"| `{k}` | {v} |")

    secrets = self_t["secrets"] + vendor_t["secrets"]
    if secrets:
        out += ["", "## 注意：仓库中的私钥文件", "",
                "以下文件看起来是私钥。演示用自签证书可以保留，但**不要在任何真实环境复用**；"
                "生产环境请改用 cert-manager 或 Secret 管理工具生成。", ""]
        out += [f"- `{p}`" for p in sorted(secrets)]
    out.append("")
    return "\n".join(out)


def main() -> int:
    check = "--check" in sys.argv
    rows, cat_rows, self_t, vendor_t = build()
    full = render_full(rows, cat_rows, self_t, vendor_t)
    summary = render_summary(rows, cat_rows, self_t, vendor_t)

    stats_path = ROOT / "docs" / "STATS.md"
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    new_readme = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->",
                        lambda m: f"<!-- STATS:START -->\n{summary}\n<!-- STATS:END -->",
                        readme, flags=re.S)

    old_full = stats_path.read_text(encoding="utf-8") if stats_path.exists() else ""
    changed = old_full != full or new_readme != readme
    if check:
        print("stats out of date" if changed else "stats up to date")
        return 1 if changed else 0
    stats_path.parent.mkdir(exist_ok=True)
    stats_path.write_text(full, encoding="utf-8")
    readme_path.write_text(new_readme, encoding="utf-8")
    print("updated" if changed else "no changes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
