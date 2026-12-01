# kube-prometheus-stack

一次装好 Prometheus Operator、Prometheus、Alertmanager、Grafana、node-exporter 和 kube-state-metrics。日志部分见 [Loki + Alloy](../../observability/loki)。

| 文件 | 说明 |
| --- | --- |
| `values.yaml` | 存储、保留时间、选择器、Grafana 配置 |
| `alert-rules.yaml` | 自定义告警：节点 CPU/内存/磁盘、Pod 重启与未就绪 |
| `ingressroute-grafana.yaml` | Traefik 暴露 `grafana.k8s.io` |

前置条件：Kubernetes 1.25+、Helm 3、可用的 StorageClass（默认 `nfs-client`，见 [nfs-provisioner](../../storage/nfs-provisioner)）。

## 安装

release 名请使用 `prometheus`，IngressRoute 指向的 Service 名 `prometheus-grafana` 由它决定。

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts && helm repo update
```

```bash
helm upgrade --install prometheus prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f values.yaml
```

```bash
kubectl apply -f alert-rules.yaml -f ingressroute-grafana.yaml
```

```bash
kubectl -n monitoring get pods
```

## 访问

| 组件 | 方式 |
| --- | --- |
| Grafana | `http://grafana.k8s.io`，默认账号 `admin` / `prom-operator`，首次登录后修改 |
| Prometheus | `kubectl -n monitoring port-forward svc/prometheus-kube-prometheus-prometheus 9090` |
| Alertmanager | `kubectl -n monitoring port-forward svc/prometheus-kube-prometheus-alertmanager 9093` |

## 验证告警规则已加载

```bash
kubectl -n monitoring port-forward svc/prometheus-kube-prometheus-prometheus 9090
```

浏览器打开 `http://localhost:9090/rules`，应能看到 `node-alerts` 和 `pod-alerts` 两组规则。

## 推荐看板

在 Grafana 中 Dashboards → Import，输入 ID：

| ID | 看板 |
| --- | --- |
| 1860 | Node Exporter Full |
| 15757 | Kubernetes / Views / Global |
| 15759 | Kubernetes / Views / Nodes |
| 15760 | Kubernetes / Views / Pods |

## 说明

- `values.yaml` 设置了 `*SelectorNilUsesHelmValues: false`，Prometheus 会加载所有命名空间的 PrometheusRule 和 ServiceMonitor。之前的 `alert-rules.yaml` 没有 `release` 标签，在 chart 默认配置下不会被加载。
- Prometheus 官方不支持把 TSDB 放在 NFS 上。新集群建议把 `storageClassName` 改为 `local-path` 或 `longhorn`；已有的 StatefulSet 不能直接改 StorageClass，需要迁移数据或重建。

## 卸载

```bash
helm uninstall prometheus -n monitoring
```

CRD 不会随 chart 删除，需要时手动清理：

```bash
kubectl get crd -o name | grep monitoring.coreos.com | xargs kubectl delete
```

官方文档：https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
