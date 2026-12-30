# 本地快速检查

在仓库根目录运行 `./scripts/check.sh`。需要 Bash、Python 3 和 Python 包 PyYAML。缺少 PyYAML 时，可在临时虚拟环境中安装 `python3 -m pip install PyYAML` 后运行。

脚本检查所有 INI 中的策略组引用、仓内目标和末尾 `[]FINAL`，随后检查 `.list` 的规则行和 CIDR，最后解析 Clash YAML 模板。首个错误会返回非零退出码。检查全程离线，发布前的 subconverter 转换验证仍按仓库约定执行。

## Home 支付分流验收

两份 Home 除 `clash_rule_base` 外须一致。转换后检查首条命中和手选组实际成员。

- GreenCloud 根站、www 和 `challenge.list` 先于 VPS、AI 规则。切换支付出口会同时影响其他站点的共享验证组件。
- `payment_allow.list` 仅豁免结账及风控所需主机。`payment.list` 和 `wallet.list` 在广告拦截之后，确认 `b.stats.paypal.com` 走支付，`stats.paypal.com` 仍拦截，Wise 和 Revolut 账户保持金融家宽。
- 支付组依次为 Irvine 家宽、两个自建日本节点、自建香港、自建德国和 REJECT。谷歌服务优先两个自建日本节点。两份订阅均排除 SJC 和 LAX 的 SS2022-WARP。
- subconverter-extended v1.9.10 的 `proxyToClash` 在 provider 模式下只取每组第一条节点正则。五个固定出口分别用单节点组，再由支付和谷歌组按顺序引用。验收时逐组确认恰好命中一个预期节点，缺失或多选均停止发布。
- 首次使用或订阅更新后确认 AI 与支付实际选择同一条家宽。更换商户出口应在登录前完成，回跳结束后恢复。不同地区的并发结账需隔离会话和代理出口。
