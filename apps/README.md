# 📦 Apps

| 目录 | 分类 | 访问地址 | 说明 |
| --- | --- | --- | --- |
| [harbor](harbor) | 镜像仓库 | `https://harbor.k8s.io` | Helm 安装 Harbor，自签 TLS，Traefik 上传中间件 |
| [prometheus](prometheus) | 可观测性 | `http://grafana.k8s.io` | kube-prometheus-stack + 告警规则 |
| [lunatv](lunatv) | 自托管应用 | `http://tv.k8s.io` | LunaTV + Kvrocks，数据落 NFS |
| [kubernetes-sample-apps](kubernetes-sample-apps) | 上游示例 | — | DigitalOcean 示例集（Bookinfo、Emojivoto、Podinfo、2048、Online Boutique） |
| [alibabacloud-microservice-demo](alibabacloud-microservice-demo) | 上游示例 | — | 阿里云微服务示例（Dubbo、Spring Cloud Alibaba、Nacos） |

前置依赖：Traefik（IngressRoute CRD）、可用的 StorageClass（`nfs-client` 或 `local-path`）。详见 [docs/catalog.md](../docs/catalog.md)。
