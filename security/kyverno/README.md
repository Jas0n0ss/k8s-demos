# Kyverno：策略即代码

用 YAML 写集群准入策略：校验（validate）、变更（mutate）、生成（generate）资源，不用学新的策略语言。

| 文件 | 说明 |
| --- | --- |
| `values.yaml` | Helm values，单副本，排除系统命名空间 |
| `policies/disallow-latest-tag.yaml` | 禁止 `latest` 或无标签镜像（Audit） |
| `policies/require-requests-limits.yaml` | 要求 CPU/内存 requests 和内存 limit（Audit） |
| `policies/disallow-privileged.yaml` | 禁止特权容器（Enforce，系统组件命名空间除外） |
| `policies/add-default-labels.yaml` | 自动给 Deployment/StatefulSet 补 `team` 标签（Mutate） |

## 安装

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/ && helm repo update
```

```bash
helm upgrade --install kyverno kyverno/kyverno -n kyverno --create-namespace -f values.yaml
```

```bash
kubectl apply -f policies/
```

也可以交给 Argo CD 管理，见 [gitops/argocd/applications/kyverno-policies.yaml](../../gitops/argocd/applications/kyverno-policies.yaml)。

## 查看结果

```bash
kubectl get clusterpolicy
```

```bash
kubectl get policyreport -A
```

```bash
kubectl get policyreport -n apps -o jsonpath='{range .items[*].results[?(@.result=="fail")]}{.policy}{"\t"}{.resources[0].name}{"\t"}{.message}{"\n"}{end}'
```

本仓库的 LunaTV 使用了 `:latest` 镜像，安装策略后会在 `apps` 命名空间的报告里看到对应的 `fail` 记录，这正是 Audit 模式的用途：先发现问题，再决定是否强制。

## 试一下 Enforce

```bash
kubectl run priv-test --image=busybox:1.36 --overrides='{"spec":{"containers":[{"name":"priv-test","image":"busybox:1.36","securityContext":{"privileged":true}}]}}'
```

预期被拒绝，并返回策略中的 message。

## 从 Audit 切到 Enforce

1. 观察一段时间的 PolicyReport，修复所有 `fail`。
2. 把策略中的 `failureAction: Audit` 改为 `Enforce`。
3. 推送到 Git，由 Argo CD 同步。

更多现成策略：https://kyverno.io/policies/

官方文档：https://kyverno.io/docs/
