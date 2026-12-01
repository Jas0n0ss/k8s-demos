# Loki + Alloy：集群日志

与 [apps/prometheus](../../apps/prometheus) 的指标监控配套，在同一个 Grafana 里查日志。

```mermaid
flowchart LR
    P[Pods 日志] --> A[Grafana Alloy]
    E[Kubernetes Events] --> A
    A -->|push| L[Loki 单体模式]
    L --> G[Grafana]
```

| 文件 | 说明 |
| --- | --- |
| `loki-values.yaml` | Loki 单体模式，文件系统存储，保留 7 天 |
| `alloy-values.yaml` | Alloy 采集 Pod 日志 + 集群事件 |
| `grafana-datasource.yaml` | 给 Grafana 自动添加 Loki 数据源 |

> Promtail 已在 2026 年初结束支持（EOL），这里直接使用官方替代品 Grafana Alloy。

## 安装

```bash
helm repo add grafana https://grafana.github.io/helm-charts && helm repo update
```

```bash
helm upgrade --install loki grafana/loki -n logging --create-namespace -f loki-values.yaml
```

```bash
helm upgrade --install alloy grafana/alloy -n logging -f alloy-values.yaml
```

```bash
kubectl apply -f grafana-datasource.yaml
```

```bash
kubectl -n logging get pods
```

## 查询示例（Grafana → Explore → Loki）

| 目的 | LogQL |
| --- | --- |
| 某命名空间全部日志 | `{namespace="apps"}` |
| Traefik 访问日志中的 5xx | `{namespace="kube-system", app="traefik"} \|= "\" 5"` |
| 错误关键字 | `{namespace=~".+"} \|~ "(?i)error\|panic"` |
| 每分钟错误数 | `sum by (namespace) (count_over_time({namespace=~".+"} \|~ "(?i)error" [1m]))` |
| 集群事件里的 Warning | `{job="kubernetes-events"} \|= "type=Warning"` |

## 说明

- 存储默认用 `local-path`：Loki 的 TSDB 索引放在 NFS 上会很慢。没有 local-path 时把 `storageClass` 改成 `nfs-client`。
- 日志量大或需要高可用时，改用 `SimpleScalable` 模式并接入 S3 兼容存储（可复用 [backup/velero](../../backup/velero) 里的 SeaweedFS）。

官方文档：https://grafana.com/docs/loki/latest/ · https://grafana.com/docs/alloy/latest/
