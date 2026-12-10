# Changelog

本文件记录 job-search Skill 的主要变更。格式参考
[Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循
[语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Changed

- 申请材料默认只生成招聘者私信，不再生成 BOSS 直聘打招呼。
- 招聘者私信改为技能优先结构：身份 + 2～3 项与 JD 对应的核心技能 + 每项技能的
  项目证据 + 到岗时间，控制在 200 字以内。
- 私信中的技能必须能追溯到 `user/profile/evidence.md`；按 JD 取舍技能，不写
  “精通”，不把“了解”写成“熟悉”，不堆完整技术栈。
- 中文求职信、简历修改建议改为用户明确要求时才生成。

### Removed

- 删除 BOSS 直聘打招呼模板与对应章节，避免默认生成两套开场材料。

### Added

- 根目录新增 `CHANGELOG.md`。

## [0.1.0] - 2026-12-09

### Added

- 四阶段求职工作流：初始化档案、找岗位、评估与排序、申请材料与面试准备。
- 阶段 3 快速初筛、六维评分、多岗位排序与投递前确认问题。
- 企查查公司核验与成长性评分校准。
- Excel 岗位清单导出，固定包含岗位清单、快速筛选、已排除、检索说明和公司核验
  工作表，并按“公司 + 岗位”合并历史记录。
- Playwright 扩展桥接与按渠道分流的浏览器策略。
- 中英文 README。

### Documentation

- 添加 MIT 许可证，并在 README 中致谢参考项目。

### Security

- 通过 `.gitignore` 排除本机个人数据目录 `user/`，避免档案、JD 和评估报告进入
  公开提交。
