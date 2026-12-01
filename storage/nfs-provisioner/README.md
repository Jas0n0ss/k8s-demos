# NFS subdir external provisioner

用一台 NFS 服务器为集群提供动态 StorageClass：每个 PVC 在 NFS 共享下自动创建一个子目录，支持 `ReadWriteMany`。

| 文件 | 说明 |
| --- | --- |
| `setup-nfs.sh` | 在 NFS 服务器上安装并导出共享目录 |
| `test-nfs.yaml` | RWX PVC + 持续写文件的测试 Pod |

参考：https://github.com/kubernetes-sigs/nfs-subdir-external-provisioner

## 1. 搭建 NFS 服务端

在 NFS 服务器（示例 `192.168.2.101`）上执行：

```bash
sudo ./setup-nfs.sh /nfs 192.168.2.0/24
```

```bash
exportfs -v
```

所有 Kubernetes 节点也要安装 NFS 客户端（RHEL 系 `nfs-utils`，Debian 系 `nfs-common`），否则 Pod 挂载会失败：

```bash
sudo dnf install -y nfs-utils
```

## 2. 安装 provisioner

```bash
helm repo add nfs-subdir-external-provisioner https://kubernetes-sigs.github.io/nfs-subdir-external-provisioner/ && helm repo update
```

```bash
helm upgrade --install nfs-provisioner nfs-subdir-external-provisioner/nfs-subdir-external-provisioner -n kube-system --set nfs.server=192.168.2.101 --set nfs.path=/nfs
```

chart 会创建名为 `nfs-client` 的 StorageClass，本仓库的 Harbor、Prometheus、LunaTV 都引用这个名字。

## 3. 验证

```bash
kubectl create namespace lab
```

```bash
kubectl apply -f test-nfs.yaml
```

```bash
kubectl get pvc -n lab
```

实际输出示例：

```text
NAME           STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   AGE
test-nfs-pvc   Bound    pvc-6d4b21e4-39cc-48f6-a5d3-9cd7e8920609   1Gi        RWX            nfs-client     82s
```

在 NFS 服务器上可以看到自动创建的子目录：

```text
[root@master-01 ~]# ll /nfs/
drwxrwxrwx 2 root root 22 Nov 18 22:37 lab-test-nfs-pvc-pvc-6d4b21e4-39cc-48f6-a5d3-9cd7e8920609
```

## 卸载

```bash
helm uninstall nfs-provisioner -n kube-system
```

## 注意

- NFS 适合共享文件，不适合数据库：PostgreSQL、Prometheus TSDB、Loki 索引放在 NFS 上容易出现锁和性能问题，优先用 [local-path](../local-path-storage) 或 [Longhorn](../longhorn)。
- `no_root_squash` 方便实验，但意味着客户端 root 等同于服务端 root；生产环境请收紧导出参数。
- 默认 `reclaimPolicy: Delete`，删除 PVC 会把子目录归档为 `archived-*`（chart 的 `archiveOnDelete` 默认开启）。
