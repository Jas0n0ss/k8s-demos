# Kubespray：用 Ansible 部署生产集群

Kubespray 是 Kubernetes SIG 维护的 Ansible playbook 集合，底层调用 kubeadm，负责把操作系统准备、容器运行时、etcd、控制面、CNI、插件一次装好，并提供扩容、缩容、升级的 playbook。

| 文件 | 说明 |
| --- | --- |
| `inventory.ini` | 3 控制面 + 2 工作节点 |
| `k8s-cluster-overrides.yml` | 覆盖默认变量：Cilium、网段、strictARP、Helm、metrics-server |

## 前置条件

- 一台控制机（可以是你的笔记本），能用 SSH 密钥免密登录所有节点
- 节点已安装 Python 3，时间同步，主机名唯一
- 推荐使用官方容器镜像运行，避免本地 Ansible 版本不匹配

## 部署

```bash
git clone --depth 1 --branch v2.32.0 https://github.com/kubernetes-sigs/kubespray.git && cd kubespray
```

```bash
cp -r inventory/sample inventory/homelab
```

把本目录的 `inventory.ini` 复制到 `inventory/homelab/inventory.ini`，并把 `k8s-cluster-overrides.yml` 的内容合并进 `inventory/homelab/group_vars/k8s_cluster/k8s-cluster.yml` 和 `addons.yml`。

用官方镜像运行：

```bash
docker run --rm -it --mount type=bind,source="$(pwd)"/inventory/homelab,dst=/inventory --mount type=bind,source="${HOME}"/.ssh/id_ed25519,dst=/root/.ssh/id_ed25519 quay.io/kubespray/kubespray:v2.32.0 bash
```

在容器内：

```bash
ansible -i /inventory/inventory.ini all -m ping
```

```bash
ansible-playbook -i /inventory/inventory.ini --private-key /root/.ssh/id_ed25519 cluster.yml -b
```

完成后在任意控制面节点：

```bash
sudo kubectl get nodes -o wide
```

kubeconfig 位于控制面节点的 `/etc/kubernetes/admin.conf`。设置 `kubeconfig_localhost: true` 后会同时复制到 `inventory/homelab/artifacts/admin.conf`。

## 日常运维

| 操作 | 命令 |
| --- | --- |
| 新增工作节点 | 加到 `inventory.ini` 后 `ansible-playbook -i ... scale.yml -b --limit=worker-3` |
| 移除节点 | `ansible-playbook -i ... remove-node.yml -b -e node=worker-2` |
| 升级 | 切到新版本的 Kubespray tag，`ansible-playbook -i ... upgrade-cluster.yml -b` |
| 重置（销毁集群） | `ansible-playbook -i ... reset.yml -b`（会清空所有节点上的 Kubernetes 数据） |

升级要求：一次只升一个 Kubespray 小版本，按 tag 顺序进行，每次升级前做 [etcd 备份](../../ops/etcd-backup)。

## 与 kubeadm 的关系

Kubespray 做的事基本等于在每台机器上执行 [kubeadm 手动步骤](../kubeadm)，再加上：系统参数、运行时、CNI、DNS、证书续期和插件的统一配置。手动做一次 kubeadm 再看 Kubespray 的 role，会很容易读懂。

官方文档：https://kubespray.io
