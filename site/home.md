---
layout: home

hero:
  name: K8s Demos
  text: 从裸金属到生产可用的 Kubernetes 实践
  tagline: 集群部署、网络、存储、备份、GitOps、可观测性与安全，每一步都有可以直接运行的清单和验证命令。
  actions:
    - theme: brand
      text: 学习路线
      link: /docs/learning-path
    - theme: alt
      text: 部署一个集群
      link: /install/
    - theme: alt
      text: GitHub
      link: https://github.com/Jas0n0ss/k8s-demos

features:
  - title: 集群部署
    details: kubeadm 手动搭建 3 控制面高可用，对比 Kubespray、RKE2、k3s、Talos 与 Cluster API。
    link: /install/
    linkText: 选择部署方式
  - title: 网络与入口
    details: CNI 选型、MetalLB 负载均衡、Traefik、Gateway API，以及 ingress-nginx 的退役迁移。
    link: /network/
    linkText: 网络指南
  - title: 存储与备份
    details: local-path、NFS、Longhorn 三种存储，Velero 应用备份与 etcd 快照恢复演练。
    link: /storage/
    linkText: 存储指南
  - title: GitOps 与平台
    details: Argo CD 以本仓库为事实来源，Rancher 多集群管理，Harbor 私有镜像仓库。
    link: /gitops/argocd/
    linkText: 了解 GitOps
  - title: 可观测性
    details: kube-prometheus-stack 指标与告警，Loki + Alloy 日志，统一在 Grafana 查看。
    link: /apps/prometheus/
    linkText: 监控与日志
  - title: 安全
    details: Kyverno 准入策略从 Audit 到 Enforce，Trivy Operator 持续扫描漏洞与配置。
    link: /security/kyverno/
    linkText: 策略与扫描
---
