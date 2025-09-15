#!/usr/bin/env python3
"""
yaml_adapt: Adapt a complex YAML to different contexts using Jinja2 templates and JMESPath.

Features:
- Load input YAML/JSON as data source
- Render a Jinja2 template where you can:
  - Access the input as `_input`
  - Use `select(expr, data=None, default=None)` to run JMESPath queries
  - Use `vars` (merged from one or more `--vars` YAML files and `--set key=value` overrides)
  - Use helpers: `merge_dicts`, `env_vars()`
- Output to stdout or file
- Optional `--normalize` to parse rendered YAML and re-emit clean YAML

Example:
  python3 cli/yaml_adapt.py \
    --input examples/input.yaml \
    --template examples/template.j2 \
    --vars examples/vars.dev.yaml \
    --output examples/output.dev.yaml \
    --normalize
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import jmespath
from jinja2 import Environment, FileSystemLoader, StrictUndefined, Undefined
import yaml


def load_yaml_file(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    # Try YAML first; if it fails and looks like JSON, fall back
    try:
        return yaml.safe_load(content)
    except yaml.YAMLError:
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Failed to parse as YAML or JSON: {path}: {e}") from e


def dump_yaml(data: Any) -> str:
    return yaml.safe_dump(data, sort_keys=False)


def parse_kv_overrides(pairs: List[str]) -> Dict[str, Any]:
    overrides: Dict[str, Any] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"Invalid --set item '{pair}'. Expected key=value.")
        key, raw_value = pair.split("=", 1)
        key = key.strip()
        value: Any
        # Try to parse value as YAML scalar for types (bool, int, float, null, lists/dicts)
        try:
            value = yaml.safe_load(raw_value)
        except yaml.YAMLError:
            value = raw_value
        overrides[key] = value
    return overrides


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    merged: Dict[str, Any] = {}
    for d in dicts:
        if not d:
            continue
        if not isinstance(d, dict):
            raise TypeError("merge_dicts only accepts dicts")
        for k, v in d.items():
            # Deep-merge dicts, otherwise overwrite
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k] = merge_dicts(merged[k], v)  # type: ignore[arg-type]
            else:
                merged[k] = v
    return merged


@dataclass
class RenderContext:
    input_data: Any
    variables: Dict[str, Any]


def build_jinja_env(template_path: str, strict: bool) -> Environment:
    loader = FileSystemLoader(os.path.dirname(os.path.abspath(template_path)) or ".")
    undefined_cls = StrictUndefined if strict else Undefined
    env = Environment(loader=loader, undefined=undefined_cls, autoescape=False, trim_blocks=True, lstrip_blocks=True)

    # Filters
    env.filters["to_yaml"] = lambda obj: dump_yaml(obj).rstrip("\n")
    env.filters["tojson"] = lambda obj: json.dumps(obj, ensure_ascii=False)

    # Globals / helpers
    def select(expr: str, data: Optional[Any] = None, default: Any = None) -> Any:
        try:
            result = jmespath.search(expr, data)
        except Exception as e:  # pragma: no cover - jmespath errors are descriptive
            raise RuntimeError(f"JMESPath error for expression '{expr}': {e}") from e
        return default if result is None else result

    def env_vars() -> Dict[str, str]:
        return dict(os.environ)

    env.globals.update(
        merge_dicts=merge_dicts,
        select=select,
        env_vars=env_vars,
    )

    return env


def render_template(template_path: str, ctx: RenderContext, strict: bool) -> str:
    env = build_jinja_env(template_path, strict=strict)
    template_name = os.path.basename(template_path)
    template = env.get_template(template_name)

    # Provide both top-level variables and namespaced ones
    render_ctx = {
        "_input": ctx.input_data,
        "vars": ctx.variables,
        **ctx.variables,  # allow direct reference to variables, e.g., {{ env }}
    }
    # In select(), default data param should be the input unless overridden
    def select_default(expr: str, default: Any = None) -> Any:
        return env.globals["select"](expr, ctx.input_data, default)

    # Shadow the global select to bind default data
    env.globals["select"] = select_default

    return template.render(**render_ctx)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Adapt a YAML using a Jinja2+JMESPath template.")
    parser.add_argument("--input", required=True, help="Path to input YAML/JSON data file")
    parser.add_argument("--template", required=True, help="Path to Jinja2 template file that renders YAML")
    parser.add_argument("--vars", dest="vars_files", action="append", default=[], help="Path to YAML vars file (can be repeated)")
    parser.add_argument("--set", dest="set_kv", action="append", default=[], help="Override variables via key=value (can be repeated)")
    parser.add_argument("--output", default="-", help="Output file path or '-' for stdout (default)")
    parser.add_argument("--normalize", action="store_true", help="Parse the rendered YAML and re-emit canonical YAML")
    parser.add_argument("--strict", action="store_true", help="Enable strict undefined variables in templates (default)")
    parser.add_argument("--no-strict", dest="no_strict", action="store_true", help="Disable strict undefined variables")

    args = parser.parse_args(argv)

    strict = True
    if args.no_strict:
        strict = False
    elif args.strict:
        strict = True

    input_data = load_yaml_file(args.input)

    variables: Dict[str, Any] = {}
    for vf in args.vars_files:
        vf_data = load_yaml_file(vf)
        if vf_data is None:
            continue
        if not isinstance(vf_data, dict):
            raise RuntimeError(f"Vars file must be a YAML mapping: {vf}")
        variables = merge_dicts(variables, vf_data)

    if args.set_kv:
        variables = merge_dicts(variables, parse_kv_overrides(args.set_kv))

    ctx = RenderContext(input_data=input_data, variables=variables)

    rendered = render_template(args.template, ctx, strict=strict)

    if args.normalize:
        try:
            parsed = yaml.safe_load(rendered)
            rendered = dump_yaml(parsed)
        except Exception as e:
            raise RuntimeError(f"Failed to normalize rendered YAML: {e}") from e

    if args.output == "-":
        sys.stdout.write(rendered if rendered.endswith("\n") else rendered + "\n")
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

