# ☸️ Kubernetes 实践项目集合

> 从一台裸金属机器到可用的家用 / 实验室集群：网络、存储、集群管理、镜像仓库、监控和应用，每一步都有能直接 `kubectl apply` 的清单和真实输出。

![Kubernetes](https://img.shields.io/badge/Kubernetes-1.28%2B-326CE5?logo=kubernetes&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-3-0F1689?logo=helm&logoColor=white)
![Traefik](https://img.shields.io/badge/Ingress-Traefik-24A1C1?logo=traefikproxy&logoColor=white)
![Stats](https://github.com/Jas0n0ss/k8s-demos/actions/workflows/update-readme.yml/badge.svg)

---

## 📚 文档导航

| 文档 | 内容 |
| --- | --- |
| [🗂️ 组件目录与部署路线](docs/catalog.md) | 分类目录、依赖关系图、推荐安装顺序、内网域名、Roadmap |
| [🎡 K8s 好玩周边大全](docs/ecosystem.md) | 命令行神器、krew 插件、可视化、集群小游戏、学习资源、认证、冷知识、周边 |
| [📊 仓库统计报告](docs/STATS.md) | 按分类统计文件、资源对象、Helm 仓库、镜像（自动生成） |
| [🌐 网络指南](network/README.md) | CNI 选型对比、Ingress、MetalLB、Service Mesh |
| [💾 存储指南](storage/README.md) | EmptyDir 到 Ceph / Longhorn / OpenEBS 全景对比 |

---

## 🧩 分类目录

| 分类 | 组件 | 说明 |
| --- | --- | --- |
| 🌐 网络 | [MetalLB](network/metallb) | 裸金属 LoadBalancer，L2 模式 IP 池 |
| | [Traefik](network/traefik) | 入口网关、IngressRoute、TLS、权重灰度 |
| | [ingress-nginx](network/ingress-nginx) | 经典 NGINX Ingress |
| 💾 存储 | [local-path-provisioner](storage/local-path-storage) | 节点本地盘动态供给 |
| | [NFS subdir provisioner](storage/nfs-provisioner) | NFS 动态 StorageClass（RWX） |
| 🧭 集群管理 | [Rancher](rancher) | Let's Encrypt / 私有 CA 两种安装方式 |
| 📦 镜像仓库 | [Harbor](apps/harbor) | 私有 Registry + 大文件上传中间件 |
| 📈 可观测性 | [kube-prometheus-stack](apps/prometheus) | Prometheus + Grafana + Alertmanager |
| 🎬 自托管应用 | [LunaTV](apps/lunatv) | 影视应用 + Kvrocks + NFS 持久化 |
| 🧪 示例（上游） | [kubernetes-sample-apps](apps/kubernetes-sample-apps) | Bookinfo、Emojivoto、Podinfo、2048、Online Boutique |
| | [alibabacloud-microservice-demo](apps/alibabacloud-microservice-demo) | Dubbo、Spring Cloud Alibaba、Nacos、MSE |

---

## 🚀 快速开始

推荐顺序：**CNI → MetalLB → Traefik → cert-manager → 存储 → 平台与应用**。完整依赖图见 [docs/catalog.md](docs/catalog.md)。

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
helm upgrade --install traefik traefik/traefik -n kube-system -f network/traefik/values.yaml
```

```bash
kubectl apply -f storage/local-path-storage/local-path-storage.yaml
```

> 清单中的 IP（`192.168.2.x`）和域名（`*.k8s.io`）是实验环境的值，请按自己的网络修改。

---

## 📊 统计概览

<!-- STATS:START -->
| 指标 | 原创实践 | 上游示例 |
| --- | ---: | ---: |
| 组件数 | 9 | 2 |
| 文件数 | 48 | 1255 |
| YAML 清单 | 29 | 182 |
| K8s 资源对象 | 85 | 274 |
| 资源类型（Kind） | 25 | 11 |
| 引用的 Helm 仓库 | 7 | 0 |

| 分类 | 组件 | 文件 | YAML | 资源对象 |
| --- | ---: | ---: | ---: | ---: |
| 🌐 网络 Network | 3 | 16 | 10 | 54 |
| 💾 存储 Storage | 2 | 7 | 4 | 13 |
| 🧭 集群管理 Platform | 1 | 10 | 6 | 4 |
| 📦 镜像仓库 Registry | 1 | 6 | 3 | 2 |
| 📈 可观测性 Observability | 1 | 5 | 3 | 2 |
| 🎬 自托管应用 Self-hosted | 1 | 4 | 3 | 10 |
| 🧪 示例应用 Samples（上游收录） | 2 | 1255 | 182 | 274 |

> 由 `scripts/gen-stats.py` 自动生成，详见 [docs/STATS.md](docs/STATS.md)。
<!-- STATS:END -->

---

## 🗺️ 目录结构

```text
k8s-demos/
├── docs/                  # 目录、周边大全、统计报告
├── network/               # MetalLB、Traefik、ingress-nginx、CNI 指南
├── storage/               # local-path、NFS provisioner、存储指南
├── rancher/               # Rancher 安装（公网 / 私有 CA）
├── apps/
│   ├── harbor/            # 私有镜像仓库
│   ├── prometheus/        # 监控告警
│   ├── lunatv/            # 自托管应用
│   ├── kubernetes-sample-apps/          # 上游示例
│   └── alibabacloud-microservice-demo/  # 上游示例
└── scripts/gen-stats.py   # 统计生成脚本（CI 自动运行）
```

---

## ⚠️ 安全提示

仓库中的 `*.key` 均为实验用自签证书私钥，仅用于演示。**不要在任何真实环境复用**；生产环境请用 cert-manager 签发证书，或用 Sealed Secrets / External Secrets 管理敏感数据。

## 🤝 贡献

新增组件时：

1. 放到对应分类目录，并附带 `README.md`（安装命令 + 验证输出）。
2. 在 [scripts/gen-stats.py](scripts/gen-stats.py) 的 `CATEGORIES` 中登记组件。
3. 运行 `python3 scripts/gen-stats.py` 刷新统计，或推送后由 Actions 自动刷新。
