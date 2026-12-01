# Traefik

本仓库的默认入口网关。两套 values：

| 文件 | 场景 |
| --- | --- |
| `values.yaml` | 内网 HTTP：只开 CRD provider（IngressRoute），Dashboard 走 `traefik.k8s.io` + BasicAuth |
| `tls-values.yml` | HTTPS：开启 Ingress provider，cert-manager 自动签发证书，HTTP-01 质询 |
| `setup-traefik.sh` | 一键安装 `values.yaml` 版本并写入 hosts |
| `apps-path.yml` | 按路径路由到 v1/v2/v3（标准 Ingress，需要 Ingress provider） |
| `apps-weighted.yml` | 50/30/20 权重灰度（TraefikService + IngressRoute） |
| `whoami.yml` | 最小 Ingress 测试（需要 Ingress provider） |
| `issuer.yaml` | Let's Encrypt ClusterIssuer |
| `pv.yml` | 可选：给 Traefik 持久化 ACME 数据的静态 PV/PVC |

两份 values 均适配 Traefik chart v41 及以上（`service.spec.type`、`log`、`accessLog` 的新写法）。

## 安装（HTTP，内网）

```bash
helm repo add traefik https://traefik.github.io/charts && helm repo update
```

```bash
helm upgrade --install traefik traefik/traefik -n traefik-system --create-namespace -f values.yaml
```

```bash
kubectl -n traefik-system get pods,svc
```

把 `EXTERNAL-IP`（MetalLB 分配，例如 `192.168.2.210`）写进 hosts 后验证：

```bash
echo "192.168.2.210 traefik.k8s.io" | sudo tee -a /etc/hosts
```

```bash
curl -u admin -I http://traefik.k8s.io/dashboard/
```

未带账号密码时应返回 `401`，说明 BasicAuth 已生效。

## 路由示例

```bash
kubectl create namespace demo
```

```bash
kubectl apply -f apps-weighted.yml
```

```bash
for i in $(seq 1 20); do curl -s http://192.168.2.210/; done | sort | uniq -c
```

按 50/30/20 的比例看到 v1/v2/v3。`apps-path.yml` 和 `whoami.yml` 使用标准 Ingress，需要先切换到 `tls-values.yml` 或在 `values.yaml` 中开启 `providers.kubernetesIngress`。

更标准的写法见 [Gateway API](../gateway-api)。

## 安装（HTTPS + cert-manager）

1. 安装 cert-manager：

```bash
helm repo add jetstack https://charts.jetstack.io && helm repo update
```

```bash
helm upgrade --install cert-manager jetstack/cert-manager -n cert-manager --create-namespace --set crds.enabled=true
```

```bash
kubectl -n cert-manager get pods
```

2. 修改 `issuer.yaml` 里的邮箱后创建 ClusterIssuer：

```bash
kubectl apply -f issuer.yaml
```

3. 安装 Traefik（注意命名空间为 `kube-system`，与 `tls-values.yml` 中 extraObjects 的命名空间一致）：

```bash
helm upgrade --install traefik traefik/traefik -n kube-system -f tls-values.yml
```

```bash
kubectl -n kube-system get certificate traefik-dashboard
```

`READY` 为 `True` 后访问 `https://traefik.k8s.io/dashboard/`。

**关于域名**：Let's Encrypt 只给你能证明拥有的公网域名签发证书，HTTP-01 还要求公网能访问到 80 端口。`k8s.io` 属于 Kubernetes 项目，`traefik.k8s.io` 无法签发。内网环境请改用自己的域名 + DNS-01，或用 [rancher](../../rancher) 里的私有 CA ClusterIssuer。

## 常见问题

| 现象 | 原因 |
| --- | --- |
| Ingress 资源不生效 | `values.yaml` 关闭了 Ingress provider，只认 IngressRoute |
| Dashboard 404 | 路径要带结尾斜杠：`/dashboard/` |
| `helm install` 报 schema 错误 | 旧写法 `service.type`、`logs.general` 在 chart v41+ 被移除，使用本目录的 values |
| 绑定 80/443 失败 | 容器以非 root 运行；较老的容器运行时需允许非特权端口，或改回 chart 默认的 8000/8443 并设置 `exposedPort` |

官方文档：https://doc.traefik.io/traefik/setup/kubernetes/
