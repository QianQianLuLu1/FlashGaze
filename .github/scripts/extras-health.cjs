// The tracking issue, alert tickets and PRs can all carry the same label.
const marker = '<!-- flashgaze:extras-health-alert:v1 -->'

// GitHub limits Issue bodies to 65,536 characters. Preserve the alert marker
// and link the run containing the unabridged JSON artifacts.
function issueBody(text, context) {
  const body = marker + '\n' + text
  if (body.length <= 65000) return body
  const { owner, repo } = context.repo
  const url = 'https://github.com/' + owner + '/' + repo + '/actions/runs/' + context.runId
  return body.slice(0, 64000).replace(/[\uD800-\uDBFF]$/, '') + '\n\n[查看完整判定产物](' + url + ')'
}

// Assignment is additive. Never replace the assignees or retry an issue write
// when GitHub rejects (or silently ignores) a login.
async function assignOwners({ github, context, core }, issue, requested) {
  const existing = new Set((issue.assignees ?? []).map(a => a.login.toLowerCase()))
  const missing = []
  for (const login of requested) {
    if (existing.has(login.toLowerCase())) continue
    missing.push(login)
    existing.add(login.toLowerCase())
  }
  if (!missing.length) return
  const warn = names => core.warning(`告警 #${issue.number} 已保存，未能指派 ${names.join(', ')}。请检查权限和用户名。`)
  try {
    const { data } = await github.rest.issues.addAssignees({
      ...context.repo, issue_number: issue.number, assignees: missing,
    })
    const added = new Set((data.assignees ?? []).map(a => a.login.toLowerCase()))
    const rejected = missing.filter(login => !added.has(login.toLowerCase()))
    if (rejected.length) warn(rejected)
  } catch {
    warn(missing)
  }
}

async function alerts(api, decision) {
  const { github, context, tracking } = api
  const { issues } = github.rest
  const repo = context.repo
  const open = await github.paginate(issues.listForRepo, {
    ...repo, state: 'open', labels: 'extras-health', per_page: 100,
  })
  const tickets = open.filter(i => i.number !== 11 && i.number !== tracking && !i.pull_request &&
    i.user?.login === 'github-actions[bot]' && i.user.type === 'Bot' &&
    i.body?.startsWith(marker))
  if (decision.actions.close_issue && decision.decision === 'recovered') {
    for (const ticket of tickets) {
      await issues.update({ ...repo, issue_number: ticket.number, state: 'closed',
        state_reason: 'completed' })
    }
  } else if (decision.actions.create_issue) {
    const critical = decision.decision === 'critical'
    const content = {
      title: '[extras-health] 可选模块质量' + (critical ? '临界' : '告警'),
      body: issueBody(decision.issue_text, context),
      labels: ['extras-health', critical ? 'blocking' : 'tech-debt'],
    }
    let ticket = tickets[0]
    if (!ticket) {
      ticket = (await issues.create({ ...repo, ...content })).data
    } else {
      // Keep labels set by maintainers when the severity changes.
      for (const { name } of ticket.labels ?? []) {
        if (name && !['blocking', 'tech-debt', 'extras-health'].includes(name)) content.labels.push(name)
      }
      await issues.update({ ...repo, issue_number: ticket.number, ...content })
    }
    if (decision.assignees?.length) await assignOwners(api, ticket, decision.assignees)
  }
}

async function weekly({ github, context, tracking }, history) {
  const latest = history.at(-1)
  if (!latest || !tracking) return
  const { owner, repo } = context.repo
  const lines = [
    '## 每周可选模块健康度摘要',
    latest.timestamp + ' · ' + (latest.decision || '无判定'),
    latest.valid ? '' : '本次采集数据不完整，不能据此确认恢复。',
    ...Object.entries(latest.modules).map(([name, pct]) =>
      '- ' + name + '　' + (pct == null ? '无数据' : pct + '%')),
  ]
  if (latest.failures.length) {
    lines.push('', '失败用例（' + latest.failures.length + '）',
      ...latest.failures.slice(0, 20).map(name => '- `' + name + '`'))
  }
  lines.push('', '[完整趋势图](https://' + owner + '.github.io/' + repo + '/dev/extras-health/)')
  await github.rest.issues.createComment({
    owner, repo, issue_number: tracking, body: lines.join('\n'),
  })
}

module.exports = { alerts, weekly }
