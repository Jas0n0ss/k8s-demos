# ingress-nginx

> **项目已退役**：Kubernetes SIG Network 于 2025 年 11 月宣布 ingress-nginx 退役，2026 年 3 月起不再发布版本和安全补丁，GitHub 仓库已归档。新集群请直接使用 [Traefik](../traefik) 或 [Gateway API](../gateway-api)。本目录保留给仍在运行 ingress-nginx 的存量集群，以及迁移演练。

注意区分：这里说的是 Kubernetes 社区的 `kubernetes/ingress-nginx`，不是 F5 维护的 NGINX Ingress Controller（`nginx/kubernetes-ingress`），后者仍在维护。

| 文件 | 说明 |
| --- | --- |
| `values.yaml` | 最后版本的 Helm values，与 Traefik 并存（不抢默认 IngressClass，独立 LB IP） |
| `demo-ingress.yaml` | 带 rewrite 注解的经典 Ingress 示例 |

## 安装（仅限存量 / 演练）

```bash
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx && helm repo update
```

```bash
helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace -f values.yaml
```

```bash
kubectl apply -f demo-ingress.yaml
```

```bash
curl -s -H 'Host: nginx.k8s.io' http://192.168.2.211/api/hello | grep -E 'GET|Host'
```

后端收到的路径应为 `/hello`。

## 迁移到 Gateway API

1. 用官方工具把现有 Ingress 自动转换为 Gateway API 资源，再人工核对：

```bash
go install github.com/kubernetes-sigs/ingress2gateway@latest
```

```bash
ingress2gateway print --providers=ingress-nginx -A > gateway-resources.yaml
```

2. 常用注解对照：

| ingress-nginx 注解 | Gateway API 写法 |
| --- | --- |
| `rewrite-target` | `filters: URLRewrite`（`ReplacePrefixMatch`） |
| `canary` / `canary-weight` | `backendRefs[].weight` |
| `canary-by-header` | `matches.headers` |
| `ssl-redirect` | 单独一条 HTTP 规则，`filters: RequestRedirect`（`scheme: https`） |
| `configuration-snippet` | 无等价物，改用实现方自己的扩展（如 Traefik Middleware） |
| `proxy-body-size` | 实现方的全局配置或扩展策略 |

3. 新旧入口并行：两者各用一个 LoadBalancer IP，先把测试域名切到新入口，验证无误后逐个切换 DNS，最后卸载：

```bash
helm uninstall ingress-nginx -n ingress-nginx
```

## 参考

- 退役公告：https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/
- 历史文档：https://kubernetes.github.io/ingress-nginx/deploy/
- 实践文章：https://www.msfts.org/post/k8s-ingress-nginx-tutorial/
- ingress2gateway：https://github.com/kubernetes-sigs/ingress2gateway
