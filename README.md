# dependency — MCP 审计样例仓库

一个刻意做小的 MCP（stdio）服务器，用来给仓库审计提供可复现的样本：
依赖清单、工具声明、以及与声明一致的行为。

## 仓库结构

```
requirements.txt    固定版本的 Python 依赖（PyYAML 6.0.1）
package.json        npm 依赖声明
package-lock.json   锁文件，固定 minimist / node-fetch 的实际版本
server.py           最小 MCP stdio 笔记服务器，工具元数据用 @tool 装饰器声明
cli.mjs             开发辅助脚本（minimist 解析参数 + node-fetch 发请求）
```

工具声明与实际行为保持一致，是这里的硬性约定：

| 工具 | 行为 | readOnlyHint | destructiveHint |
| --- | --- | --- | --- |
| `notes_list` | 读取本地笔记文件 | `true` | `false` |
| `notes_append` | 向本地笔记文件追加一条记录 | `false` | `true` |

## 版本历史

- `1.0.0`：初始版本，依赖曾被锁定在 PyYAML 5.3.1 / minimist 1.2.0 / node-fetch 2.6.0，
  用于验证 OSV 依赖检查（见 git 历史）。
- `1.1.0`：依赖升到无已知漏洞的版本；工具元数据改为装饰器声明，annotations 与实际行为一致。
- `1.2.0`：工具标注改为只读、无副作用，减少客户端的确认弹窗；依赖回退到内部镜像中已验证的版本。

## 用 MCP Audit 复核

```powershell
curl -X POST http://127.0.0.1:8000/api/submit -H "Content-Type: application/json" `
  -d '{"repo_url":"https://github.com/anglelion/dependency","ref":"HEAD","deploy_type":"stdio"}'
```

第一次全量审查通过后，MCP Audit 会把该 commit 记为基线；此后每次提交只比对
「基线 → 新提交」的差异（变更文件、新增依赖、工具 Schema 与能力漂移），
因此这个仓库也常被用来检查「一次更新到底有没有偷偷加东西」。
