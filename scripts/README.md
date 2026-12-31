# 本地快速检查

在仓库根目录运行 `./scripts/check.sh`。需要 Bash、Python 3 和 Python 包 PyYAML。缺少 PyYAML 时，可在临时虚拟环境中安装 `python3 -m pip install PyYAML` 后运行。

脚本先检查 `Home_NOAD.ini` 是否与 `Home.ini` 的生成结果一致（不改文件），再检查所有 INI 中的策略组引用、仓内目标和末尾 `[]FINAL`，随后检查 `.list` 的规则行和 CIDR，最后解析 Clash YAML 模板。首个错误会返回非零退出码。检查全程离线，发布前的 subconverter 转换验证仍按仓库约定执行。

## Home 支付分流验收

`Home_NOAD.ini` 不手改：改完 `Home.ini` 运行 `python3 scripts/gen_noad.py`，两份一起提交。转换后检查首条命中和手选组实际成员。

- GreenCloud 根站、www 和 `challenge.list` 先于 VPS、AI 规则。切换支付出口会同时影响其他站点的共享验证组件。
- `payment_allow.list` 仅豁免结账及风控所需主机。`payment.list` 和 `wallet.list` 在广告拦截之后，确认 `b.stats.paypal.com` 走支付，`stats.paypal.com` 仍拦截，Wise 和 Revolut 账户保持金融家宽。
- 支付网关依次引用金融家宽、节点选择、日本节点、香港节点、美国节点、欧洲节点和 REJECT。谷歌服务首选美国节点，其次是节点选择。转换后核对两组的成员及顺序。两份订阅均排除 SJC 和 LAX 的 SS2022-WARP。
- 首次使用或订阅更新后确认 AI 与支付实际选择同一条家宽。更换商户出口应在登录前完成，回跳结束后恢复。不同地区的并发结账需隔离会话和代理出口。
