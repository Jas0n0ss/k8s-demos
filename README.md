# k8s-demos（已合并到 K8s 学习手册）

本仓库的全部内容已合并到 **[k8s-handbook](https://github.com/Jas0n0ss/k8s-handbook)**，后续只在那里更新。本仓库已归档（只读）。

- 在线阅读：https://k8s-handbook.pages.dev
- 原站点 `jas0n0ss.github.io/k8s-demos` 的每个页面都会自动跳转到手册中的对应文章。
- 清单文件在手册仓库的 [`labs/`](https://github.com/Jas0n0ss/k8s-handbook/tree/main/labs) 目录。

## 内容去向

| 本仓库 | 手册文章 | 手册清单目录 |
| --- | --- | --- |
| `install/` | [集群部署工具](https://k8s-handbook.pages.dev/start/install/) | `labs/install/` |
| `ops/etcd-backup/` | [etcd 备份与恢复](https://k8s-handbook.pages.dev/start/etcd-backup) | `labs/ops/etcd-backup/` |
| `network/` | [网络方案速查](https://k8s-handbook.pages.dev/platform/network-quickref) | — |
| `network/metallb/` | [MetalLB](https://k8s-handbook.pages.dev/platform/metallb) | `labs/network/metallb/` |
| `network/traefik/` | [Traefik](https://k8s-handbook.pages.dev/platform/traefik) | `labs/network/traefik/` |
| `network/gateway-api/` | [Gateway API 实战](https://k8s-handbook.pages.dev/tech/gateway-api-lab) | `labs/network/gateway-api/` |
| `network/ingress-nginx/` | [ingress-nginx 迁移](https://k8s-handbook.pages.dev/platform/ingress-nginx-migration) | `labs/network/ingress-nginx/` |
| `storage/` | [存储方案速查](https://k8s-handbook.pages.dev/platform/storage-quickref) | — |
| `storage/local-path-storage/` | [local-path](https://k8s-handbook.pages.dev/platform/local-path) | `labs/storage/local-path/` |
| `storage/nfs-provisioner/` | [NFS provisioner](https://k8s-handbook.pages.dev/platform/nfs-provisioner) | `labs/storage/nfs-provisioner/` |
| `storage/longhorn/` | [Longhorn](https://k8s-handbook.pages.dev/platform/longhorn) | `labs/storage/longhorn/` |
| `backup/velero/` | [Velero](https://k8s-handbook.pages.dev/platform/velero) | `labs/backup/velero/` |
| `gitops/argocd/` | [Argo CD 实战](https://k8s-handbook.pages.dev/tech/argocd-lab) | `labs/gitops/argocd/` |
| `rancher/` | [Rancher](https://k8s-handbook.pages.dev/platform/rancher) | `labs/platform/rancher/` |
| `apps/harbor/` | [Harbor](https://k8s-handbook.pages.dev/platform/harbor) | `labs/platform/harbor/` |
| `apps/prometheus/` | [kube-prometheus-stack](https://k8s-handbook.pages.dev/platform/prometheus-stack) | `labs/observability/prometheus/` |
| `observability/loki/` | [Loki + Alloy](https://k8s-handbook.pages.dev/platform/loki-alloy) | `labs/observability/loki/` |
| `security/kyverno/` | [Kyverno 实战](https://k8s-handbook.pages.dev/tech/kyverno-lab) | `labs/security/kyverno/` |
| `security/trivy-operator/` | [Trivy Operator](https://k8s-handbook.pages.dev/tech/trivy-operator) | `labs/security/trivy-operator/` |
| `apps/lunatv/` | [LunaTV](https://k8s-handbook.pages.dev/delivery/lunatv) | `labs/apps/lunatv/` |
| `docs/` | [动手路线](https://k8s-handbook.pages.dev/start/hands-on-path)、[运维工具箱](https://k8s-handbook.pages.dev/appendix/ops-toolbox)、[周边大全](https://k8s-handbook.pages.dev/appendix/ecosystem) | — |

`apps/kubernetes-sample-apps/` 与 `apps/alibabacloud-microservice-demo/` 是上游项目的拷贝，未迁入手册，请直接使用上游仓库：
[digitalocean/kubernetes-sample-apps](https://github.com/digitalocean/kubernetes-sample-apps)、
[aliyun/alibabacloud-microservice-demo](https://github.com/aliyun/alibabacloud-microservice-demo)。
