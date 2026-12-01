# Gateway API（Traefik 实现）

Gateway API 是 Ingress 的继任者：角色分离（平台管 Gateway，应用管 Route），原生支持权重、Header 匹配、请求改写，不再依赖各家私有注解。本目录用 Traefik 作为实现，和 [network/traefik](../traefik) 的 IngressRoute 并存。

| 文件 | 说明 |
| --- | --- |
| `traefik-gateway-values.yaml` | 叠加到 Traefik values，开启 Gateway provider |
| `whoami-demo.yaml` | 两个版本的 whoami + HTTPRoute（路径、Header、权重、改写） |

## IngressRoute 与 Gateway API 对照

| 需求 | Traefik IngressRoute | Gateway API |
| --- | --- | --- |
| 按域名/路径路由 | `match: Host() && PathPrefix()` | `hostnames` + `matches.path` |
| 权重灰度 | `TraefikService` weighted | `backendRefs[].weight` |
| Header 匹配 | `Header()` 规则 | `matches.headers` |
| 改写请求头 | `Middleware` headers | `filters: RequestHeaderModifier` |
| 可移植性 | 仅 Traefik | Traefik、Envoy Gateway、Cilium、Istio 等通用 |

## 安装

1. 安装 Gateway API CRD（版本与 Traefik 支持的版本一致）：

```bash
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.0/standard-install.yaml
```

2. 升级 Traefik，开启 Gateway provider：

```bash
helm upgrade --install traefik traefik/traefik -n traefik-system -f ../traefik/values.yaml -f traefik-gateway-values.yaml
```

```bash
kubectl get gatewayclass,gateway -A
```

`traefik-gateway` 的 `PROGRAMMED` 为 `True` 即可。

3. 部署示例：

```bash
kubectl apply -f whoami-demo.yaml
```

```bash
kubectl -n gateway-demo get httproute whoami -o jsonpath='{.status.parents[0].conditions[*].type}'
```

## 验证

把 `gw.k8s.io` 指向 Traefik 的 LoadBalancer IP 后：

```bash
curl -s http://gw.k8s.io/v1 | grep Name
```

```bash
curl -s -H 'X-Canary: true' http://gw.k8s.io/ | grep Name
```

```bash
for i in $(seq 1 20); do curl -s http://gw.k8s.io/ | grep Name; done | sort | uniq -c
```

最后一条大约 18:2 的比例分布在 v1 和 v2 上。

## 注意

- `HTTPRoute` 的 `parentRefs.namespace` 要写 Traefik 实际所在的命名空间。
- HTTPS 需要在 Gateway 上增加 `websecure` 监听并引用 TLS Secret，可配合 cert-manager 的 Gateway 支持自动签发。
- ingress-nginx 已退役，迁移时推荐直接迁到 Gateway API，见 [network/ingress-nginx](../ingress-nginx)。

官方文档：https://gateway-api.sigs.k8s.io · https://doc.traefik.io/traefik/routing/providers/kubernetes-gateway/
