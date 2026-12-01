# kubeadm：手动搭建高可用集群

kubeadm 是 Kubernetes 官方的集群引导工具，Kubespray、KubeKey 等工具底层都调用它。亲手做一次，能看清证书、etcd、静态 Pod、kubelet 之间的关系。

| 文件 | 说明 |
| --- | --- |
| `prepare-node.sh` | 每台节点执行：swap、内核参数、containerd、kubeadm/kubelet/kubectl |
| `kubeadm-config.yaml` | 集群配置：VIP、网段、证书 SAN、kubelet 资源预留 |

目标拓扑：3 个控制面（堆叠 etcd）+ N 个工作节点，API Server 前用 kube-vip 提供 VIP `192.168.2.100`。

```mermaid
flowchart TB
    VIP[VIP 192.168.2.100:6443<br/>kube-vip] --> CP1 & CP2 & CP3
    subgraph CP1[cp-1 192.168.2.11]
        A1[apiserver] --- E1[(etcd)]
    end
    subgraph CP2[cp-2 192.168.2.12]
        A2[apiserver] --- E2[(etcd)]
    end
    subgraph CP3[cp-3 192.168.2.13]
        A3[apiserver] --- E3[(etcd)]
    end
    W1[worker-1] --> VIP
    W2[worker-2] --> VIP
```

## 1. 准备节点（所有节点）

```bash
sudo ./prepare-node.sh v1.37
```

Debian / Ubuntu 的差异：containerd 用 `apt install containerd`，Kubernetes 仓库用 `https://pkgs.k8s.io/core:/stable:/v1.37/deb/`，步骤见 [官方文档](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/)。

## 2. 用 kube-vip 提供 VIP（3 台控制面）

kube-vip 以静态 Pod 运行在控制面节点上，通过 ARP 宣告 VIP，不需要额外的负载均衡器。在每台控制面节点生成清单（`INTERFACE` 改成实际网卡名）：

```bash
export VIP=192.168.2.100 INTERFACE=eth0 KVVERSION=v1.3.2
```

```bash
sudo ctr image pull ghcr.io/kube-vip/kube-vip:$KVVERSION
```

```bash
sudo ctr run --rm --net-host ghcr.io/kube-vip/kube-vip:$KVVERSION vip /kube-vip manifest pod --interface $INTERFACE --address $VIP --controlplane --arp --leaderElection | sudo tee /etc/kubernetes/manifests/kube-vip.yaml
```

**仅第一台控制面**：kubeadm 1.29 起 `admin.conf` 在 init 完成前没有权限，kube-vip 需要临时使用 `super-admin.conf`：

```bash
sudo sed -i 's#path: /etc/kubernetes/admin.conf#path: /etc/kubernetes/super-admin.conf#' /etc/kubernetes/manifests/kube-vip.yaml
```

## 3. 初始化第一台控制面

```bash
sudo kubeadm init --config kubeadm-config.yaml --upload-certs
```

完成后把第一台的 kube-vip 改回 `admin.conf`：

```bash
sudo sed -i 's#path: /etc/kubernetes/super-admin.conf#path: /etc/kubernetes/admin.conf#' /etc/kubernetes/manifests/kube-vip.yaml
```

配置 kubectl：

```bash
mkdir -p $HOME/.kube && sudo cp /etc/kubernetes/admin.conf $HOME/.kube/config && sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

`kubeadm init` 的输出里有两条 `kubeadm join` 命令，一条带 `--control-plane --certificate-key`（加入控制面），一条不带（加入工作节点）。证书密钥 2 小时后失效，token 24 小时后失效，过期后重新生成：

```bash
sudo kubeadm init phase upload-certs --upload-certs
```

```bash
kubeadm token create --print-join-command
```

## 4. 安装 CNI

节点在安装 CNI 前处于 `NotReady`。以 Cilium 为例（Pod CIDR 与 `kubeadm-config.yaml` 一致）：

```bash
helm repo add cilium https://helm.cilium.io/ && helm repo update
```

```bash
helm install cilium cilium/cilium -n kube-system --set ipam.mode=kubernetes
```

其他 CNI 见 [网络指南](../../network/README.md)。

## 5. 加入其余节点

cp-2、cp-3 执行带 `--control-plane` 的 join 命令；工作节点执行不带的那条。然后：

```bash
kubectl get nodes -o wide
```

```bash
kubectl -n kube-system get pods -o wide
```

## 6. 理解你刚搭好的东西

| 位置 | 内容 |
| --- | --- |
| `/etc/kubernetes/manifests/` | 控制面组件的静态 Pod 清单，kubelet 直接读取运行，改文件即生效 |
| `/etc/kubernetes/pki/` | 集群 CA、apiserver、etcd 等全部证书 |
| `/etc/kubernetes/*.conf` | admin、controller-manager、scheduler、kubelet 的 kubeconfig |
| `/var/lib/kubelet/config.yaml` | kubelet 实际生效的配置 |
| `/var/lib/etcd` | etcd 数据，务必定期备份（见 [etcd 备份](../../ops/etcd-backup)） |

动手验证：

```bash
sudo kubeadm certs check-expiration
```

```bash
sudo crictl ps
```

```bash
kubectl get --raw='/readyz?verbose'
```

## 7. 升级（一次一个小版本）

```bash
sudo dnf install -y kubeadm-1.37.* --disableexcludes=kubernetes
```

```bash
sudo kubeadm upgrade plan
```

第一台控制面：

```bash
sudo kubeadm upgrade apply v1.37.3
```

其余控制面节点：

```bash
sudo kubeadm upgrade node
```

每个节点升级 kubelet 前先腾空：

```bash
kubectl drain <node> --ignore-daemonsets --delete-emptydir-data
```

```bash
sudo dnf install -y kubelet-1.37.* kubectl-1.37.* --disableexcludes=kubernetes && sudo systemctl restart kubelet
```

```bash
kubectl uncordon <node>
```

跨小版本升级时，先把 `/etc/yum.repos.d/kubernetes.repo` 中的 `v1.37` 改为目标小版本。`kubeadm upgrade` 会顺带续期所有控制面证书。

## 常见问题

| 现象 | 原因 |
| --- | --- |
| `kubeadm init` 卡在等待控制面 | containerd 与 kubelet 的 cgroup 驱动不一致；`journalctl -u kubelet` 查看 |
| 节点一直 `NotReady` | 还没装 CNI，或 CNI 的 Pod CIDR 与 `podSubnet` 不一致 |
| join 报证书或 token 错误 | 证书密钥 2 小时、token 24 小时有效，按第 3 步重新生成 |
| VIP 不通 | 网卡名写错；或 init 时 kube-vip 没有临时改用 `super-admin.conf` |

官方文档：https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/
