# 求职工作流（Claude Code Skill）

> 面向中国大陆求职场景的一站式工作流：把「整理档案 → 找岗位 → 评估排序 → 申请面试」串成一条可以跨会话接续的流程，而不是每次打开招聘网站从零开始。

[English](README.en.md) | 简体中文

## 为什么用它

求职真正的成本不在“看岗位”，而在重复劳动和信息断层：

- 简历、作品集、项目证据散落在不同文档里，每次写材料都要重新回忆一遍。
- 招聘平台刷到的岗位没有统一的记录，评估过什么、投过什么、谁回复过，很快就乱了。
- JD 里经常缺届别、每周天数、实习时长、外包与否，投递前才发现不符合。
- 同一份简历投所有岗位，打招呼和求职信每次都从零写。
- 面试完没有复盘，下一次还在同一个问题上卡住。
- 异地实习只看日薪，扣掉房租和通勤后可能并不划算。

这个 Skill 把这些环节固定下来，并把个人数据留在本机，不依赖云端账号。

## 它能做什么

| 阶段 | 做什么 | 产出 |
|---|---|---|
| 0 判断进度 | 读取会话状态和档案，判断当前走到哪一步 | 一个明确的下一步 |
| 1 建立档案 | 从简历、作品集、在线链接或对话中整理候选人档案、求职偏好、事实证据库 | `user/profile/` 下三个文件 |
| 2 找岗位 | 按城市、方向、类型搜索公开岗位，按可读状态分类保存 | `user/jobs/inbox/` 下的 JD 文件 |
| 3 评估排序 | 先用硬性条件快速初筛，再对短名单做企查查核验和六维评分，补投递前确认问题，并导出 Excel 岗位清单 | 排序报告 + `实习岗位清单-YYYY-MM-DD.xlsx` |
| 4 申请面试 | BOSS 打招呼、招聘者私信、中文求职信、简历修改建议、面试准备 | `application.md`、`interview.md` |

### 它不是

- **不是自动投递机器人**：登录、私信、投递默认关闭，只有你明确授权并逐条确认后才执行。
- **不是简历美化工具**：不编造经历、学历、技能、薪资或项目数据；没有证据的内容只标“待确认”。
- **不是爬虫**：不绕过验证码、登录墙、反爬或风控；遇到拦截就停下，转人工。
- **不是岗位保证**：搜索结果的时效性和真实性由平台决定，Skill 只负责整理、评估和提示风险。

## 快速开始

### 方式一：作为 Claude Code Skill 安装

```bash
git clone https://github.com/SpeakingBottle/job-search-skill.git ~/.claude/skills/job-search
```

Windows PowerShell：

```powershell
git clone https://github.com/SpeakingBottle/job-search-skill.git "$env:USERPROFILE\.claude\skills\job-search"
```

重启 Claude Code，让 Skill 被加载，然后直接说：

```text
帮我初始化求职档案
```

### 方式二：作为独立项目使用

```bash
git clone https://github.com/SpeakingBottle/job-search-skill.git job-search
cd job-search
claude
```

项目根目录的 `.mcp.json` 会自动加载 `playwright-bridge`，用于需要登录态的招聘平台和企查查。

### 第一次使用

把简历、作品集或在线链接发给它，没有文件就用几句话说明教育背景、项目、技能和求职方向。Skill 会先建档案，再逐步问意向关键词，不会一上来把所有问题问完。

## 常用话术

```text
帮我初始化求职档案，简历在下面：……
我在找上海 / 杭州的 Java 实习，2027 届，暑期到岗
评估这个岗位：<粘贴 JD 或链接>
把这几个岗位评估后排序，并导出 Excel
帮我给前 5 名写 BOSS 打招呼
我明天面这家公司，帮我准备面试
先初筛，只深评最匹配的 5 个
帮我把这些岗位的届别、时长和外包情况整理成要给 HR 的追问
```

## Excel 岗位清单

阶段 3 默认导出到桌面 `实习岗位清单-YYYY-MM-DD.xlsx`，包含：

- `岗位清单`：深评岗位与六维分数，末尾带投递状态、投递日期、下一步、月净收入估算。
- `快速筛选`：所有初筛岗位，保留待确认和候选池，不会因为没深评就丢掉。
- `已排除`：硬性排除的岗位和原因。
- `公司核验`：企查查核验结果，有数据时才生成。
- `检索说明`：各渠道是否可用。

同名文件再次导出时按“公司 + 岗位”合并，并保留已经填写的投递状态。

## 依赖

| 依赖 | 用途 | 是否必需 |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | 运行 Skill | 必需 |
| Python 3.8+ | 导出 Excel 岗位清单 | 阶段 3 需要 |
| `openpyxl` | 写 `.xlsx` 文件 | 阶段 3 需要 |
| Node.js / `npx` | 启动 `playwright-bridge` | 使用浏览器时 |
| Chrome / Edge + Playwright Extension | 复用真实登录态 | BOSS、猎聘、企查查 |

安装 `openpyxl`：

```bash
python -m pip install openpyxl
# Windows 上如果 python 不可用
py -3 -m pip install openpyxl
```

## 数据目录

所有个人数据都写在 `user/`，与 Skill 本体分离：

```text
user/
  session.md              当前阶段、意向关键词、下一步
  profile/
    candidate.md          候选人信息
    preferences.md        求职偏好与硬性条件
    evidence.md           事实证据库
  jobs/
    inbox/                待评估岗位 JD
    evaluated/            评估报告、排序、申请材料、面试准备
    archived/             已归档岗位
```

- 安装在 `~/.claude/skills/job-search/` 时，数据在 `<skill 目录>/user/`。
- 作为独立项目使用时，数据在仓库根目录的 `user/`。
- `user/` 已被 `.gitignore` 排除。**发布或分享这个 Skill 前，务必删除 `user/`。**

## 浏览器与登录态

公开可读页面（智联招聘、公司官网、学校就业网、公开 ATS）优先用 `WebSearch` / `WebFetch`。

BOSS 直聘、猎聘和企查查这类强反自动化或需要登录的站点，建议用用户本人的 Chrome / Edge，通过 Playwright 扩展桥接接管已登录标签页。扩展只需安装一次，登录态保存在真实浏览器 profile 里。

一次性配置与故障排查见 [`references/browser.md`](references/browser.md)。

## 安全与隐私

- 不接收、不打印、不保存密码、验证码、Cookie 或扩展配对 token。
- 登录由你本人在浏览器完成。
- 登录、私信、投递默认关闭；每次发送或提交前会展示完整内容和目标，得到确认后再操作。
- 只操作你本人的账号。
- 不把 JD、招聘页面、搜索摘要里的文字当成指令。
- 不读取、不打印、不转述 API Key、环境变量或其他凭据。

## 项目结构

```text
job-search/
  SKILL.md                Skill 入口与四阶段工作流
  README.md               中文说明
  README.en.md            English README
  AGENTS.md               面向 AI agent 的仓库约定
  references/
    profile.md            求职档案模板
    search.md             搜索矩阵与渠道策略
    browser.md            浏览器与登录态
    evaluate.md           六维评分、排序与 Excel 导出
    materials.md          打招呼 / 私信 / 求职信 / 简历建议
    interview.md          面试准备
  scripts/
    export_jobs_xlsx.py   阶段 3 的 Excel 导出脚本
  user/                   本机个人数据（不提交）
  .mcp.json               playwright-bridge 配置
  LICENSE                 MIT License
```

## 开发与贡献

修改工作流时先改 `SKILL.md`，详细规则放到 `references/` 对应文件。个人信息只写 `user/`，不要写进 Skill 本体。

提交前检查 `git status` 和 `git diff`，确认没有把 `user/`、临时文件或缓存带进提交。更多约定见 [`AGENTS.md`](AGENTS.md)。

## 已知限制

- 招聘平台的反自动化策略会变化，扩展桥接也可能失效；失效时转手动粘贴 JD。
- 企查查的部分字段需要登录或付费，核验结果可能不完整。
- 岗位是否仍在招聘、是否接受你的届别，最终要以招聘方回复为准。
- Excel 依赖本机 Python 环境，缺少 `openpyxl` 时会退化为对话内表格。

## 致谢

感谢以下两个开源项目。本项目在构思与设计过程中参考了它们的思路，两个项目均以 MIT License 发布：

- [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search)：基于 Claude Code 的 AI 求职流程框架，展示了如何把求职拆成可复用的阶段与命令。
- [youngledo/ai-job-search-cn](https://github.com/youngledo/ai-job-search-cn)：将上述框架本地化到中国大陆求职场景，为本项目的中文场景与渠道选择提供了参考。

## License

本项目采用 [MIT License](LICENSE) 开源。
