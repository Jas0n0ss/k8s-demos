# 仓库统计报告

> 本文件由 [`scripts/gen-stats.py`](../scripts/gen-stats.py) 自动生成，请勿手改。
> 每次推送到 `main` 时由 GitHub Actions 刷新。

## 总览

| 指标 | 原创实践 | 上游示例 |
| --- | ---: | ---: |
| 组件数 | 23 | 2 |
| 文件数 | 90 | 1255 |
| YAML 清单 | 57 | 182 |
| K8s 资源对象 | 123 | 274 |
| 资源类型（Kind） | 35 | 11 |
| 引用的 Helm 仓库 | 14 | 0 |

| 分类 | 组件 | 文件 | YAML | 资源对象 |
| --- | ---: | ---: | ---: | ---: |
| 集群部署 Install | 6 | 16 | 8 | 5 |
| 运维 Ops | 1 | 2 | 1 | 2 |
| 网络 Network | 4 | 21 | 14 | 64 |
| 存储 Storage | 3 | 11 | 7 | 19 |
| 备份 Backup | 1 | 3 | 2 | 6 |
| GitOps | 1 | 6 | 5 | 4 |
| 集群管理 Platform | 1 | 6 | 3 | 2 |
| 镜像仓库 Registry | 1 | 5 | 2 | 3 |
| 可观测性 Observability | 2 | 8 | 6 | 3 |
| 安全 Security | 2 | 8 | 6 | 4 |
| 自托管应用 Self-hosted | 1 | 4 | 3 | 11 |
| 示例应用 Samples（上游收录） | 2 | 1255 | 182 | 274 |

> 由 `scripts/gen-stats.py` 自动生成，详见 [STATS.md](STATS.md)。

## 组件明细

| 分类 | 组件 | 路径 | 来源 | 文件 | YAML | 脚本 | 文档 | 主要资源 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 集群部署 Install | **kubeadm** | [`install/kubeadm`](../install/kubeadm) | 原创 | 3 | 1 | 1 | 1 | InitConfiguration×1, ClusterConfiguration×1, KubeletConfiguration×1 |
| 集群部署 Install | **Kubespray** | [`install/kubespray`](../install/kubespray) | 原创 | 3 | 1 | 0 | 1 | — |
| 集群部署 Install | **RKE2** | [`install/rke2`](../install/rke2) | 原创 | 3 | 2 | 0 | 1 | — |
| 集群部署 Install | **k3s** | [`install/k3s`](../install/k3s) | 原创 | 2 | 1 | 0 | 1 | — |
| 集群部署 Install | **Talos** | [`install/talos`](../install/talos) | 原创 | 3 | 2 | 0 | 1 | Layer2VIPConfig×1 |
| 集群部署 Install | **Cluster API** | [`install/cluster-api`](../install/cluster-api) | 原创 | 2 | 1 | 0 | 1 | Cluster×1 |
| 运维 Ops | **etcd 备份** | [`ops/etcd-backup`](../ops/etcd-backup) | 原创 | 2 | 1 | 0 | 1 | PersistentVolumeClaim×1, CronJob×1 |
| 网络 Network | **MetalLB** | [`network/metallb`](../network/metallb) | 原创 | 4 | 3 | 0 | 1 | CustomResourceDefinition×8, Namespace×2, ServiceAccount×2, Role×2 |
| 网络 Network | **Traefik** | [`network/traefik`](../network/traefik) | 原创 | 11 | 7 | 1 | 1 | Deployment×7, Service×7, ConfigMap×3, Ingress×2 |
| 网络 Network | **Gateway API** | [`network/gateway-api`](../network/gateway-api) | 原创 | 3 | 2 | 0 | 1 | Deployment×2, Service×2, Namespace×1, HTTPRoute×1 |
| 网络 Network | **ingress-nginx** | [`network/ingress-nginx`](../network/ingress-nginx) | 原创 | 3 | 2 | 0 | 1 | Namespace×1, Deployment×1, Service×1, Ingress×1 |
| 存储 Storage | **local-path-provisioner** | [`storage/local-path-storage`](../storage/local-path-storage) | 原创 | 4 | 3 | 0 | 1 | Namespace×1, ServiceAccount×1, Role×1, ClusterRole×1 |
| 存储 Storage | **NFS subdir provisioner** | [`storage/nfs-provisioner`](../storage/nfs-provisioner) | 原创 | 3 | 1 | 1 | 1 | PersistentVolumeClaim×1, Pod×1 |
| 存储 Storage | **Longhorn** | [`storage/longhorn`](../storage/longhorn) | 原创 | 4 | 3 | 0 | 1 | Secret×1, Middleware×1, IngressRoute×1, Namespace×1 |
| 备份 Backup | **Velero + SeaweedFS** | [`backup/velero`](../backup/velero) | 原创 | 3 | 2 | 0 | 1 | Namespace×1, Secret×1, PersistentVolumeClaim×1, Deployment×1 |
| GitOps | **Argo CD** | [`gitops/argocd`](../gitops/argocd) | 原创 | 6 | 5 | 0 | 1 | Application×3, IngressRoute×1 |
| 集群管理 Platform | **Rancher** | [`rancher`](../rancher) | 原创 | 6 | 3 | 0 | 1 | ClusterIssuer×1, IngressRoute×1 |
| 镜像仓库 Registry | **Harbor** | [`apps/harbor`](../apps/harbor) | 原创 | 5 | 2 | 0 | 1 | IngressRoute×2, Middleware×1 |
| 可观测性 Observability | **kube-prometheus-stack** | [`apps/prometheus`](../apps/prometheus) | 原创 | 4 | 3 | 0 | 1 | PrometheusRule×1, IngressRoute×1 |
| 可观测性 Observability | **Loki + Alloy** | [`observability/loki`](../observability/loki) | 原创 | 4 | 3 | 0 | 1 | ConfigMap×1 |
| 安全 Security | **Kyverno** | [`security/kyverno`](../security/kyverno) | 原创 | 6 | 5 | 0 | 1 | ClusterPolicy×4 |
| 安全 Security | **Trivy Operator** | [`security/trivy-operator`](../security/trivy-operator) | 原创 | 2 | 1 | 0 | 1 | — |
| 自托管应用 Self-hosted | **LunaTV** | [`apps/lunatv`](../apps/lunatv) | 原创 | 4 | 3 | 0 | 1 | IngressRoute×2, PersistentVolume×2, PersistentVolumeClaim×2, Deployment×2 |
| 示例应用 Samples（上游收录） | **kubernetes-sample-apps** | [`apps/kubernetes-sample-apps`](../apps/kubernetes-sample-apps) | 上游 | 253 | 40 | 25 | 14 | Service×13, Deployment×13, Kustomization×9, Namespace×4 |
| 示例应用 Samples（上游收录） | **alibabacloud-microservice-demo** | [`apps/alibabacloud-microservice-demo`](../apps/alibabacloud-microservice-demo) | 上游 | 1002 | 142 | 57 | 11 | Deployment×141, Service×74, Ingress×11, CronHorizontalPodAutoscaler×4 |

## 原创实践：资源类型分布

| Kind | 数量 |
| --- | ---: |
| `Deployment` | 16 |
| `Service` | 15 |
| `IngressRoute` | 9 |
| `PersistentVolumeClaim` | 8 |
| `CustomResourceDefinition` | 8 |
| `Namespace` | 7 |
| `ConfigMap` | 6 |
| `Secret` | 4 |
| `ClusterPolicy` | 4 |
| `ServiceAccount` | 3 |
| `Role` | 3 |
| `ClusterRole` | 3 |
| `RoleBinding` | 3 |
| `ClusterRoleBinding` | 3 |
| `Ingress` | 3 |
| `PersistentVolume` | 3 |
| `Pod` | 3 |
| `Application` | 3 |
| `ClusterIssuer` | 2 |
| `Middleware` | 2 |
| `InitConfiguration` | 1 |
| `ClusterConfiguration` | 1 |
| `KubeletConfiguration` | 1 |
| `Layer2VIPConfig` | 1 |
| `Cluster` | 1 |
| `CronJob` | 1 |
| `DaemonSet` | 1 |
| `ValidatingWebhookConfiguration` | 1 |
| `IPAddressPool` | 1 |
| `L2Advertisement` | 1 |
| `TraefikService` | 1 |
| `HTTPRoute` | 1 |
| `StorageClass` | 1 |
| `Job` | 1 |
| `PrometheusRule` | 1 |

## 原创实践：引用的 Helm 仓库

| 仓库名 | 地址 |
| --- | --- |
| `aqua` | https://aquasecurity.github.io/helm-charts/ |
| `argo` | https://argoproj.github.io/argo-helm |
| `cilium` | https://helm.cilium.io/ |
| `grafana` | https://grafana.github.io/helm-charts |
| `harbor` | https://helm.goharbor.io |
| `ingress-nginx` | https://kubernetes.github.io/ingress-nginx |
| `jetstack` | https://charts.jetstack.io |
| `kyverno` | https://kyverno.github.io/kyverno/ |
| `longhorn` | https://charts.longhorn.io |
| `nfs-subdir-external-provisioner` | https://kubernetes-sigs.github.io/nfs-subdir-external-provisioner/ |
| `prometheus-community` | https://prometheus-community.github.io/helm-charts |
| `rancher-stable` | https://releases.rancher.com/server-charts/stable |
| `traefik` | https://traefik.github.io/charts |
| `vmware-tanzu` | https://vmware-tanzu.github.io/helm-charts |

## 原创实践：引用的容器镜像

- `amazon/aws-cli:2.43.0`
- `apache/kvrocks:2.17.0`
- `busybox`
- `busybox:1.36`
- `chrislusf/seaweedfs:4.56`
- `ghcr.io/moontechlab/lunatv:latest`
- `nginx:alpine`
- `nginx:stable-alpine`
- `quay.io/metallb/controller:v0.15.2`
- `quay.io/metallb/speaker:v0.15.2`
- `rancher/local-path-provisioner:v0.0.32`
- `registry.k8s.io/etcd:3.7.4-0`
- `traefik/whoami:v1.11.0`
- `velero/velero-plugin-for-aws:v1.14.5`

## 上游示例：资源类型 Top 15

| Kind | 数量 |
| --- | ---: |
| `Deployment` | 154 |
| `Service` | 87 |
| `Ingress` | 11 |
| `Kustomization` | 9 |
| `Namespace` | 4 |
| `CronHorizontalPodAutoscaler` | 4 |
| `ConfigMap` | 1 |
| `MseIngressConfig` | 1 |
| `IngressClass` | 1 |
| `AppDeployment` | 1 |
| `AppPackage` | 1 |

## 全仓库文件类型 Top 15

| 扩展名 | 数量 |
| --- | ---: |
| `.java` | 346 |
| `.yaml` | 220 |
| `(none)` | 140 |
| `.xml` | 109 |
| `.go` | 79 |
| `.properties` | 75 |
| `.sh` | 71 |
| `.md` | 48 |
| `.html` | 35 |
| `.svg` | 20 |
| `.jpg` | 20 |
| `.yml` | 19 |
| `.png` | 19 |
| `.mod` | 17 |
| `.sum` | 15 |

## 注意：仓库中的私钥文件

以下文件看起来是私钥。演示用自签证书可以保留，但**不要在任何真实环境复用**；生产环境请改用 cert-manager 或 Secret 管理工具生成。

- `apps/harbor/harbor.key`
- `network/traefik/tls.key`
- `rancher/rootCA.key`
