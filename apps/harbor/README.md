# Harbor

私有镜像仓库。Harbor 自带的 nginx 以 ClusterIP 暴露，Traefik 负责 TLS 和域名 `harbor.k8s.io`。

| 文件 | 说明 |
| --- | --- |
| `values.yml` | Helm values：`expose.type: clusterIP`、NFS 持久化、关闭内置 Trivy |
| `ingressroute-core.yaml` | HTTPS IngressRoute + HTTP 跳转 HTTPS |
| `harbor.crt` / `harbor.key` | 演示用自签证书，**请自己重新生成** |

## 安装

1. 生成自签证书（带 SAN，新版 Docker/containerd 不再接受只有 CN 的证书）：

```bash
openssl req -x509 -nodes -days 3650 -newkey rsa:4096 -keyout harbor.key -out harbor.crt -subj "/CN=harbor.k8s.io" -addext "subjectAltName=DNS:harbor.k8s.io"
```

```bash
kubectl create namespace harbor
```

```bash
kubectl -n harbor create secret tls harbor-tls --cert=harbor.crt --key=harbor.key
```

2. 修改 `values.yml` 中的 `harborAdminPassword`，然后安装：

```bash
helm repo add harbor https://helm.goharbor.io && helm repo update
```

```bash
helm upgrade --install harbor harbor/harbor -n harbor -f values.yml
```

```bash
kubectl apply -f ingressroute-core.yaml
```

```bash
kubectl -n harbor get pods,svc
```

## 推送镜像

客户端需要信任自签证书。Docker：

```bash
sudo mkdir -p /etc/docker/certs.d/harbor.k8s.io && sudo cp harbor.crt /etc/docker/certs.d/harbor.k8s.io/ca.crt
```

```bash
docker login harbor.k8s.io -u admin
```

```bash
docker tag busybox:1.36 harbor.k8s.io/library/busybox:1.36 && docker push harbor.k8s.io/library/busybox:1.36
```

集群节点（containerd）拉取时同样要信任该证书，把 `harbor.crt` 放到 `/etc/containerd/certs.d/harbor.k8s.io/ca.crt`。

## 说明

- **上传大镜像**：Traefik 默认不限制请求体大小，不需要额外中间件。之前的 buffering 中间件会把整个镜像层先缓存在内存或磁盘里，反而拖慢上传，已移除。
- **数据库放在 NFS 上**：内置 PostgreSQL 在 NFS 上可能遇到锁和权限问题（`values.yml` 中的 initContainer 和延长的探针就是在绕这个问题）。条件允许时把 `database` 和 `redis` 的 `storageClass` 改成 `local-path` 或 `longhorn`。
- **漏洞扫描**：内置 Trivy 已关闭，运行时扫描用 [Trivy Operator](../../security/trivy-operator)。

官方文档：https://goharbor.io/docs/
