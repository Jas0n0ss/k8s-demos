# Longhorn：分布式块存储

Longhorn 把每个节点的本地磁盘组成分布式块存储，卷在多个节点上保留副本，节点挂了数据还在。相比 NFS 不存在单点，相比 local-path 支持 Pod 跨节点漂移，还自带快照、备份到 S3 和图形界面。

| 文件 | 说明 |
| --- | --- |
| `values.yaml` | 2 副本、不设为默认 StorageClass、数据目录 `/var/lib/longhorn` |
| `ingressroute.yaml` | BasicAuth + IngressRoute 暴露 `longhorn.k8s.io` |
| `test-pvc.yaml` | 测试 PVC 和 Pod |

## 与本仓库其他存储方案对比

| 方案 | 访问模式 | 高可用 | 快照 | 适用 |
| --- | --- | --- | --- | --- |
| local-path | RWO | 否，数据跟节点走 | 否 | 单节点、性能敏感、可丢数据 |
| NFS provisioner | RWX | 取决于 NFS 服务器 | 否 | 多 Pod 共享文件 |
| Longhorn | RWO（RWX 需额外的 share-manager） | 是，多副本 | 是 | 数据库、有状态应用 |

## 前置条件

每个节点都需要：

```bash
sudo yum install -y iscsi-initiator-utils nfs-utils cryptsetup device-mapper
```

```bash
sudo systemctl enable --now iscsid
```

Debian/Ubuntu 对应 `open-iscsi nfs-common`。安装前可用官方 CLI 做一次环境检查：

```bash
curl -sSfL -o longhornctl https://github.com/longhorn/cli/releases/latest/download/longhornctl-linux-amd64 && chmod +x longhornctl
```

```bash
./longhornctl check preflight
```

## 安装

```bash
helm repo add longhorn https://charts.longhorn.io && helm repo update
```

```bash
helm upgrade --install longhorn longhorn/longhorn -n longhorn-system --create-namespace -f values.yaml
```

```bash
kubectl -n longhorn-system get pods
```

修改 `ingressroute.yaml` 里的密码后：

```bash
kubectl apply -f ingressroute.yaml
```

浏览器打开 `http://longhorn.k8s.io`。

## 验证

```bash
kubectl apply -f test-pvc.yaml
```

```bash
kubectl -n lab get pvc longhorn-test-pvc
```

```bash
kubectl -n longhorn-system get volumes.longhorn.io
```

## 备份到 S3

Longhorn 可以把卷快照直接备份到 S3。复用 [backup/velero](../../backup/velero) 里的 SeaweedFS：在 UI 的 Settings → Backup Target 填 `s3://longhorn@us-east-1/`，并创建包含 `AWS_ACCESS_KEY_ID`、`AWS_SECRET_ACCESS_KEY`、`AWS_ENDPOINTS=http://seaweedfs.seaweedfs.svc.cluster.local:8333` 的 Secret 作为凭据（需先建好 `longhorn` 桶）。

官方文档：https://longhorn.io/docs/
