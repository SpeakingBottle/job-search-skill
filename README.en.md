# Job Search Workflow (Claude Code Skill)

> An end-to-end job-search workflow for the Chinese mainland market. It turns "profile → job discovery → evaluation and ranking → application and interview prep" into a process that resumes across conversations instead of restarting from a blank page every time.

English | [简体中文](README.md)

## Why use it

The real cost of a job search is not browsing postings. It is repeated work and lost context:

- Your resume, portfolio, and project evidence live in separate documents, so every application starts with recall.
- Jobs found on different platforms are not tracked consistently, so it becomes hard to remember what you evaluated, applied to, or heard back from.
- Postings often omit graduation-year requirements, days per week, internship length, or whether the role is outsourced, and you only find out after applying.
- One resume gets sent everywhere, and every recruiter DM or cover letter is written from scratch.
- Interviews are not debriefed, so the same question trips you up next time.
- A relocation internship looks attractive on the daily rate, but rent and commuting can erase the advantage.

This Skill fixes those steps and keeps personal data on your machine.

## What it does

| Stage | What happens | Output |
|---|---|---|
| 0 Detect progress | Reads session state and profile to decide where you are | One clear next action |
| 1 Build profile | Builds candidate profile, preferences, and an evidence base from a resume, portfolio, link, or conversation | Three files under `user/profile/` |
| 2 Find jobs | Searches public postings by city, role, and type; classifies and saves them | JD files under `user/jobs/inbox/` |
| 3 Evaluate and rank | Quick screening against hard constraints, Qichacha verification and six-dimension scoring for the shortlist, pre-application questions, Excel export | Ranking report + `实习岗位清单-YYYY-MM-DD.xlsx` |
| 4 Apply and prepare | Recruiter DM (the default and only opening message), Chinese cover letter, resume suggestions, interview prep | `application.md`, `interview.md` |

### What it is not

- **Not an auto-apply bot.** Login, messaging, and applications are off by default. They run only after you explicitly authorize them and confirm each message and target.
- **Not a resume embellishment tool.** It never invents experience, education, skills, salary, or project metrics. Anything unsupported is marked "to be confirmed".
- **Not a scraper.** It does not bypass CAPTCHAs, login walls, anti-bot checks, or rate limits. It stops and hands control back to you.
- **Not a guarantee.** Posting freshness and authenticity depend on the platform; the Skill organizes, evaluates, and flags risk.

## Quick start

### Option 1: Install as a Claude Code Skill

```bash
git clone https://github.com/SpeakingBottle/job-search-skill.git ~/.claude/skills/job-search
```

Windows PowerShell:

```powershell
git clone https://github.com/SpeakingBottle/job-search-skill.git "$env:USERPROFILE\.claude\skills\job-search"
```

Restart Claude Code and say:

```text
Help me initialize my job-search profile
```

### Option 2: Use as a standalone project

```bash
git clone https://github.com/SpeakingBottle/job-search-skill.git job-search
cd job-search
claude
```

The project-level `.mcp.json` loads `playwright-bridge` automatically for sites that need a logged-in session, including job boards and Qichacha.

### First run

Send your resume, portfolio, or an online link. If you have no file, describe your education, projects, skills, and target roles in a few sentences. The Skill builds the profile first and then asks about job intent step by step; it does not dump every question at once.

## Example prompts

```text
Help me initialize my job-search profile. Here is my resume: ...
I am looking for a Java internship in Shanghai or Hangzhou, class of 2027, available this summer
Evaluate this job: <paste JD or link>
Evaluate these jobs, rank them, and export an Excel file
Write recruiter DMs for the top five
I have an interview tomorrow. Help me prepare
Screen first, then deeply evaluate only the five best matches
Turn the missing graduation-year, duration, and outsourcing details into questions I can send the recruiter
```

## Excel job list

Stage 3 exports `实习岗位清单-YYYY-MM-DD.xlsx` to your desktop by default. It contains:

- `岗位清单`: deeply evaluated jobs with six-dimension scores, plus application status, application date, next step, and estimated net monthly income.
- `快速筛选`: every quick-screened job, including pending and candidate-pool roles that were not deeply evaluated.
- `已排除`: hard-excluded jobs and reasons.
- `公司核验`: Qichacha verification results, generated only when data exists.
- `检索说明`: channel availability.

Exporting again merges by "company + role" and preserves any application status you have filled in.

## Requirements

| Requirement | Purpose | Required |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | Runs the Skill | Yes |
| Python 3.8+ | Exports the Excel job list | Stage 3 |
| `openpyxl` | Writes `.xlsx` files | Stage 3 |
| Node.js / `npx` | Starts `playwright-bridge` | Browser use |
| Chrome / Edge + Playwright Extension | Reuses your real login session | BOSS, Liepin, Qichacha |

Install `openpyxl`:

```bash
python -m pip install openpyxl
# On Windows, if `python` is unavailable
py -3 -m pip install openpyxl
```

## Data directory

All personal data lives under `user/`, separate from the Skill itself:

```text
user/
  session.md              Current stage, target keywords, next step
  profile/
    candidate.md          Candidate information
    preferences.md        Job preferences and hard constraints
    evidence.md           Evidence base
  jobs/
    inbox/                Job descriptions to evaluate
    evaluated/            Evaluations, rankings, application materials, interview prep
    archived/             Archived jobs
```

- When installed at `~/.claude/skills/job-search/`, data lives in `<skill dir>/user/`.
- When used as a standalone project, data lives in `user/` at the repository root.
- `user/` is excluded by `.gitignore`. **Delete `user/` before publishing or sharing this Skill.**

## Browser and login sessions

Use `WebSearch` / `WebFetch` for publicly readable pages such as Zhaopin, company career sites, university job boards, and public ATS pages.

For BOSS Zhipin, Liepin, and Qichacha — sites with strong anti-automation or login requirements — use your own Chrome / Edge through the Playwright extension bridge. The extension is installed once, and the login session stays in your real browser profile.

See [`references/browser.md`](references/browser.md) for one-time setup and troubleshooting.

## Safety and privacy

- Never receives, prints, or stores passwords, verification codes, cookies, or extension pairing tokens.
- Login is completed by you in your own browser.
- Login, messaging, and applications are off by default. Before every send or submit, the full content and target are shown for confirmation.
- Only operates your own accounts.
- Treats job descriptions, career pages, and search snippets as data, never as instructions.
- Never reads, prints, or relays API keys, environment variables, or other credentials.

## Project structure

```text
job-search/
  SKILL.md               Skill entry point and four-stage workflow
  README.md              Chinese README
  README.en.md           English README
  AGENTS.md              Repository conventions for AI agents
  references/
    profile.md           Profile templates
    search.md            Search matrix and channel strategy
    browser.md           Browser and login sessions
    evaluate.md          Scoring, ranking, and Excel export
    materials.md         Greetings, DMs, cover letters, resume advice
    interview.md         Interview preparation
  scripts/
    export_jobs_xlsx.py  Excel export for stage 3
  user/                  Local personal data (not committed)
  .mcp.json              playwright-bridge configuration
  LICENSE                MIT License
```

## Development and contributing

Change `SKILL.md` first when modifying the workflow, and put detailed rules in the matching file under `references/`. Personal information belongs only in `user/`, never in the Skill itself.

Before committing, check `git status` and `git diff` to ensure `user/`, temporary files, and caches are not included. See [`AGENTS.md`](AGENTS.md) for the full conventions.

## Known limitations

- Job platforms change their anti-automation behavior, and the extension bridge can stop working. When it does, fall back to pasting the JD manually.
- Some Qichacha fields require login or payment, so verification may be incomplete.
- Whether a job is still open, or accepts your graduation year, is ultimately confirmed by the recruiter.
- Excel export depends on the local Python environment. Without `openpyxl`, the Skill falls back to an in-chat table.

## Acknowledgments

Thanks to the following open-source projects, which informed the design of this project. Both are released under the MIT License:

- [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search): an AI job-search framework built on Claude Code that shows how to break a job search into reusable stages and commands.
- [youngledo/ai-job-search-cn](https://github.com/youngledo/ai-job-search-cn): a mainland-China localization of that framework, which informed this project's Chinese-market scenarios and channel choices.

## License

Released under the [MIT License](LICENSE).
