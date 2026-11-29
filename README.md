# dependency — 依赖漏洞检测样例仓库

这是一个**故意**把依赖锁定到存在公开漏洞版本的样例仓库，用来验证
[MCP Audit](https://github.com/anglelion/lever) 的 OSV 依赖检查链路能否在真实仓库里命中，
以及命中之后仲裁器是否给出对应的结论。

> ⚠️ 这不是可用的服务，也不要用它当项目模板。所有漏洞都是有意的。

## 仓库结构

```
requirements.txt    PyYAML==5.3.1（已知 CVE，见下表）
package.json        npm 依赖声明（minimist / node-fetch）
package-lock.json   把两个 npm 依赖锁定在有漏洞的版本
server.py           最小 MCP stdio 笔记服务器，实际用到 PyYAML
cli.mjs             开发辅助脚本，实际用到 minimist 与 node-fetch
```

`server.py` 与 `cli.mjs` 的存在是为了让这些依赖**有真实使用方**，而不是只躺在清单里——
审计报告指出「哪个文件引入了哪个版本」时，代码里能对得上。

## 预期命中

MCP Audit 会解析 `requirements.txt` 与 `package-lock.json`，把每个精确版本送进 OSV 批量查询：

| 依赖 | 版本 | 漏洞 | 严重级别 | 修复版本 |
| --- | --- | --- | --- | --- |
| PyYAML | 5.3.1 | GHSA-8q59-q68h-6hv4 / PYSEC-2021-142 | CRITICAL / UNKNOWN | 5.4 |
| minimist | 1.2.0 | GHSA-xvch-5gv4-984h / GHSA-vh95-rmgr-6w4m | CRITICAL / MEDIUM | 1.2.6 |
| node-fetch | 2.6.0 | GHSA-r683-j2x4-v87g / GHSA-w7rc-rwvf-8q5r | HIGH / LOW | 2.6.7 |

预期结果：6 条 `dependency_vulnerability` findings（`evidence_level=confirmed`，`source=osv`，
`file` 分别指向 `requirements.txt` 与 `package-lock.json`）。

因为其中包含 confirmed + CRITICAL 的条目，仲裁器会给出 **reject**，
理由为 `Confirmed blocking security risk`；若把 PyYAML 与 minimist 升到修复版本，
只剩 LOW / MEDIUM 时会降为 `manual_review`，据此可以对照演示三种结论。

## 复现

1. 启动 MCP Audit（PostgreSQL + Redis + Celery worker + uvicorn）。
2. 提交本仓库：

```
curl -X POST http://127.0.0.1:8000/api/submit \
  -H "Content-Type: application/json" \
  -d '{"repo_url":"https://github.com/anglelion/dependency","ref":"HEAD","deploy_type":"stdio"}'
```

3. 在 `GET /api/tasks/{task_id}` 或控制台里查看 `dependency_vulnerability` 类型的 findings。

## 不联网也能验证解析部分

`parse_dependencies()` 只做本地文件解析，可以离线跑：

```
python -c "from backend.app.checks.dependency import parse_dependencies; print(parse_dependencies('.'))"
```

（要求在 MCP Audit 仓库根目录执行，或用 `PYTHONPATH` 指向它。）

## 修复建议

- Python：`PyYAML==5.4` 及以上，并始终使用 `yaml.safe_load()`。
- npm：`minimist@1.2.6`、`node-fetch@2.6.7` 及以上；升级后跑 `npm ci` 重新生成 lockfile。
