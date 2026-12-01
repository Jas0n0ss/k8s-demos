# Velero + SeaweedFS：备份与恢复

Velero 把 Kubernetes 资源清单和 PV 数据备份到 S3 兼容存储，支持定时备份、整命名空间恢复和跨集群迁移。

```mermaid
flowchart LR
    V[Velero] -->|资源清单| S[(SeaweedFS S3<br/>bucket: velero)]
    N[node-agent / Kopia] -->|PV 文件数据| S
    S -->|restore| C[同集群或新集群]
```

| 文件 | 说明 |
| --- | --- |
| `seaweedfs.yaml` | 单节点 SeaweedFS S3 服务 + 自动建桶 Job |
| `velero-values.yaml` | Velero Helm values：S3 后端、文件系统备份、定时任务 |

> 为什么不是 MinIO：MinIO 社区版已停止在 Docker Hub 发布镜像，这里换成同样提供 S3 接口的 SeaweedFS。如果你已有 NAS 自带的 S3 服务或云对象存储，直接改 `s3Url` 即可。

## 安装

1. 修改两个文件里的 `ChangeMe-velero-secret`，保持一致。

2. 部署 S3 存储并建桶：

```bash
kubectl apply -f seaweedfs.yaml
```

```bash
kubectl -n seaweedfs logs job/create-velero-bucket
```

3. 安装 Velero：

```bash
helm repo add vmware-tanzu https://vmware-tanzu.github.io/helm-charts && helm repo update
```

```bash
helm upgrade --install velero vmware-tanzu/velero -n velero --create-namespace -f velero-values.yaml
```

```bash
kubectl -n velero get backupstoragelocation
```

`PHASE` 显示 `Available` 说明 Velero 已连上 S3。

## 日常操作

```bash
brew install velero
```

```bash
velero backup create apps-manual --include-namespaces apps --wait
```

```bash
velero backup describe apps-manual --details
```

```bash
velero schedule get
```

## 恢复演练

建议定期演练，确认备份真的能用：

```bash
kubectl delete namespace apps
```

```bash
velero restore create --from-backup apps-manual --wait
```

```bash
kubectl -n apps get pods,pvc
```

恢复到另一个命名空间做对比验证：

```bash
velero restore create apps-verify --from-backup apps-manual --namespace-mappings apps:apps-verify
```

## 注意事项

| 项目 | 说明 |
| --- | --- |
| 备份位置 | 示例中 SeaweedFS 数据也在 NFS 上，NFS 坏了备份一起丢。真正的灾备要放到集群和 NAS 之外 |
| PV 数据 | 通过 node-agent 读取 Pod 挂载目录做文件级备份，数据库类应用建议先用应用自身工具导出 |
| 版本匹配 | Velero 与 `velero-plugin-for-aws` 必须按兼容表搭配，升级时两个一起改 |
| kubelet 目录 | kubeadm、k3s、RKE2 默认都是 `/var/lib/kubelet`；MicroK8s 等自定义目录的发行版需修改 `nodeAgent.podVolumePath` |

官方文档：https://velero.io/docs/
