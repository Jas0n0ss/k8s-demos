# Argo CD：用 Git 管理集群

把本仓库作为“唯一事实来源”：清单推送到 `main`，Argo CD 自动同步到集群，手工改动会被自愈回滚。

| 文件 | 说明 |
| --- | --- |
| `values.yaml` | Helm values：域名、关闭内置 TLS、禁用 Dex |
| `ingressroute.yaml` | Traefik 暴露 `argocd.k8s.io`（UI + gRPC） |
| `applications/root.yaml` | App of Apps 根应用，管理 `applications/` 目录 |
| `applications/podinfo.yaml` | 从本仓库部署 podinfo 示例 |
| `applications/kyverno-policies.yaml` | 用 GitOps 管理 Kyverno 策略 |

## 安装

```bash
helm repo add argo https://argoproj.github.io/argo-helm && helm repo update
```

```bash
helm upgrade --install argocd argo/argo-cd -n argocd --create-namespace -f values.yaml
```

```bash
kubectl apply -f ingressroute.yaml
```

```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
```

浏览器打开 `http://argocd.k8s.io`，用户名 `admin`，密码为上一步输出。登录后请修改密码并删除 `argocd-initial-admin-secret`。

## 接入本仓库（App of Apps）

```bash
kubectl apply -f applications/root.yaml
```

```bash
kubectl -n argocd get applications
```

之后只需往 `applications/` 目录提交新的 `Application` 清单并推送，Argo CD 会自动创建它。

## 命令行

```bash
brew install argocd
```

```bash
argocd login argocd.k8s.io --grpc-web --plaintext --username admin
```

```bash
argocd app list
```

```bash
argocd app sync podinfo
```

## 排障

| 现象 | 处理 |
| --- | --- |
| UI 无限重定向 | 确认 `configs.params.server.insecure: true` 已生效：`kubectl -n argocd rollout restart deploy argocd-server` |
| 应用一直 `OutOfSync` | `argocd app diff <app>` 查看差异；CRD 默认字段导致的差异可用 `ignoreDifferences` 忽略 |
| 拉不到 GitHub | repo-server 需要能访问外网；私有仓库需 `argocd repo add` 配置凭据 |

官方文档：https://argo-cd.readthedocs.io
