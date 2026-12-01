# 🗂️ 组件目录与部署路线

本仓库按「一台家用 / 实验室裸金属集群从零到可用」的思路组织。下面是每个组件的定位、依赖关系和推荐安装顺序。

> 实验环境约定：节点网段 `192.168.2.0/24`，NFS 服务器 `192.168.2.101`，LoadBalancer IP 池由 MetalLB 分配，内网域名统一用 `*.k8s.io`（写入 `/etc/hosts` 或内网 DNS）。

---

## 一、推荐部署顺序

```mermaid
flowchart LR
    A[CNI<br/>Flannel / Calico / Cilium] --> B[MetalLB<br/>LoadBalancer IP]
    B --> C[Traefik<br/>入口网关]
    C --> D[cert-manager<br/>TLS 证书]
    A --> E[存储<br/>local-path / NFS]
    D --> F[Rancher]
    E --> F
    D --> G[Harbor]
    E --> G
    D --> H[Prometheus + Grafana]
    E --> H
    E --> I[LunaTV 等自托管应用]
    C --> I
```

| 步骤 | 组件 | 目录 | 关键产出 |
| :-: | --- | --- | --- |
| 0 | CNI 网络插件 | [network/README.md](../network/README.md) | Pod 互通 |
| 1 | MetalLB | [network/metallb](../network/metallb) | `Service type=LoadBalancer` 拿到外部 IP |
| 2 | Traefik | [network/traefik](../network/traefik) | 80/443 入口、IngressRoute、Dashboard |
| 3 | cert-manager | [rancher/README.md](../rancher/README.md) · [network/traefik](../network/traefik) | Let's Encrypt 或私有 CA 签发证书 |
| 4 | 存储 | [storage/local-path-storage](../storage/local-path-storage) · [storage/nfs-provisioner](../storage/nfs-provisioner) | 默认 StorageClass |
| 5 | Rancher | [rancher](../rancher) | 图形化多集群管理 |
| 6 | Harbor | [apps/harbor](../apps/harbor) | 私有镜像仓库 |
| 7 | kube-prometheus-stack | [apps/prometheus](../apps/prometheus) | 指标、告警、Grafana 看板 |
| 8 | 自托管应用 | [apps/lunatv](../apps/lunatv) | 业务应用示范 |

---

## 二、分类目录

### 🌐 网络 Network

| 组件 | 解决的问题 | 本仓库内容 | 官方文档 |
| --- | --- | --- | --- |
| CNI 对比 | Pod 网络选型 | Flannel / Calico / Cilium / Weave / Kube-router / Istio 速查（[network/README.md](../network/README.md)） | — |
| MetalLB | 裸金属没有云 LB | L2 模式 IP 池 + 测试 Deployment | https://metallb.io |
| Traefik | 7 层入口、TLS | Helm values、路径路由、权重灰度、whoami 测试、自签证书 | https://doc.traefik.io/traefik/ |
| ingress-nginx | 经典 Ingress | 官方安装链接 | https://kubernetes.github.io/ingress-nginx/ |

### 💾 存储 Storage

| 组件 | 访问模式 | 适用场景 | 本仓库内容 |
| --- | --- | --- | --- |
| local-path-provisioner | RWO | 单节点、开发、性能敏感 | 部署清单 + PVC/Pod 测试 |
| NFS subdir provisioner | RWX | 多副本共享、家用 NAS | NFS 服务端脚本 + Helm 安装 + 验证输出 |
| 存储类型速查 | — | EmptyDir / HostPath / Ceph / Longhorn / OpenEBS 对比 | [storage/README.md](../storage/README.md) |

### 🧭 集群管理 Platform

| 组件 | 本仓库内容 |
| --- | --- |
| Rancher | 公网 Let's Encrypt 与内网私有 CA 两套流程、NFS StorageClass、Traefik IngressRoute、Helm values |

### 📦 镜像仓库 Registry

| 组件 | 本仓库内容 |
| --- | --- |
| Harbor | 自签 TLS、Helm values、IngressRoute、解除上传体积限制的 Traefik Middleware |

### 📈 可观测性 Observability

| 组件 | 本仓库内容 |
| --- | --- |
| kube-prometheus-stack | 分步安装指南、自定义 values、告警规则示例、Grafana IngressRoute |

### 🎬 自托管应用 Self-hosted

| 组件 | 本仓库内容 |
| --- | --- |
| LunaTV | 应用 + Kvrocks 存储、NFS PV/PVC、IngressRoute（`tv.k8s.io`） |

### 🧪 示例应用 Samples（上游收录）

这两个目录是上游项目的完整拷贝，保留原 LICENSE，便于离线练习：

| 目录 | 包含的示例 | 上游 |
| --- | --- | --- |
| [apps/kubernetes-sample-apps](../apps/kubernetes-sample-apps) | Bookinfo、Emojivoto、Podinfo、2048 小游戏、Online Boutique | https://github.com/digitalocean/kubernetes-sample-apps |
| [apps/alibabacloud-microservice-demo](../apps/alibabacloud-microservice-demo) | Dubbo、Spring Cloud Alibaba、Nacos、MSE、ARMS、GraalVM | https://github.com/aliyun/alibabacloud-microservice-demo |

---

## 三、内网域名一览

| 域名 | 服务 | 定义位置 |
| --- | --- | --- |
| `traefik.k8s.io` | Traefik Dashboard | [network/traefik](../network/traefik) |
| `rancher.k8s.io` | Rancher | [rancher](../rancher) |
| `harbor.k8s.io` | Harbor | [apps/harbor](../apps/harbor) |
| `grafana.k8s.io` | Grafana | [apps/prometheus](../apps/prometheus) |
| `tv.k8s.io` | LunaTV | [apps/lunatv](../apps/lunatv) |

```bash
# 把所有域名指向 Traefik 的 LoadBalancer IP（示例 192.168.2.200）
echo "192.168.2.200 traefik.k8s.io rancher.k8s.io harbor.k8s.io grafana.k8s.io tv.k8s.io" | sudo tee -a /etc/hosts
```

---

## 四、待补齐 Roadmap

- [ ] GitOps：Argo CD / Flux 管理本仓库清单
- [ ] 日志：Loki + Promtail 或 EFK
- [ ] 备份：Velero + MinIO
- [ ] 策略与安全：Kyverno、Trivy Operator
- [ ] 分布式存储实操：Longhorn
- [ ] Gateway API 版本的 Traefik 路由示例
- [ ] ingress-nginx 补齐本地实操清单
