# 浏览器与登录态

这份文档解决两类问题：

1. BOSS 直聘、猎聘 在受控浏览器里跳 `about:blank`（反自动化）。
2. 关掉对话后 Cookie 丢失，下次又要重新登录（临时 profile）。

## 三种模式

| 模式 | 适用 | 登录态 | 反自动化 | 配置 |
|---|---|---|---|---|
| `WebSearch` / `WebFetch` | 公开可读页（智联、官网、学校就业网、公开 ATS） | 不涉及 | 不涉及 | 无 |
| 扩展桥接 `--extension` | BOSS、猎聘、需要登录的页面 | 复用用户真实浏览器，持久 | 最接近真人 | 装一次扩展 |
| 持久化受控浏览器 `--user-data-dir` | 不需要登录的交互页面 | 固定目录，可持久 | 仍可能被识别 | 加一个参数 |

默认优先级：公开页用 `WebFetch`；需要登录或强反自动化的站点用扩展桥接；扩展不可用
就转手动。

## 扩展桥接（推荐）

### 一次性配置

1. 在 Chrome / Edge 安装 **Playwright Extension**：
   - Chrome Web Store：https://chromewebstore.google.com/detail/playwright-extension/mmlmfjhmonkocbjadbfplnigmagldckm
   - 扩展 ID：`mmlmfjhmonkocbjadbfplnigmagldckm`
2. 本项目的 `.mcp.json` 已经配好桥接服务：

   ```json
   {
     "mcpServers": {
       "playwright-bridge": {
         "type": "stdio",
         "command": "npx",
         "args": ["@playwright/mcp@latest", "--extension"]
       }
     }
   }
   ```

3. 重启 Claude Code，让 `playwright-bridge` 加载。项目级 MCP 服务首次使用需要用户在
   客户端里批准。
4. 正常打开 Chrome / Edge，登录 BOSS 直聘、猎聘，停留在要操作的页面。
5. 第一次调用 `playwright-bridge` 的浏览器工具时，浏览器会弹出连接确认；由用户选择
   允许的标签页或标签组。
6. 之后 Cookie 存在用户真实浏览器的 profile 里，关掉对话、重启客户端都不需要重新
   登录。

### 可选：跳过重复授权

扩展图标里会显示 `PLAYWRIGHT_MCP_EXTENSION_TOKEN`。用户可以自己把它填进
`.mcp.json` 对应服务的 `env`，减少每次连接确认。**不要让用户把 token 发到对话里，
也不要把它写进仓库。**

### 使用规则

- 需要浏览器时优先选 `playwright-bridge` 的工具（`mcp__playwright-bridge__*`）。
- 不要用插件自带的 `playwright` 服务去开 BOSS / 猎聘：它没有 `--extension`，默认
  临时 profile，既容易被识别，也不保存登录态。
- 只操作当前标签页或用户批准的范围，不要遍历用户其他标签页。
- 按正常人工频率访问；遇到验证码、登录墙、风控提示就停止，交回用户。

## 企查查 / 工商核验

阶段 3 核验公司时，企查查用 `playwright-bridge` 打开，不要用 `WebFetch`：企查查会拦截
普通抓取，返回登录页或空页面。

```text
搜索：https://www.qcc.com/web/search?key=<公司全名>
详情：从搜索结果点第一条匹配的企业，进入 /firm/<id>.html
```

- 未登录也能看到统一社会信用代码、成立日期、注册资本、登记状态、员工人数、企业规模、
  司法案件、经营异常等公开信息；付费字段看不到就跳过。
- 只读公开信息，不点“导出”、不批量翻页、不绕过登录或验证码。
- 遇到验证码、登录墙或访问限制就停止，让用户手动贴工商信息，按“待确认”记录。
- 核验结果写进 `user/jobs/evaluated/` 的报告和 Excel 的“公司核验”工作表。

## 持久化受控浏览器（备选）

如果不想装扩展，只是想让公开页的登录态别丢，可以给 MCP 加固定目录：

```json
{
  "mcpServers": {
    "playwright-persist": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "@playwright/mcp@latest",
        "--user-data-dir",
        "C:/Users/<用户名>/.claude/browser-profile/job-search"
      ]
    }
  }
}
```

注意：

- 这不是 BOSS / 猎聘 的稳定方案，仍可能被识别并跳 `about:blank`。
- 同一个 profile 同时只能被一个浏览器实例使用。
- 不要把个人 profile 目录提交到仓库。

## 验证清单

- [ ] Chrome / Edge 里能看到 Playwright Extension 图标。
- [ ] `claude mcp list` 里 `playwright-bridge` 是已连接状态。
- [ ] 浏览器已登录 BOSS / 猎聘，且停在目标页。
- [ ] 第一次调用时已批准连接，并选中正确标签页。
- [ ] 在页面间跳转后没有出现 `about:blank`。

## 故障排查

| 现象 | 可能原因 | 处理 |
|---|---|---|
| `about:blank` | 用了没有扩展的受控浏览器，或站点识别到自动化 | 改用 `playwright-bridge`；仍失败就转手动 |
| 提示扩展未连接 | 扩展没装、浏览器没开、或首次未批准 | 装扩展、打开浏览器、重新调用并批准 |
| 每次都要重新登录 | 用的是临时 profile 的 `playwright` 服务 | 改用扩展桥接，或给服务加 `--user-data-dir` |
| 两个 Playwright 服务混淆 | 插件自带 `playwright` 与项目 `playwright-bridge` 同时存在 | 只调用 `playwright-bridge`；必要时在客户端里禁用插件服务 |
| `npx` 首次启动慢 | 正在下载 `@playwright/mcp` | 等待首次下载完成，之后会走缓存 |
| 多个 Chrome profile | 默认选最后使用且装了扩展的 profile | 用 `--profile-dir-name "Profile 1"` 指定 |

## 兜底：手动渠道

扩展不可用、用户不想装、或站点仍然拦截时，走手动：

```text
这两个渠道我不自动打开了。你在自己浏览器里搜索，把岗位链接或 JD 正文贴给我，
我按同一套标准评估、排序、写材料。
```

手动贴进来的 JD 按 `manual_required` 保存，保留来源链接和粘贴日期，不要补写缺失
内容。
