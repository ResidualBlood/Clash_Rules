"""Offline checks for the checked-out subconverter inputs."""

from ipaddress import ip_network
from pathlib import Path
import sys


BUILTIN_POLICIES = {"DIRECT", "REJECT"}
RAW_REPO = "https://raw.githubusercontent.com/ResidualBlood/Clash_Rules/"


class CheckError(Exception):
    pass


def fail(path, message, line=None):
    location = f"{path}:{line}" if line is not None else str(path)
    raise CheckError(f"{location}: {message}")


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except OSError as error:
        fail(path, f"cannot read input (errno {error.errno})")
    except UnicodeError:
        fail(path, "expected UTF-8 input")


def inputs(directory, pattern):
    paths = sorted(Path(directory).glob(pattern))
    if not paths:
        fail(directory, f"no {pattern} inputs found")
    return paths


def check_local_url(path, line, value):
    for branch in ("master/", "refs/heads/master/"):
        prefix = RAW_REPO + branch
        if value.startswith(prefix):
            local = Path(value[len(prefix):])
            if local.is_absolute() or ".." in local.parts or not local.is_file():
                fail(path, f"missing or invalid local target {local.name[:100]!r}", line)
            return


def check_ini(path):
    groups = set()
    references = []
    final = False
    rule_count = 0
    for number, raw in enumerate(read_text(path).splitlines(), 1):
        key, _, value = raw.strip().partition("=")
        if key == "custom_proxy_group":
            fields = value.split("`")
            if len(fields) < 3 or not all(fields):
                fail(path, "incomplete proxy group definition", number)
            name, _, *members = fields
            if name in groups or name in BUILTIN_POLICIES:
                fail(path, "duplicate or reserved proxy group name", number)
            groups.add(name)
            references.extend((number, member[2:]) for member in members if member.startswith("[]"))
        elif key == "ruleset":
            policy, _, source = value.partition(",")
            if not policy or not source:
                fail(path, "ruleset requires a policy and a source", number)
            if final:
                fail(path, "ruleset follows []FINAL", number)
            final = source == "[]FINAL"
            references.append((number, policy))
            check_local_url(path, number, source)
            rule_count += 1
        elif key == "clash_rule_base":
            check_local_url(path, number, value)

    if not final:
        fail(path, "missing terminal []FINAL ruleset")
    policies = groups | BUILTIN_POLICIES
    for number, policy in references:
        if policy not in policies:
            fail(path, "reference to an undefined proxy group", number)
    return rule_count


def check_ruleset(path):
    rule_count = 0
    for number, raw in enumerate(read_text(path).splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        kind, _, value = line.partition(",")
        if not kind or not value.split(",", 1)[0].strip():
            fail(path, "rule requires a type and a value", number)
        if kind in {"IP-CIDR", "IP-CIDR6"}:
            address = value.split(",", 1)[0]
            try:
                network = ip_network(address)
            except ValueError:
                fail(path, "invalid CIDR network", number)
            if "/" not in address or network.version != (6 if kind == "IP-CIDR6" else 4):
                fail(path, "CIDR prefix required with matching IP version", number)
        rule_count += 1
    if not rule_count:
        fail(path, "ruleset contains no rules")
    return rule_count


def check_templates():
    try:
        import yaml
    except ModuleNotFoundError as error:
        if error.name != "yaml":
            raise
        raise CheckError("PyYAML is required by the YAML template check (see scripts/README.md)")

    paths = inputs("Myself", "GeneralClashConfig*.yml")
    for path in paths:
        try:
            config = yaml.safe_load(read_text(path))
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            fail(path, "invalid YAML", mark.line + 1 if mark else None)
        if not isinstance(config, dict) or config.get("mode") != "rule":
            fail(path, "expected a Clash mapping with mode: rule")
    print(f"  {len(paths)} YAML templates parsed")


def main():
    print("[1/3] subconverter INI policies, local targets and final rule", flush=True)
    configs = inputs("Myself/config", "*.ini")
    rule_count = sum(check_ini(path) for path in configs)
    print(f"  {len(configs)} configs, {rule_count} ruleset declarations")

    print("[2/3] local ruleset rows and CIDR networks", flush=True)
    rulesets = inputs("Myself/Ruleset", "*.list")
    rule_count = sum(check_ruleset(path) for path in rulesets)
    print(f"  {len(rulesets)} lists, {rule_count} rules")

    print("[3/3] Clash YAML templates", flush=True)
    check_templates()
    print("Clash_Rules checks passed")


if __name__ == "__main__":
    try:
        main()
    except CheckError as error:
        print(f"FAIL {error}", file=sys.stderr)
        sys.exit(1)
