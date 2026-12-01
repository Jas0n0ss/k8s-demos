# Talos Linux：不可变的 Kubernetes 操作系统

Talos 是只为运行 Kubernetes 设计的 Linux：没有 SSH、没有 shell、没有包管理器，系统盘只读，所有配置通过一份 YAML 和 gRPC API（`talosctl`）管理。好处是节点之间完全一致、攻击面小、升级是原子的整镜像替换。

| 文件 | 说明 |
| --- | --- |
| `cluster-patch.yaml` | 所有节点：网段、不装默认 CNI、关闭 kube-proxy（交给 Cilium） |
| `vip-patch.yaml` | 控制面节点：内置 Layer 2 VIP `192.168.2.100` |

## 部署

1. 从 [Image Factory](https://factory.talos.dev) 下载 ISO（v1.14.x），用它启动所有节点，节点进入维护模式并通过 DHCP 获得 IP。

2. 安装 `talosctl` 并生成配置：

```bash
brew install siderolabs/tap/talosctl
```

```bash
talosctl gen config homelab https://192.168.2.100:6443 --config-patch @cluster-patch.yaml --config-patch-control-plane @vip-patch.yaml
```

生成 `controlplane.yaml`、`worker.yaml` 和 `talosconfig`。前两个包含集群密钥，不要提交到 Git。

3. 下发配置（节点当前 IP 以 DHCP 分配为准）：

```bash
talosctl apply-config --insecure -n 192.168.2.11 --file controlplane.yaml
```

对 `192.168.2.12`、`192.168.2.13` 重复；工作节点用 `worker.yaml`。

4. 引导 etcd（只在一台控制面执行一次）：

```bash
export TALOSCONFIG=$PWD/talosconfig
```

```bash
talosctl config endpoint 192.168.2.11 192.168.2.12 192.168.2.13
```

```bash
talosctl bootstrap -n 192.168.2.11
```

5. 获取 kubeconfig 并安装 Cilium：

```bash
talosctl kubeconfig -n 192.168.2.11
```

```bash
helm install cilium cilium/cilium -n kube-system --set ipam.mode=kubernetes --set kubeProxyReplacement=true --set k8sServiceHost=localhost --set k8sServicePort=7445 --set securityContext.capabilities.ciliumAgent="{CHOWN,KILL,NET_ADMIN,NET_RAW,IPC_LOCK,SYS_ADMIN,SYS_RESOURCE,DAC_OVERRIDE,FOWNER,SETGID,SETUID}" --set securityContext.capabilities.cleanCiliumState="{NET_ADMIN,SYS_ADMIN,SYS_RESOURCE}" --set cgroup.autoMount.enabled=false --set cgroup.hostRoot=/sys/fs/cgroup
```

`localhost:7445` 是 Talos 内置的 KubePrism（节点本地的 API Server 负载均衡）。Cilium 参数以 [Talos 官方 Cilium 指南](https://docs.siderolabs.com/kubernetes-guides/cni/deploying-cilium) 为准。

```bash
kubectl get nodes -o wide
```

## 日常操作

| 操作 | 命令 |
| --- | --- |
| 看节点健康 | `talosctl health -n 192.168.2.11` |
| 看服务日志 | `talosctl logs kubelet -n 192.168.2.21` |
| 实时看系统状态 | `talosctl dashboard -n 192.168.2.11` |
| 修改配置 | `talosctl edit machineconfig -n <IP>` 或 `talosctl patch mc -n <IP> --patch @patch.yaml` |
| 升级 Talos | `talosctl upgrade -n <IP> --image <installer 镜像>`，逐台进行 |
| 升级 Kubernetes | `talosctl upgrade-k8s -n 192.168.2.11 --to <版本>` |
| etcd 快照 | `talosctl etcd snapshot db.snapshot -n 192.168.2.11` |

## 与传统发行版的区别

| 传统 Linux + kubeadm | Talos |
| --- | --- |
| SSH 上去改文件、装包 | 只能通过 API 修改声明式配置 |
| 每台机器可能逐渐不一致 | 配置即全部状态，可重复生成 |
| OS 与 Kubernetes 分开升级 | 两者都由 `talosctl` 管理，原子替换 |
| 排障可以随意装工具 | 需要用 `talosctl` 或调试 Pod，排障方式要重新学习 |

官方文档：https://docs.siderolabs.com/talos/
