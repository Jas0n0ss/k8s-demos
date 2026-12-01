# local-path-provisioner

Rancher 出品的轻量动态供给器：PVC 创建后，在 Pod 所在节点的 `/opt/local-path-provisioner` 下建一个目录作为卷。k3s 默认自带。

| 文件 | 说明 |
| --- | --- |
| `local-path-storage.yaml` | 官方清单（v0.0.32），创建 `local-path` StorageClass |
| `pvc.yaml` | 128Mi 测试 PVC |
| `pod.yaml` | 挂载该 PVC 的 nginx Pod |

## 安装

```bash
kubectl apply -f local-path-storage.yaml
```

可选：设为默认 StorageClass，未指定 `storageClassName` 的 PVC 都会用它：

```bash
kubectl patch storageclass local-path -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
```

## 验证

```bash
kubectl apply -f pvc.yaml -f pod.yaml
```

```bash
kubectl get pvc local-path-pvc
```

StorageClass 使用 `WaitForFirstConsumer`，PVC 会在 Pod 调度后才变为 `Bound`。

```bash
kubectl exec volume-test -- sh -c 'echo hello > /data/test && cat /data/test'
```

## 适用范围

| 优点 | 限制 |
| --- | --- |
| 本地盘性能，零依赖 | 数据只在一个节点上，节点故障即数据不可用 |
| 适合数据库、Loki、Prometheus 等对 IO 敏感的组件 | 只支持 `ReadWriteOnce`，Pod 不能漂移到其他节点 |
| 安装只需一个 YAML | 不限制容量，`storage` 请求值只是声明 |

需要高可用时改用 [Longhorn](../longhorn)，需要多 Pod 共享时用 [NFS](../nfs-provisioner)。

官方文档：https://github.com/rancher/local-path-provisioner
