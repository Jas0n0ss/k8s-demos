# Trivy Operator：持续安全扫描

在集群里常驻运行 Trivy，自动扫描每个工作负载的镜像漏洞、配置问题、RBAC 风险和泄露的密钥，结果以 CRD 报告的形式保存，可以直接用 kubectl 查看，也能接入 Prometheus。

| 报告类型 | CRD | 内容 |
| --- | --- | --- |
| 镜像漏洞 | `vulnerabilityreports` | 每个容器镜像的 CVE |
| 配置审计 | `configauditreports` | 缺少 securityContext、以 root 运行等 |
| 密钥泄露 | `exposedsecretreports` | 镜像里打包进去的密钥、Token |
| RBAC 评估 | `rbacassessmentreports` | 权限过大的 Role / ClusterRole |
| 合规 | `clustercompliancereports` | CIS、NSA 等基线 |

## 安装

```bash
helm repo add aqua https://aquasecurity.github.io/helm-charts/ && helm repo update
```

```bash
helm upgrade --install trivy-operator aqua/trivy-operator -n trivy-system --create-namespace -f values.yaml
```

首次安装后 Operator 会为每个工作负载创建扫描 Job，几分钟后报告陆续生成。

## 查看报告

```bash
kubectl get vulnerabilityreports -A -o wide
```

```bash
kubectl get configauditreports -A -o wide
```

```bash
kubectl get exposedsecretreports -A
```

查看某个 Deployment 的高危漏洞明细：

```bash
kubectl -n apps get vulnerabilityreports -o json | jq -r '.items[].report.vulnerabilities[] | select(.severity=="CRITICAL") | [.vulnerabilityID, .resource, .installedVersion, .fixedVersion] | @tsv'
```

## Grafana 看板

`values.yaml` 已开启 ServiceMonitor，标签 `release: prometheus` 需要与 [apps/prometheus](../../apps/prometheus) 安装时的 release 名一致才会被抓取（如果你用的是 `my-prometheus`，改成对应名字）。之后在 grafana.com 的看板库搜索 “Trivy Operator” 导入社区看板，即可按命名空间、严重级别查看漏洞数。

## 与其他组件的配合

| 组件 | 配合方式 |
| --- | --- |
| Harbor | Harbor 自带 Trivy，推送镜像时扫描；Trivy Operator 扫描的是正在运行的镜像，两者互补 |
| Kyverno | Kyverno 拦截“写法不对”的资源，Trivy 发现“镜像里有洞”的资源 |

官方文档：https://aquasecurity.github.io/trivy-operator/latest/
