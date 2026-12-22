// Only touch the workflow's own PR comment, even when a user quotes the marker.
const marker = '<!-- flashgaze-benchmark-pr -->'

module.exports = async function publish({ github, context, report, attempt }) {
  const pr = context.payload.pull_request
  const { owner, repo } = context.repo
  if (context.eventName !== 'pull_request' || !pr ||
      pr.head.repo?.full_name !== owner + '/' + repo || pr.head.repo.fork ||
      context.actor === 'dependabot[bot]' || pr.user.login === 'dependabot[bot]') return

  const { issues, pulls } = github.rest
  const target = { owner, repo, issue_number: pr.number }
  const comments = await github.paginate(issues.listComments, { ...target, per_page: 100 })
  const existing = comments.find(row =>
    row.user?.type === 'Bot' && row.user.login === 'github-actions[bot]' &&
    row.body?.startsWith(marker)
  )
  // A rerun can target the same commit but predate an already published run.
  const run = context.runNumber
  const prior = existing?.body.split('\n')[1]?.match(/^<!-- run (\d+) attempt (\d+) -->$/)
  if (prior && (+prior[1] > run || (+prior[1] === run && +prior[2] >= attempt))) return

  // Re-read both tips immediately before writing. The event can now be out of date.
  const { data: current } = await pulls.get({ owner, repo, pull_number: pr.number })
  if (current.state !== 'open' || current.head.sha !== pr.head.sha ||
      current.base.sha !== pr.base.sha) return

  const body = `${marker}\n<!-- run ${run} attempt ${attempt} -->\n${report}`
  if (existing) {
    await issues.updateComment({ owner, repo, comment_id: existing.id, body })
  } else {
    await issues.createComment({ ...target, body })
  }
}
