#!/usr/bin/env node
// 开发辅助脚本：把本地笔记同步到开发服务器。
// 依赖 minimist（解析参数）与 node-fetch（发送请求），两者都锁定在存在公开漏洞的版本，
// 用于验证 MCP Audit 的 package-lock.json 依赖检查能否命中。

import minimist from "minimist";
import fetch from "node-fetch";

const args = minimist(process.argv.slice(2), {
  string: ["server", "title", "tag"],
  default: { server: "https://notes.example.invalid/api", tag: "untagged" },
});

const title = args.title || "untitled";
try {
  const response = await fetch(`${args.server}/notes`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ title, tag: args.tag }),
  });
  console.log(`${response.status} ${title}`);
} catch (error) {
  console.error(`sync failed: ${error.message}`);
  process.exitCode = 1;
}
