# k3s：轻量级 Kubernetes

k3s 把控制面组件合并为一个不到 100MB 的二进制，512MB 内存的机器就能跑，ARM 设备（树莓派）也支持，是边缘和家用集群最常见的选择。

| 文件 | 说明 |
| --- | --- |
| `config-server.yaml` | 控制面配置：embedded etcd、关闭自带 Traefik/ServiceLB、网段、快照 |

## 单节点（最快体验）

```bash
curl -sfL https://get.k3s.io | sh -
```

```bash
sudo k3s kubectl get nodes
```

## 高可用：3 台控制面（embedded etcd）

VIP `192.168.2.100` 可以先用第一台的 IP 代替，之后再用 kube-vip 提供。

1. 第一台控制面：

```bash
sudo mkdir -p /etc/rancher/k3s && sudo cp config-server.yaml /etc/rancher/k3s/config.yaml
```

```bash
curl -sfL https://get.k3s.io | sh -s - server
```

2. 第 2、3 台：编辑 `config.yaml`，删除 `cluster-init: true`，取消 `server:` 的注释，然后执行同样的安装命令。

3. 工作节点：

```bash
curl -sfL https://get.k3s.io | K3S_URL=https://192.168.2.100:6443 K3S_TOKEN=ChangeMe-k3s-cluster-token sh -
```

## 使用

```bash
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config && sudo chown $(id -u):$(id -g) ~/.kube/config
```

拷到其他机器使用时，把文件中的 `server: https://127.0.0.1:6443` 改为 VIP。

## 关闭自带组件的原因

| 组件 | k3s 默认 | 本仓库替代 |
| --- | --- | --- |
| Traefik | 自带一个 Traefik | [network/traefik](../../network/traefik)，版本和配置自己掌控 |
| ServiceLB（Klipper） | 用节点 IP 充当 LoadBalancer | [MetalLB](../../network/metallb)，独立 IP 池 |
| local-path-provisioner | 保留 | 与 [storage/local-path-storage](../../storage/local-path-storage) 相同 |

## 运维要点

| 操作 | 方法 |
| --- | --- |
| etcd 快照 | 自动保存在 `/var/lib/rancher/k3s/server/db/snapshots`；手动 `k3s etcd-snapshot save` |
| 升级 | 用 `INSTALL_K3S_VERSION=<版本>` 重跑安装脚本，或部署 system-upgrade-controller |
| 卸载 | 控制面 `/usr/local/bin/k3s-uninstall.sh`，工作节点 `/usr/local/bin/k3s-agent-uninstall.sh` |
| Velero 文件备份 | k3s 的 kubelet 目录默认也是 `/var/lib/kubelet`，无需修改 node-agent 配置 |

官方文档：https://docs.k3s.io
