# MetalLB

裸金属集群没有云厂商的负载均衡器，`type: LoadBalancer` 的 Service 会一直处于 `<pending>`。MetalLB 从一段局域网 IP 里分配地址，并通过 ARP（L2 模式）或 BGP 把它宣告出去。

| 文件 | 说明 |
| --- | --- |
| `metallb-native.yaml` | 官方安装清单（v0.15.2 快照；最新版见下方命令） |
| `metallb.yml` | 地址池 `192.168.2.210-192.168.2.250` + L2 宣告 |
| `metallb-test.yml` | whoami 测试应用 + LoadBalancer Service（固定 `192.168.2.220`） |

## 安装

使用仓库内的快照：

```bash
kubectl apply -f metallb-native.yaml
```

或直接使用最新版：

```bash
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.16.2/config/manifests/metallb-native.yaml
```

等待 controller 和 speaker 就绪后再配置地址池（否则 webhook 会拒绝）：

```bash
kubectl -n metallb-system wait --for=condition=Ready pod --all --timeout=120s
```

```bash
kubectl apply -f metallb.yml
```

地址池要选**路由器 DHCP 不会分配**的一段 IP，否则会出现 IP 冲突。

## 验证

```bash
kubectl apply -f metallb-test.yml
```

```bash
kubectl -n lab get svc whoami-lb
```

`EXTERNAL-IP` 应为 `192.168.2.220`，然后：

```bash
curl http://192.168.2.220
```

## 排障

| 现象 | 原因与处理 |
| --- | --- |
| `EXTERNAL-IP` 一直 `<pending>` | 没有 `IPAddressPool` 或 `L2Advertisement`；`kubectl -n metallb-system logs deploy/controller` 查看原因 |
| 拿到 IP 但访问不通 | L2 模式需要客户端和节点在同一二层网络；检查 speaker 日志，确认节点网卡没有禁用 ARP |
| 使用 kube-proxy IPVS 模式 | 需开启 `strictARP: true`：`kubectl edit configmap -n kube-system kube-proxy` |

## 参考

- 安装：https://metallb.io/installation/
- 云环境兼容性：https://metallb.io/installation/clouds/
- 与 CNI 的兼容性：https://metallb.io/installation/network-addons/
- L2 高级配置：https://metallb.io/configuration/_advanced_l2_configuration/
- BGP 高级配置：https://metallb.io/configuration/_advanced_bgp_configuration/
