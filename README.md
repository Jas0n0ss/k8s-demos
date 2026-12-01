# Kubernetes 实践项目集合

从一台裸金属机器到可用的家用 / 实验室集群：网络、存储、备份、GitOps、监控日志、安全和应用，每一步都有能直接 `kubectl apply` 或 `helm install` 的清单和验证命令。

![Kubernetes](https://img.shields.io/badge/Kubernetes-1.30%2B-326CE5?logo=kubernetes&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-3%2B-0F1689?logo=helm&logoColor=white)
![Traefik](https://img.shields.io/badge/Ingress-Traefik%20%2B%20Gateway%20API-24A1C1?logo=traefikproxy&logoColor=white)
![Stats](https://github.com/Jas0n0ss/k8s-demos/actions/workflows/update-readme.yml/badge.svg)
![Site](https://github.com/Jas0n0ss/k8s-demos/actions/workflows/pages.yml/badge.svg)

在线阅读：**https://jas0n0ss.github.io/k8s-demos/**（带搜索、侧边栏和图表渲染）

---

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [学习路线](docs/learning-path.md) | 部署 → 理解 → 学习 → 掌握，四个阶段的练习和自测问题 |
| [组件目录与部署路线](docs/catalog.md) | 分类目录、依赖关系图、推荐安装顺序、内网域名、Roadmap |
| [生产级集群部署](install/README.md) | kubeadm、Kubespray、RKE2、k3s、Talos、Cluster API 对比与实操 |
| [周边技术栈](docs/stack.md) | Linux、运行时、配置管理、镜像交付、可观测性、安全、排障工具箱 |
| [K8s 周边大全](docs/ecosystem.md) | 命令行工具、krew 插件、可视化、集群小游戏、学习资源、认证、冷知识、周边 |
| [仓库统计报告](docs/STATS.md) | 按分类统计文件、资源对象、Helm 仓库、镜像（自动生成） |
| [网络指南](network/README.md) | CNI 选型对比、Ingress、MetalLB、Service Mesh |
| [存储指南](storage/README.md) | EmptyDir 到 Ceph / Longhorn / OpenEBS 全景对比 |
| [审查记录](docs/review.md) | 原有内容的问题清单与修正说明 |

---

## 分类目录

| 分类 | 组件 | 说明 |
| --- | --- | --- |
| 集群部署 | [kubeadm](install/kubeadm) | 官方工具手动搭建 3 控制面 HA，kube-vip 提供 VIP |
| | [Kubespray](install/kubespray) | Ansible 批量部署，扩缩容与升级 playbook |
| | [RKE2](install/rke2) / [k3s](install/k3s) | 单二进制发行版，内置 etcd 快照 |
| | [Talos](install/talos) / [Cluster API](install/cluster-api) | 不可变 OS；声明式集群生命周期 |
| 运维 | [etcd 备份](ops/etcd-backup) | 定时快照 CronJob 与恢复演练 |
| 网络 | [MetalLB](network/metallb) | 裸金属 LoadBalancer，L2 模式 IP 池 |
| | [Traefik](network/traefik) | 入口网关、IngressRoute、TLS、权重灰度 |
| | [Gateway API](network/gateway-api) | Traefik 实现的 HTTPRoute：路径、Header、权重、改写 |
| | [ingress-nginx](network/ingress-nginx) | 已退役，存量清单与迁移到 Gateway API 的指南 |
| 存储 | [local-path-provisioner](storage/local-path-storage) | 节点本地盘动态供给 |
| | [NFS subdir provisioner](storage/nfs-provisioner) | NFS 动态 StorageClass（RWX） |
| | [Longhorn](storage/longhorn) | 分布式块存储，多副本、快照、S3 备份 |
| 备份 | [Velero + SeaweedFS](backup/velero) | 资源与 PV 数据定时备份、恢复演练 |
| GitOps | [Argo CD](gitops/argocd) | App of Apps，以本仓库为事实来源 |
| 集群管理 | [Rancher](rancher) | Let's Encrypt / 私有 CA 两种安装方式 |
| 镜像仓库 | [Harbor](apps/harbor) | 私有 Registry + 大文件上传中间件 |
| 可观测性 | [kube-prometheus-stack](apps/prometheus) | Prometheus + Grafana + Alertmanager |
| | [Loki + Alloy](observability/loki) | 日志与集群事件采集，接入同一个 Grafana |
| 安全 | [Kyverno](security/kyverno) | 准入策略：禁止 latest、资源限制、特权容器 |
| | [Trivy Operator](security/trivy-operator) | 持续漏洞、配置、密钥、RBAC 扫描 |
| 自托管应用 | [LunaTV](apps/lunatv) | 影视应用 + Kvrocks + NFS 持久化 |
| 示例（上游） | [kubernetes-sample-apps](apps/kubernetes-sample-apps) | Bookinfo、Emojivoto、Podinfo、2048、Online Boutique |
| | [alibabacloud-microservice-demo](apps/alibabacloud-microservice-demo) | Dubbo、Spring Cloud Alibaba、Nacos、MSE |

---

## 快速开始

先选一种方式建好集群（见 [install](install/README.md)），再按顺序：CNI → MetalLB → Traefik → cert-manager → 存储 → 备份 → Argo CD → 平台与应用。完整依赖图见 [docs/catalog.md](docs/catalog.md)。

```bash
git clone https://github.com/Jas0n0ss/k8s-demos.git && cd k8s-demos
```

```bash
kubectl apply -f network/metallb/metallb-native.yaml
```

```bash
kubectl apply -f network/metallb/metallb.yml
```

```bash
helm repo add traefik https://traefik.github.io/charts && helm repo update
```

```bash
helm upgrade --install traefik traefik/traefik -n traefik-system --create-namespace -f network/traefik/values.yaml
```

```bash
kubectl apply -f storage/local-path-storage/local-path-storage.yaml
```

清单中的 IP（`192.168.2.x`）、域名（`*.k8s.io`）和 `ChangeMe` 开头的密码都是实验环境的值，请按自己的环境修改。

---

## 安全提示

仓库中的 `*.key` 均为实验用自签证书私钥，`ChangeMe` 开头的密码均为占位值，仅用于演示。不要在任何真实环境复用；生产环境请用 cert-manager 签发证书，用 Sealed Secrets / External Secrets 管理敏感数据。

## 贡献

新增组件时：

1. 放到对应分类目录，并附带 `README.md`（安装命令 + 验证输出）。
2. 在 [scripts/gen-stats.py](scripts/gen-stats.py) 的 `CATEGORIES` 中登记组件。
3. 在 [site/scripts/sync-content.mjs](site/scripts/sync-content.mjs) 的 `SECTIONS` 中加入页面，网站侧边栏才会显示。
4. 运行 `python3 scripts/gen-stats.py` 刷新统计，或推送后由 Actions 自动刷新。

本地预览网站：`cd site && npm install && npm run dev`。
