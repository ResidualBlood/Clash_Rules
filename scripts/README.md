# 本地快速检查

在仓库根目录运行 `./scripts/check.sh`。需要 Bash、Python 3 和 Python 包 PyYAML。缺少 PyYAML 时，可在临时虚拟环境中安装 `python3 -m pip install PyYAML` 后运行。

脚本检查所有 INI 中的策略组引用、仓内目标和末尾 `[]FINAL`，随后检查 `.list` 的规则行和 CIDR，最后解析 Clash YAML 模板。首个错误会返回非零退出码。检查全程离线，发布前的 subconverter 转换验证仍按仓库约定执行。
