# etcd 备份与恢复

etcd 保存了集群的全部状态：所有 Deployment、Secret、RBAC、CRD 对象。控制面节点全部损坏时，只要有 etcd 快照就能把集群“原样”找回来。它和 [Velero](../../backup/velero) 互补：Velero 备份的是应用资源和 PV 数据，适合按命名空间恢复；etcd 快照是整个集群的时间点副本。

| 文件 | 说明 |
| --- | --- |
| `etcd-backup-cronjob.yaml` | kubeadm 集群：每 6 小时快照到 NFS，保留 14 份 |

RKE2、k3s、Talos 自带快照命令和定时任务，见各自的 [install](../../install) 文档。

## 定时快照

先确认镜像版本与集群 etcd 一致：

```bash
kubectl -n kube-system get pod -l component=etcd -o jsonpath='{..image}'
```

修改 `etcd-backup-cronjob.yaml` 中的镜像后：

```bash
kubectl apply -f etcd-backup-cronjob.yaml
```

立即触发一次测试：

```bash
kubectl -n kube-system create job --from=cronjob/etcd-backup etcd-backup-manual
```

```bash
kubectl -n kube-system logs job/etcd-backup-manual -c rotate
```

## 手动快照（在控制面节点上）

```bash
sudo ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key snapshot save /var/backups/etcd-$(date +%F).db
```

节点上没有 etcdctl 时，可以借用 etcd Pod：`kubectl -n kube-system exec etcd-<节点名> -- etcdctl ...`（证书路径相同）。

查看快照信息：

```bash
sudo etcdutl snapshot status /var/backups/etcd-2026-12-01.db -w table
```

## 恢复演练（kubeadm，单控制面示例）

恢复会把集群退回到快照时刻，之后创建的对象全部丢失。先在实验集群里练习。

1. 停止控制面（把静态 Pod 清单移走，kubelet 会停掉对应容器）：

```bash
sudo mkdir -p /etc/kubernetes/manifests.bak && sudo mv /etc/kubernetes/manifests/*.yaml /etc/kubernetes/manifests.bak/
```

2. 把快照恢复到新的数据目录：

```bash
sudo etcdutl snapshot restore /var/backups/etcd-2026-12-01.db --data-dir /var/lib/etcd-restore
```

3. 替换数据目录并恢复控制面：

```bash
sudo mv /var/lib/etcd /var/lib/etcd.old && sudo mv /var/lib/etcd-restore /var/lib/etcd
```

```bash
sudo mv /etc/kubernetes/manifests.bak/*.yaml /etc/kubernetes/manifests/
```

```bash
kubectl get nodes && kubectl get pods -A
```

多控制面集群需要在每个成员上用同一份快照、各自的 `--name` 和 `--initial-cluster` 参数恢复，步骤见 [官方文档](https://etcd.io/docs/latest/op-guide/recovery/)。

## 常用健康检查

```bash
kubectl -n kube-system exec etcd-cp-1 -- etcdctl --endpoints=https://127.0.0.1:2379 --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key endpoint status --cluster -w table
```

关注：每个成员的 `DB SIZE`（默认配额 2GB，接近时需要 `defrag`）、`IS LEADER` 是否稳定、`RAFT TERM` 是否频繁增长（说明在频繁选主）。

官方文档：https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/
