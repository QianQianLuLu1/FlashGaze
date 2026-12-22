const assert = require('node:assert/strict')
const { test } = require('node:test')
const publish = require('./benchmark-comment.cjs')

const marker = '<!-- flashgaze-benchmark-pr -->'
const bot = { login: 'github-actions[bot]', type: 'Bot' }

// Only replace the external GitHub API. Keep the discussion state between runs.
function discussion() {
  const pr = {
    number: 12, state: 'open', user: { login: 'alice' },
    head: { sha: 'head', repo: { full_name: 'owner/repo', fork: false } },
    base: { sha: 'base' },
  }
  const context = {
    repo: { owner: 'owner', repo: 'repo' }, eventName: 'pull_request',
    payload: { pull_request: pr }, actor: 'alice', runNumber: 15,
  }
  const latest = structuredClone(pr)
  const comments = []
  const issues = {
    listComments: async () => ({ data: comments.slice(0, 30) }),
    createComment: async ({ issue_number, body }) => {
      assert.equal(issue_number, 12)
      comments.push({ id: comments.length + 1, user: bot, body })
    },
    updateComment: async ({ comment_id, body }) => {
      comments.find(row => row.id === comment_id).body = body
    },
  }
  const github = {
    rest: { issues, pulls: { get: async () => ({ data: latest }) } },
    paginate: async (route, args) => {
      assert.equal(route, issues.listComments)
      assert.equal(args.issue_number, 12)
      return comments
    },
  }
  function post(report = 'result', attempt = 1) {
    return publish({ github, context, report, attempt })
  }
  return { comments, context, pr, latest, post }
}

test('one bot comment tracks a regression, recovery and a later infrastructure error', async () => {
  const { comments, post, context } = discussion()
  const other = Array.from({ length: 104 }, (_, i) => ({
    id: i + 1, user: { login: 'alice', type: 'User' }, body: marker,
  }))
  other[1].user = { login: 'unrelated[bot]', type: 'Bot' }
  other[2].user = bot
  other[2].body = 'some unrelated comment'
  comments.push(...structuredClone(other))
  await post('regression')
  assert.ok(comments.at(-1).body.startsWith(marker))
  assert.match(comments.at(-1).body, /regression/)
  await post('recovered', 2)
  assert.match(comments.at(-1).body, /recovered/)
  assert.doesNotMatch(comments.at(-1).body, /regression/)
  context.runNumber++
  await post('missing report')
  assert.match(comments.at(-1).body, /missing report/)
  assert.deepEqual(comments.slice(0, -1), other)
})

test('a stale PR, closed PR, fork or read-only event cannot write', async () => {
  for (const change of [
    d => { d.latest.head.sha = 'next' },
    d => { d.latest.base.sha = 'updated' },
    d => { d.latest.state = 'closed' },
    d => { d.pr.head.repo.full_name = 'stranger/repo' },
    d => { d.pr.head.repo.fork = true },
    d => { d.context.actor = 'dependabot[bot]' },
    d => { d.pr.user.login = 'dependabot[bot]' },
    d => { d.context.eventName = 'push' },
  ]) {
    const d = discussion()
    change(d)
    await d.post()
    assert.equal(d.comments.length, 0, String(change))
  }
})

test('rerunning an older workflow or attempt cannot overwrite the latest result', async () => {
  const { comments, context, post } = discussion()
  await post('latest', 2)
  await post('previous attempt', 1)
  context.runNumber--
  await post('old rerun', 4)
  assert.equal(comments.length, 1)
  assert.match(comments[0].body, /latest/)
})
