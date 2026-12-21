#!/usr/bin/env python3
"""Validate portable skill registry, package paths, and deterministic routing."""
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ALLOWED_SCRIPT_SUFFIXES = {".py", ".js"}
GEMINI_DISALLOWED_SUFFIXES = {".mjs", ".cjs"}

ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
FIELDS = set("id name version status category subcategory path description triggers tags outputs required_dependencies optional_dependencies capabilities platforms references adapters".split())
CATEGORIES = set("explicit_command alias semantic_positive composition conditional_dependency negative_non_trigger install_protocol read_only_guard".split())
MODES = set("execute clarify_first install sync update ordinary_assistance".split())


CODEX_FIELDS = {"display_name","short_description","default_prompt","allow_implicit_invocation","openai_yaml"}
REPO_PATH = re.compile(r"(?<![\w/.:-])(?:(?:docs|platforms|scripts|skills|drafts|evaluations|tests)/[A-Za-z0-9._/-]+\.(?:md|json|py|ya?ml)|ROUTER\.md|registry\.json)(?![\w/-])")
GOVERNANCE = {"docs/INVARIANTS.md","docs/INSTALLATION.md","docs/SKILL_STANDARD.md","docs/TAXONOMY.md","docs/RELEASE.md","ROUTER.md","registry.json"}


def prose(text):
    """Strip fenced code, including longer closing fences."""
    lines, fence = [], None
    for line in text.splitlines():
        m = re.match(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$", line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip():
                fence = None
            continue
        if m:
            fence = m.group(1)
        else:
            lines.append(line)
    return "\n".join(lines)


def visible_inline_targets(text):
    """Targets visibly linked in prose, not hidden in comments or code samples."""
    visible = prose(re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.DOTALL))
    visible = re.sub(r"(`+)[^\n]*?\1", "", visible)
    return {angle or plain for angle, plain in re.findall(
        r"(?<![!\\])\[[^\]\n]+\]\((?:<([^>\n]+)>|([^)\s]+))\)", visible
    )}


def parse_openai_yaml(text):
    """Strict supported two-level YAML subset; emitted strings are JSON quoted."""
    data, section = {}, None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top = re.fullmatch(r"([a-z_]+):\s*",line)
        if top:
            section=top.group(1)
            if section in data: raise ValueError("duplicate YAML section")
            data[section]={}
            continue
        item=re.fullmatch(r"  ([a-z_]+):\s+(.+)",line)
        if not item or section is None: raise ValueError("unsupported YAML line: "+line)
        key, raw=item.groups()
        if key in data[section]: raise ValueError("duplicate YAML key")
        if raw in ("true","false"): value=raw=="true"
        elif raw.startswith('"'): value=json.loads(raw)
        elif len(raw) >= 2 and raw.startswith("'") and raw.endswith("'"): value=raw[1:-1].replace("''","'")
        elif re.fullmatch(r"[A-Za-z$][^#\[\]{}:]*",raw): value=raw
        else: raise ValueError("unsupported YAML scalar")
        if type(value) not in (str,bool): raise ValueError("invalid YAML scalar type")
        data[section][key]=value
    return data


def frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("missing opening YAML fence")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("missing closing YAML fence") from exc
    result = {}
    i = 1
    while i < end:
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z][\w-]*):\s*(.*)", line)
        if not match:
            raise ValueError("unsupported frontmatter line: " + line)
        key, value = match.groups()
        if key in result:
            raise ValueError("duplicate frontmatter key: " + key)
        if value in (">", ">-", ">+", "|", "|-", "|+"):
            parts = []
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                parts.append(lines[i].strip())
                i += 1
            value = ("\n" if value.startswith("|") else " ").join(parts).strip()
        elif value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError as exc:
                raise ValueError("invalid quoted frontmatter") from exc
        elif value.startswith("'"):
            if len(value) < 2 or not value.endswith("'"):
                raise ValueError("invalid quoted frontmatter")
            value = value[1:-1].replace("''", "'")
        if not isinstance(value, str):
            raise ValueError("frontmatter values must be strings")
        result[key] = value
    return result


def string_list(value):
    return isinstance(value, list) and all(isinstance(x, str) and x for x in value)


def resolve_path(root, value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("invalid repository-relative path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("unsafe repository-relative path: " + value)
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError("missing or escaped file: " + value)
    return resolved


def dependency_order(skills, targets, optional=False):
    order, visiting, done = [], [], set()
    def visit(key):
        if key in visiting:
            raise ValueError("cycle: " + " -> ".join(visiting[visiting.index(key):] + [key]))
        if key in done:
            return
        if key not in skills:
            raise ValueError("unknown dependency: " + key)
        visiting.append(key)
        s = skills[key]
        edges = s.get("required_dependencies", [])
        if optional:
            edges = edges + s.get("optional_dependencies", [])
        for dep in edges:
            visit(dep)
        visiting.pop()
        done.add(key)
        order.append(key)
    for key in targets:
        visit(key)
    return order


def alias_map(skills, include_drafts=False):
    aliases = {}
    for key, s in skills.items():
        if s["status"] != "active" and not (include_drafts and s["status"] == "draft"):
            continue
        for token in [key] + s["triggers"]:
            normalized = token.lower().lstrip("@/$")
            if ID.fullmatch(normalized):
                if normalized in aliases and aliases[normalized] != key:
                    raise ValueError("ambiguous alias: " + normalized)
                aliases[normalized] = key
    return aliases


CHATGPT_HOSTS = ("chatgpt-chat", "chatgpt-work")


def is_chatgpt_only(skill):
    """Reserved chatgpt-* IDs are live ChatGPT skills, even if misconfigured."""
    platforms = skill.get("platforms")
    return skill.get("id", "").startswith("chatgpt-") or (
        isinstance(platforms, list) and bool(platforms) and all(p in CHATGPT_HOSTS for p in platforms)
    )


def deterministic_route(prompt, skills, platform=None):
    # The default is a host-neutral syntax test; actual runtime must identify its host.
    def enforce_host(targets):
        if platform is not None:
            unsupported = [k for k in targets if platform not in skills[k]['platforms'] or (is_chatgpt_only(skills[k]) and platform not in CHATGPT_HOSTS)]
            if unsupported:
                raise ValueError('unsupported skill platform: ' + ', '.join(unsupported))
        return targets
    aliases = alias_map(skills)
    command = re.match(r"^\s*(install|sync|update)\s+ariz31/skills(?:\s+(.*))?\s*$", prompt, re.I)
    if command:
        mode, tail = command.group(1).lower(), command.group(2)
        if tail and "--include-drafts" in tail.lower().split():
            match = re.fullmatch(r"--include-drafts\s+([@/$]?[a-z0-9-]+)", tail.strip(), re.I)
            if mode != "install" or not match:
                raise ValueError("draft opt-in requires install --include-drafts and one ID")
            token = match[1].lower().lstrip("@/$")
            if token not in skills or skills[token]["status"] != "draft" or is_chatgpt_only(skills[token]):
                raise ValueError("expected one portable draft ID: " + token)
            targets = enforce_host(dependency_order(skills, [token]))
            if any(k != token and (skills[k]["status"] != "active" or is_chatgpt_only(skills[k])) for k in targets):
                raise ValueError("draft install would require an unapproved dependency")
            return mode, targets
        if tail:
            tokens = [x.lower().lstrip("@/$") for x in re.split(r"[\s,]+", tail.strip()) if x]
            for token in tokens:
                if token not in aliases:
                    raise ValueError("unknown skill or alias: " + token)
            targets = [aliases[token] for token in tokens]
        elif mode == "install":
            targets = [k for k,s in skills.items() if s["status"] == "active" and not is_chatgpt_only(s)]
        else:
            # Sync/update without IDs require a runtime inventory, not a guessed selection.
            targets = []
        resolved = enforce_host(dependency_order(skills, targets))
        if any(is_chatgpt_only(skills[k]) for k in resolved):
            raise ValueError('ChatGPT-only skills use live invocation, not native installation')
        return mode, resolved
    explicit = []
    commands = {t.lower(): k for k,s in skills.items() if s["status"] == "active"
                for t in s["triggers"] if t.startswith(("@", "/"))}
    for key,s in skills.items():
        if s.get("status")=="active":
            commands["$"+key]=key
            for t in s["triggers"]:
                if t.startswith(("@","/")): commands["$"+t.lower().lstrip("@/")]=key
    # A standalone command-definition question is not a request to execute it.
    inquiry = re.fullmatch(r"\s*(?:what\s+is|what\s+does)\s+[\x60\"']?([@/$][a-z0-9]+(?:-[a-z0-9]+)*)[\x60\"']?(?:\s+(?:mean|do))?\s*\?\s*", prompt, re.I)
    if inquiry and inquiry.group(1).lower() in commands:
        return "ordinary_assistance", []
    # A compact continuation target is a seed, not an invocation.
    if re.search(r"(?<![\w@/$])[@/$](?:compact|handoff-compact)(?![\w-])",prompt.lower()):
        prompt=re.sub(r"->\s*[@/$]?[a-z0-9]+(?:-[a-z0-9]+)*","",prompt,flags=re.I)
    for token in re.findall(r"(?<![\w@/$])[@/$][a-z0-9]+(?:-[a-z0-9]+)*(?![\w-])", prompt.lower()):
        if token in commands and commands[token] not in explicit:
            explicit.append(commands[token])
    return ("clarify_first" if {"ask", "interview"} & set(explicit) else "execute"), enforce_host(dependency_order(skills, explicit))


def validate(root, registry, maximum=800, warning=750, trigger_file=None, max_catalog_chars=8000,
             *, forbid_typographic_dashes=False):
    errors, warnings, counts = [], [], {}
    skills = {}
    catalog = 0
    def issue(rule, message, skill=None, path=None, warn=False):
        item = {"rule": rule, "message": message}
        if skill is not None: item["skill_id"] = skill
        if path is not None: item["path"] = str(path)
        (warnings if warn else errors).append(item)
    def check_path(rule, value, skill=None):
        try:
            return resolve_path(root, value)
        except (ValueError, OSError) as exc:
            issue(rule, str(exc), skill, value)
            return None
    if not isinstance(registry, dict):
        issue("V1", "registry must be an object")
        registry = {}
    for key in ("schema_version","library","version","router","categories","skills"):
        if key not in registry: issue("V1", "missing top-level field: " + key)
    if type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        issue("V1", "schema_version must be integer 1")
    if not isinstance(registry.get("library"), str) or not registry["library"].strip():
        issue("V1", "library must be nonempty")
    if not isinstance(registry.get("version"), str) or not SEMVER.fullmatch(registry["version"]):
        issue("V1", "invalid library version")
    check_path("V1", registry.get("router"))
    check_path("V6", "docs/INVARIANTS.md")
    policies = registry.get("policies", {})
    if not isinstance(policies, dict):
        issue("V17", "policies must be an object")
        policies = {}
    explicit_only = policies.get("explicit_only", [])
    if not string_list(explicit_only):
        issue("V17", "invalid explicit_only policy")
        explicit_only = []
    shared_contracts = policies.get("shared_contracts", {})
    if not isinstance(shared_contracts, dict):
        issue("V17", "invalid shared_contracts policy")
        shared_contracts = {}
    draft_contracts = policies.get("draft_shared_contracts", {})
    if not isinstance(draft_contracts, dict):
        issue("V17", "invalid draft_shared_contracts policy")
        draft_contracts = {}
    for contract in shared_contracts.keys() | draft_contracts.keys():
        if not isinstance(contract, str) or not contract.startswith("contracts/") or not contract.endswith(".schema.json"):
            issue("V17", "invalid contract path", path=contract)
        check_path("V17", contract)
    cats = {}
    category_list = registry.get("categories")
    if not isinstance(category_list, list) or not category_list:
        issue("V1","categories must be a nonempty list")
        category_list = []
    for cat in category_list:
        if not isinstance(cat,dict) or not isinstance(cat.get("id"),str) or not string_list(cat.get("subcategories")):
            issue("V5","invalid category")
        elif cat["id"] in cats:
            issue("V5","duplicate category " + cat["id"])
        else:
            cats[cat["id"]] = cat["subcategories"]
    entries = registry.get("skills")
    if not isinstance(entries,list) or not entries:
        issue("V1","skills must be a nonempty list")
        entries = []
    commands = {}
    valid_dirs = {}
    for s in entries:
        if not isinstance(s,dict):
            issue("V2","skill entry must be object")
            continue
        s = dict(s)
        k = s.get("id")
        missing = FIELDS - s.keys()
        unknown=s.keys()-FIELDS-{"codex","scripts"}
        if unknown: issue("V2","unknown skill fields: "+", ".join(sorted(unknown)),k)
        if missing:
            issue("V2","missing fields: " + ", ".join(sorted(missing)), k)
        if not isinstance(k,str) or not ID.fullmatch(k) or k in skills:
            issue("V3","invalid or duplicate skill ID",k)
            continue
        skills[k] = s
        for f in ("name","description"):
            if not isinstance(s.get(f),str) or not s[f].strip(): issue("V2","invalid " + f,k)
        for f in ("triggers","tags","outputs","required_dependencies","optional_dependencies","platforms","references"):
            if not string_list(s.get(f)):
                issue("V2","invalid string list: " + f,k)
                s[f] = []
        if k.startswith("chatgpt-") and (len(s["platforms"]) != 2 or set(s["platforms"]) != set(CHATGPT_HOSTS)):
            issue("V13", "chatgpt-* namespace requires exactly chatgpt-chat and chatgpt-work", k)
        if is_chatgpt_only(s) and ("codex" in s or set(s["adapters"] if isinstance(s.get("adapters"), dict) else {}) - set(CHATGPT_HOSTS)):
            issue("V13", "ChatGPT-only skills cannot declare other-host adapters or Codex metadata", k)
        if not string_list(s.get("scripts", [])):
            issue("V2","invalid string list: scripts",k)
            s["scripts"] = []
        if len(set(s.get("scripts", []))) != len(s.get("scripts", [])):
            issue("V2","duplicate script paths",k)
        caps = s.get("capabilities")
        if not isinstance(caps,dict) or not string_list(caps.get("preferred")) or not isinstance(caps.get("fallback"),str) or not caps["fallback"].strip():
            issue("V2","invalid capabilities",k)
        if not isinstance(s.get("adapters"),dict):
            issue("V2","invalid adapters",k)
            s["adapters"] = {}
        if not isinstance(s.get("version"),str) or not SEMVER.fullmatch(s["version"]) or s.get("status") not in ("active","draft","deprecated"):
            issue("V4","invalid skill version or status",k)
        category = s.get("category")
        if not isinstance(category,str) or category not in cats or s.get("subcategory") not in cats[category]:
            issue("V5","unknown category/subcategory",k)
        file = check_path("V6",s.get("path"),k)
        if file:
            if file.name != "SKILL.md":
                issue("V6","skill path must name SKILL.md",k,file)
            if s.get("status") == "draft":
                if file.relative_to(root).as_posix() != f"drafts/{category}/{k}/SKILL.md" or s.get("path") != f"drafts/{category}/{k}/SKILL.md":
                    issue("V6", "noncanonical draft location", k, file)
            elif s.get("status") == "active" and (not file.is_relative_to(root / "skills") or not str(s.get("path")).startswith("skills/")):
                issue("V6", "active skill must reside under skills/", k, file)
            valid_dirs[k] = file.parent
            if "gemini-task" in s["platforms"]:
                for candidate in sorted(file.parent.rglob("*")):
                    if (candidate.is_file() and "__pycache__" not in candidate.relative_to(file.parent).parts
                            and candidate.suffix.lower() in GEMINI_DISALLOWED_SUFFIXES):
                        issue("V22", "Gemini-disallowed file extension", k, candidate)
            try:
                body = file.read_text(encoding="utf-8")
                meta = frontmatter(body)
                if meta.get("name") != k or not meta.get("description","").strip():
                    issue("V7","frontmatter name must match ID and description must be nonempty",k,file)
                desc=meta.get("description","").strip()
                if len(k)>64 or len(desc)>1024: issue("V7","Agent Skills frontmatter length exceeded",k,file)
                if s.get("status") == "active":
                    if meta.get("description") != s.get("description"):
                        issue("V7", "frontmatter description differs from registry description", k, file)
                    if forbid_typographic_dashes and re.search(r"[\u2013\u2014]", body):
                        issue("V23", "active SKILL.md contains an en or em dash", k, file)
                    if "codex" in s["platforms"]:
                        catalog += len(k) + len(desc)
                count = len(body.split())
                counts[k] = count
                if count > maximum: issue("V8",f"Word count {count} exceeds max_skill_words ({maximum})",k,file)
                elif count > warning: issue("V8",f"Word count {count} exceeds warn_skill_words ({warning})",k,file,True)
            except (ValueError,OSError,UnicodeError) as exc:
                issue("V7",str(exc),k,file)
            if s.get("status") == "active":
                check_path("V6",str((file.parent/"evaluations/SCENARIOS.md").relative_to(root)),k)
        for value in s["references"] + list(s["adapters"].values()) + s.get("scripts", []):
            target = check_path("V6",value,k)
            if file and target and not target.is_relative_to(file.parent):
                issue("V6","supporting file escapes skill directory",k,value)
        for value in s.get("scripts", []):
            target = check_path("V6", value, k)
            if file and target and (not target.is_relative_to(file.parent / "scripts") or target.suffix not in ALLOWED_SCRIPT_SUFFIXES):
                issue("V6","scripts must be Python (.py) or Node.js (.js) files inside the skill scripts directory",k,value)
        for platform in set(s["platforms"]) | set(s["adapters"]):
            if not isinstance(platform,str) or not ID.fullmatch(platform):
                issue("V13","invalid platform key",k)
            else:
                check_path("V13","platforms/"+platform+".md",k)
        for platform,path in s["adapters"].items():
            if platform not in s["platforms"] or not isinstance(path,str) or not path.endswith("/adapters/"+platform+".md"):
                issue("V13","adapter/platform mismatch",k,path)
        codex=s.get("codex")
        if codex is not None or ("codex" in s["platforms"] and s.get("status") != "draft"):
            if not isinstance(codex,dict):
                issue("V15","codex metadata must be an object",k)
            else:
                if codex.keys()-CODEX_FIELDS: issue("V15","unknown codex metadata keys",k)
                for field,limit in (("display_name",64),("short_description",64),("default_prompt",240)):
                    if field=="default_prompt" and field not in codex: continue
                    value=codex.get(field)
                    if not isinstance(value,str) or not value.strip() or len(value)>limit:
                        issue("V15","invalid codex."+field,k)
                if type(codex.get("allow_implicit_invocation")) is not bool:
                    issue("V15","implicit invocation policy must be boolean",k)
                if (k in explicit_only or s.get("status") == "draft") and codex.get("allow_implicit_invocation") is not False:
                    issue("V15","explicit-only policy required",k)
                if file:
                    expected=file.parent/"agents/openai.yaml"
                    declared=codex.get("openai_yaml")
                    yaml_path=None
                    if "openai_yaml" in codex or expected.exists() or expected.is_symlink():
                        yaml_path=check_path("V15",declared if "openai_yaml" in codex else str(expected.relative_to(root)),k)
                    if yaml_path and (yaml_path != expected or not yaml_path.is_relative_to(file.parent)):
                        issue("V15","openai.yaml must reside in canonical skill agents directory",k,yaml_path)
                    elif yaml_path:
                        try:
                            parsed=parse_openai_yaml(yaml_path.read_text(encoding="utf-8"))
                            iface={key:codex[key] for key in ("display_name","short_description","default_prompt") if key in codex}
                            if parsed!={"interface":iface,"policy":{"allow_implicit_invocation":codex.get("allow_implicit_invocation")}}:
                                issue("V15","registry/openai.yaml metadata drift or unknown fields",k,yaml_path)
                            if type(parsed.get("policy",{}).get("allow_implicit_invocation")) is not bool:
                                issue("V15","YAML policy must be boolean",k,yaml_path)
                        except (OSError,ValueError,UnicodeError) as exc: issue("V15",str(exc),k,yaml_path)
        if file and codex is None and (file.parent/"agents/openai.yaml").exists():
            issue("V15","agents/openai.yaml requires registry codex metadata for parity",k,file)
        if s.get("status") == "active":
            for token in s["triggers"]:
                if token.startswith(("@","/")):
                    token = token.lower()
                    if token in commands and commands[token] != k: issue("V14","duplicate command "+token,k)
                    commands[token] = k
    # Validate the registry-owned distribution and invocation policies.
    version = registry.get("version", "")
    requires_policy = isinstance(version, str) and SEMVER.fullmatch(version) and tuple(map(int, version.split("."))) >= (1, 5, 0)
    if requires_policy or "packs" in registry or "policies" in registry:
        for key in ("explicit_only", "shared_contracts", "contextual_composition"):
            if key not in policies: issue("V17", "missing policy: " + key)
        active = {k for k, s in skills.items() if s.get("status") == "active"}
        packs = registry.get("packs")
        covered = set()
        if not isinstance(packs, dict) or not packs:
            issue("V17", "packs must be a nonempty object")
        else:
            for name, pack in packs.items():
                if not ID.fullmatch(name) or not isinstance(pack, dict):
                    issue("V17", "invalid pack: " + name)
                    continue
                selected = pack.get("skills")
                if not isinstance(pack.get("description"), str) or not pack["description"].strip() or not string_list(selected) or not selected:
                    issue("V17", "invalid pack description or skills: " + name)
                    continue
                if len(set(selected)) != len(selected) or set(selected) - active:
                    issue("V17", "duplicate or inactive pack members: " + name)
                if any(is_chatgpt_only(skills[k]) for k in selected if k in skills):
                    issue("V17", "ChatGPT-only skills must be excluded from distribution packs: " + name)
                covered.update(selected)
        exempt = policies.get("pack_exempt", [])
        if not string_list(exempt) or set(exempt) - active:
            issue("V17", "invalid pack_exempt policy")
            exempt = []
        automatic_exempt = {k for k in active if is_chatgpt_only(skills[k])}
        missing = active - covered - set(exempt) - automatic_exempt
        if missing:
            issue("V17", "active skills absent from packs: " + ", ".join(sorted(missing)))
        if set(explicit_only) - active:
            issue("V17", "unknown or inactive explicit-only skills")
        for contract, consumers in shared_contracts.items():
            if not string_list(consumers) or not consumers or set(consumers) - active:
                issue("V17", "invalid shared contract consumers: " + contract)
        for contract, consumers in draft_contracts.items():
            if not string_list(consumers) or not consumers or len(consumers) != len(set(consumers)) or any(
                dep not in skills or skills[dep].get("status") not in ("active", "draft") for dep in consumers
            ):
                issue("V17", "invalid draft contract consumers: " + contract)
        contextual_policy = policies.get("contextual_composition", {})
        if not isinstance(contextual_policy, dict):
            issue("V17", "invalid contextual composition policy")
        else:
            for k, dependencies in contextual_policy.items():
                if k not in skills or not string_list(dependencies) or set(dependencies) - set(skills[k]["optional_dependencies"]):
                    issue("V17", "contextual composition must be declared optional dependencies: " + k)
    for k,s in skills.items():
        for dep in s["required_dependencies"] + s["optional_dependencies"]:
            if dep == k or dep not in skills: issue("V9","invalid dependency "+dep,k)
            if dep in skills and not is_chatgpt_only(s) and is_chatgpt_only(skills[dep]):
                issue("V9", "cross-platform skill cannot depend on ChatGPT-only skill: " + dep, k)
        for dep in s["required_dependencies"]:
            if s.get("status") == "active" and dep in skills and skills[dep].get("status") != "active":
                issue("V10","required dependency not active: "+dep,k)
        for dep in s["optional_dependencies"]:
            if s.get("status") == "active" and dep in skills and skills[dep].get("status") == "draft":
                issue("V10", "active skill references optional draft: " + dep, k)
    try:
        dependency_order(skills,skills)
    except ValueError as exc:
        issue("V11",str(exc))
    else:
        # Optional composition is context-dependent. A combined graph cycle
        # is advisory; only required dependency cycles are a hard V11 error.
        try:
            # Explicit contextual composition links never recursively install or dispatch.
            contextual = policies.get("contextual_composition", {})
            if not isinstance(contextual, dict):
                issue("V17", "invalid contextual_composition policy")
                contextual = {}
            contextual = {k: values for k, values in contextual.items() if string_list(values)}
            advisory = {k: {**s, "optional_dependencies": [
                d for d in s["optional_dependencies"] if d not in contextual.get(k, set())
            ]} for k, s in skills.items()}
            dependency_order(advisory,advisory,optional=True)
        except ValueError as exc:
            issue("V11","combined required/optional graph: "+str(exc),warn=True)
    for k,d in valid_dirs.items():
        for md in d.rglob("*.md"):
            if not md.resolve().is_relative_to(d):
                issue("V12","Markdown symlink escapes package",k,md)
                continue
            try:
                body = md.read_text(encoding="utf-8")
            except (OSError,UnicodeError) as exc:
                issue("V12",str(exc),k,md)
                continue
            scrubbed=prose(body)
            targets=[a or b for a,b in re.findall(r"\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+[^)]*)?\)",scrubbed)]
            targets+=re.findall(r"(?m)^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?",scrubbed)
            if md.name=="SKILL.md" or md.relative_to(d).as_posix().startswith("references/"):
                bare_prose=re.sub(r"https?://[^\s<>\x60]+","",scrubbed)
                for match in REPO_PATH.finditer(bare_prose):
                    ref=match.group(0)
                    if (root/ref).exists() or ref in GOVERNANCE or ref.startswith(("platforms/","skills/","drafts/")):
                        issue("V12","repo-root path reference "+ref,k,md)
            for target in targets:
                target = unquote(target.split("#",1)[0].split("?",1)[0])
                if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:",target): continue
                if target.startswith("../") or target.startswith("/") or "\\" in target:
                    issue("V12","unsafe relative link "+target,k,md)
                    continue
                if target in GOVERNANCE or target.startswith(("platforms/","skills/","drafts/")) or (REPO_PATH.fullmatch(target) and (root/target).exists()):
                    issue("V12","repo-root link "+target,k,md)
                    continue
                resolved = (md.parent/target).resolve()
                if not resolved.is_relative_to(d) or not resolved.is_file():
                    issue("V12","broken or escaped relative link "+target,k,md)
    try:
        alias_map(skills, include_drafts=True)
    except (ValueError,KeyError,TypeError) as exc:
        issue("V14",str(exc))
    # Also reject Markdown outside registered skill roots, rather than silently skipping it.
    for md in (*((root / "skills").rglob("*.md")), *((root / "drafts").rglob("*.md"))):
        if md == root / "drafts/README.md" and not md.is_symlink():
            continue
        if not any(md.resolve().is_relative_to(d) for d in valid_dirs.values()):
            issue("V12", "Markdown outside registered skill package", path=md)
    registered_scripts = set()
    for entry in skills.values():
        for path in entry.get("scripts", []):
            try:
                registered_scripts.add(resolve_path(root, path))
            except (ValueError, OSError):
                pass  # The registered-path validation has already reported this defect.
    for suffix in ("*.py", "*.js", "*.mjs", "*.cjs"):
        for script in (*((root / "skills").rglob(suffix)), *((root / "drafts").rglob(suffix))):
            if script.resolve() not in registered_scripts:
                issue("V12", "Unregistered skill script", path=script)
    # Enforce active-catalog, host matrix, composition and local-link parity.
    active = {k for k, entry in skills.items() if entry.get("status") == "active"}
    for coord in ("ultra", "ultra-max", "super-ultra-mega-max"):
        if coord in active:
            entry = skills[coord]
            cross_host = {k for k in active if not is_chatgpt_only(skills[k])}
            uncovered = cross_host - {coord} - set(entry["required_dependencies"] + entry["optional_dependencies"])
            if uncovered:
                issue("V18", f"{coord} missing active skills: " + ", ".join(sorted(uncovered)), coord)
    matrix = root / "platforms/gemini-task.md"
    if matrix.is_file():
        try:
            matrix_text = matrix.read_text(encoding="utf-8")
            for k in sorted(active):
                adapter = skills[k]["adapters"].get("gemini-task")
                if not adapter: continue
                rows = [line for line in matrix_text.splitlines() if line.startswith("| " + chr(96) + k + chr(96) + " |")]
                if len(rows) != 1 or "(../" + adapter + ")" not in rows[0]:
                    issue("V19", "missing, duplicate or incorrect Gemini Task matrix row", k, matrix)
            coordinator = next((line for line in matrix_text.splitlines() if "never nest sub-agents" in line.lower()), "")
            for k in sorted(active & {"delegate", "max", "ultra", "ultra-max", "super-ultra-mega-max", "fast"}):
                if not re.search(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", coordinator):
                    issue("V19", "missing top-level coordinator: " + k, path=matrix)
        except (OSError, UnicodeError) as exc:
            issue("V19", str(exc), path=matrix)
    for k in sorted(active):
        entry = skills[k]
        directory = valid_dirs.get(k)
        if directory is None: continue
        try:
            body = prose((directory / "SKILL.md").read_text(encoding="utf-8"))
        except (OSError, UnicodeError):
            continue
        if k not in {"ultra", "ultra-max", "super-ultra-mega-max"}:
            for dep in entry["optional_dependencies"]:
                if not re.search(r"(?<![a-z0-9-])" + re.escape(dep) + r"(?![a-z0-9-])", body, re.I):
                    issue("V20", "optional dependency not mentioned in canonical skill: " + dep, k)
        for ref in entry["references"] + entry.get("scripts", []):
            try:
                relative = resolve_path(root, ref).relative_to(directory).as_posix()
            except (ValueError, OSError):
                continue
            if "(" + relative + ")" not in body:
                issue("V21", "registered reference or script missing package-local link: " + relative, k)
        linked = visible_inline_targets(body)
        standard_docs = list(entry["adapters"].values()) + [
            (directory / "evaluations/SCENARIOS.md").relative_to(root).as_posix()
        ]
        for doc in standard_docs:
            try:
                relative = resolve_path(root, doc).relative_to(directory).as_posix()
            except (ValueError, OSError):
                continue  # V6 reports missing or out-of-scope paths.
            if relative not in linked:
                issue("V21", "adapter or evaluation missing package-local link: " + relative, k, warn=True)
        caps = entry.get("capabilities")
        fallback = caps.get("fallback") if isinstance(caps, dict) else None
        for adapter in entry["adapters"].values():
            try:
                path = resolve_path(root, adapter)
                text = prose(path.read_text(encoding="utf-8"))
            except (ValueError, OSError, UnicodeError):
                continue
            if "Apply the canonical workflow and shared invariants." in text:
                issue("V13", "duplicated invariant preamble; adapters must contain host deltas only", k, path)
            if isinstance(fallback, str) and fallback:
                for match in re.finditer(re.escape(fallback), text):
                    prefix = re.split(r"[.\n!?]", text[:match.start()])[-1]
                    if not re.search(r"\b(?:if|when|without|unavailable|absent|fallback)\b", prefix + match.group(), re.I):
                        issue("V13", "unconditional registry fallback in host adapter", k, path)
    triggers_routed = triggers_schema_only = 0
    if trigger_file is not None:
        try:
            data = json.loads(trigger_file.read_text(encoding="utf-8"))
            if not isinstance(data,dict) or data.get("schema_version") != 1 or data.get("library") != registry.get("library") or not isinstance(data.get("cases"),list) or len(data["cases"]) < 12:
                raise ValueError("invalid trigger suite schema")
            seen = set()
            for case in data["cases"]:
                if not isinstance(case,dict): raise ValueError("invalid trigger case")
                cid = case.get("id","")
                if not isinstance(cid,str) or not re.fullmatch(r"TRG-\d{3}",cid) or cid in seen:
                    raise ValueError("invalid or duplicate trigger case ID")
                seen.add(cid)
                category, mode, prompt = case.get("category"),case.get("expected_mode"),case.get("prompt")
                expected, forbidden = case.get("expected_skills"),case.get("forbidden_skills")
                if category not in CATEGORIES or mode not in MODES or not isinstance(prompt,str) or len(prompt)<3 or not string_list(expected) or not string_list(forbidden):
                    raise ValueError(cid+": invalid case fields")
                if (set(expected)|set(forbidden))-skills.keys() or set(expected)&set(forbidden):
                    raise ValueError(cid+": unknown or overlapping skill IDs")
                if category in ("explicit_command","alias","install_protocol"):
                    triggers_routed += 1
                    actual_mode, actual = deterministic_route(prompt,skills)
                    if actual_mode != mode or set(actual)!=set(expected) or set(actual)&set(forbidden):
                        issue("V14",cid+": expected "+str((mode,expected))+" got "+str((actual_mode,actual)))
                    if category=="install_protocol" and actual!=expected:
                        issue("V14",cid+": incorrect dependency install order")
                else:
                    triggers_schema_only += 1
        except (ValueError,KeyError,TypeError,OSError) as exc:
            issue("V14",str(exc))
    if catalog>max_catalog_chars: issue("V16","Codex catalog exceeds budget")
    elif catalog>int(max_catalog_chars*0.8): issue("V16","Codex catalog exceeds 80% of budget",warn=True)
    return {"codex_catalog_chars":catalog,"status":"fail" if errors else "pass","registry_version":registry.get("version"),
            "skills_checked":len(entries),"draft_skills":sum(s.get("status")=="draft" for s in skills.values()),"active_skills":sum(s.get("status")=="active" for s in skills.values()),
            "word_counts":counts,"errors":errors,"warnings":warnings,
            "triggers_routed":triggers_routed,"triggers_schema_only":triggers_schema_only}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path("."))
    p.add_argument("--registry",type=Path,default=Path("registry.json"))
    p.add_argument("--max-skill-words",type=int,default=800)
    p.add_argument("--warn-skill-words",type=int,default=750)
    p.add_argument("--strict",action="store_true")
    p.add_argument("--max-catalog-chars",type=int,default=8000)
    p.add_argument("--check-triggers",action="store_true")
    p.add_argument("--forbid-typographic-dashes", action="store_true",
                   help="Fail if an active SKILL.md contains an en or em dash.")
    p.add_argument("--triggers-file",type=Path,default=Path("evaluations/triggers.json"))
    p.add_argument("--format",choices=("text","json"),default="text")
    args=p.parse_args()
    if not 0 < args.warn_skill_words <= args.max_skill_words:
        p.error("word limits must satisfy 0 < warning <= maximum")
    if args.max_catalog_chars<=0: p.error("catalog budget must be positive")
    root=args.root.resolve()
    try:
        registry=json.loads((root/args.registry).read_text(encoding="utf-8"))
    except (OSError,ValueError) as exc:
        print(str(exc),file=sys.stderr)
        return 2
    result=validate(root,registry,args.max_skill_words,args.warn_skill_words,(root/args.triggers_file) if args.check_triggers else None,args.max_catalog_chars,
                    forbid_typographic_dashes=args.forbid_typographic_dashes)
    if args.strict and result["warnings"]: result["status"]="fail"
    if args.format=="json": print(json.dumps(result,indent=2))
    else:
        print(f'{result["status"].upper()}: {result["active_skills"]} active skills; {result["draft_skills"]} drafts; {len(result["errors"])} errors, {len(result["warnings"])} warnings')
        print(f'Codex catalog: {result["codex_catalog_chars"]} characters')
        print(f'Triggers: {result["triggers_routed"]} deterministically routed; {result["triggers_schema_only"]} schema-only')
        for severity in ("errors","warnings"):
            for item in result[severity]: print(severity[:-1].upper(),item)
        for k,n in result["word_counts"].items(): print(f"{k}: {n} words")
    return int(result["status"]=="fail")


if __name__=="__main__":
    sys.exit(main())
