# 🎬 LunaTV

在集群中部署 LunaTV（镜像 `ghcr.io/moontechlab/lunatv`），使用 Apache Kvrocks 作为存储，数据通过 NFS 持久化，经 Traefik 暴露为 `tv.k8s.io`。

## 前置条件

- NFS 服务端 `192.168.2.101:/nfs`（见 [storage/nfs-provisioner](../../storage/nfs-provisioner)）
- Traefik 已安装（提供 `IngressRoute` CRD，见 [network/traefik](../../network/traefik)）

## 文件说明

| 文件 | 内容 |
| --- | --- |
| `moontv-core.yml` | 一体化清单：Kvrocks 的 PV/PVC（挂载 `/nfs`）+ Kvrocks 与 LunaTV 的 Deployment、Service + IngressRoute |
| `pv-pvc.yml` | 替代 PV/PVC，挂载子目录 `/nfs/kvrocks-data`（与 core 中的 PV/PVC 同名，二选一） |
| `IngressRoute.yml` | 单独的 IngressRoute（core 中已包含，便于单独修改域名） |

## 部署

```bash
kubectl create namespace apps
```

```bash
kubectl apply -f moontv-core.yml
```

```bash
kubectl get pod,svc,pvc -n apps
```

把 `tv.k8s.io` 指向 Traefik 的 LoadBalancer IP 后，浏览器访问 `http://tv.k8s.io`。
