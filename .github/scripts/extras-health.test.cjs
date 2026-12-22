const assert = require('node:assert/strict')
const { test } = require('node:test')
const { alerts, weekly } = require('./extras-health.cjs')

function sandbox() {
  const calls = []
  const rows = []
  const issues = {
    listForRepo: () => { throw new Error('expected pagination') },
    create: async params => {
      calls.push(['create', params])
      rows.push({ ...params, number: 101, user: { type: 'Bot', login: 'github-actions[bot]' } })
      return { data: rows.at(-1) }
    },
    update: async params => calls.push(['update', params]),
    addAssignees: async params => {
      calls.push(['assign', params])
      return {data: {assignees: params.assignees.map(login => ({login}))}}
    },
    createComment: async params => calls.push(['comment', params]),
  }
  const github = {
    rest: { issues },
    paginate: async (method, params) => {
      assert.equal(method, issues.listForRepo)
      assert.equal(params.state, 'open')
      assert.equal(params.labels, 'extras-health')
      return rows
    },
  }
  return { calls, rows, github, context: { repo: { owner: 'team', repo: 'photos' } }, tracking: 11 }
}

test('only a marked bot alert can be updated or closed, even when #11 shares its label', async () => {
  const api = sandbox()
  const warning = { decision: 'warning', issue_text: 'R3', actions: { create_issue: true } }
  const recovery = { decision: 'recovered', issue_text: 'OK', actions: { close_issue: true } }
  await alerts(api, warning)
  const [alert] = api.rows
  assert.ok(alert.body.includes('R3'))
  api.rows.unshift(
    { ...alert, number: 11 },
    { ...alert, number: 12, user: { type: 'User', login: 'another' } },
    { ...alert, number: 13, body: 'Other bot task' },
    { ...alert, number: 14, pull_request: {} },
  )
  await alerts(api, { ...warning, decision: 'critical' })
  await alerts(api, recovery)
  assert.deepEqual(api.calls.map(([kind, data]) => [kind, data.issue_number]),
                   [['create', undefined], ['update', 101], ['update', 101]])
  assert.ok(api.calls[1][1].labels.includes('blocking'))
  assert.equal(api.calls[2][1].state, 'closed')
  api.rows.pop()
  await alerts(api, recovery)
  assert.equal(api.calls.length, 3)
})

test('large failures still fit in an alert with a link to the full run', async () => {
  const api = sandbox()
  api.context.runId = 123
  await alerts(api, { decision: 'critical', actions: { create_issue: true },
    issue_text: '批量失败'.repeat(20000) })
  const body = api.calls[0][1].body
  assert.ok(body.length < 65536)
  assert.match(body, /team\/photos\/actions\/runs\/123/)
})

test('weekly report reads the latest durable measurement without creating a new sample', async () => {
  const api = sandbox()
  const row = { modules: { cv: 93 }, timestamp: '2026-12-20T00:00:00Z',
                failures: ['test_x'], decision: 'warning', valid: true }
  await weekly(api, [row])
  assert.equal(api.calls.length, 1)
  const [kind, data] = api.calls[0]
  assert.equal(kind, 'comment')
  assert.equal(data.issue_number, 11)
  assert.match(data.body, /93%/)
  assert.match(data.body, /test_x/)
  assert.match(data.body, /team\.github\.io\/photos\/dev\/extras-health\//)
  await weekly(api, [])
  assert.equal(api.calls.length, 1)
})

// Execute the actual workflow block. All git commands are confined to a temporary file remote.
const { execFileSync, spawnSync } = require('node:child_process')
const { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } = require('node:fs')
const { tmpdir } = require('node:os')
const { join } = require('node:path')

const lock = '.github/extras-strict.lock'
const bash = process.platform === 'win32' ? join(process.env.ProgramFiles, 'Git/bin/bash.exe') : 'bash'
const yaml = readFileSync(join(__dirname, '../workflows/extras-health.yml'), 'utf8').replaceAll('\r', '')
const step = yaml.split(/^      - name: /m).find(s => s.startsWith('Publish sentinel state'))
const script = step.split('        run: |\n')[1].split(/\n(?=\S| {1,9}\S)/)[0].replace(/^ {10}/gm, '')

function sentinelRepo(t) {
  const root = mkdtempSync(join(tmpdir(), 'health-sentinel-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^GIT_/i.test(k)))
  Object.assign(env, {
    GIT_CONFIG_GLOBAL: join(root, 'empty.config'), GIT_CONFIG_NOSYSTEM: '1', GIT_ALLOW_PROTOCOL: 'file',
    TARGET_REF: 'main', DEFAULT_BRANCH: 'main',
  })
  const git = (dir, ...args) => execFileSync('git', args, {
    cwd: join(root, dir), env, encoding: 'utf8', stdio: 'pipe',
  }).trim()
  const actor = (...args) => git('actor', ...args)
  const origin = (...args) => git('origin.git', ...args)
  git('.', 'init', '--bare', '-b', 'main', 'origin.git')
  git('.', 'clone', 'origin.git', 'actor')
  actor('config', 'user.name', 'Maintainer')
  actor('config', 'user.email', 'maintainer@example.test')
  mkdirSync(join(root, 'actor/.github'))
  function edit(file, text) {
    actor('pull', '--ff-only', 'origin', 'main')
    if (text === null) actor('rm', file)
    else {
      writeFileSync(join(root, 'actor', file), text + '\n')
      actor('add', file)
    }
    actor('commit', '-m', 'concurrent update')
    actor('push', 'origin', 'main')
  }
  writeFileSync(join(root, 'actor/.github/seed'), 'seed\n')
  actor('add', '.github/seed')
  actor('commit', '-m', 'initial')
  actor('push', 'origin', 'main')
  let count = 0
  function checkout() {
    const dir = 'runner' + count++
    git('.', 'clone', 'origin.git', dir)
    return (write, hook = '') => {
      const res = spawnSync(bash, ['-e', '-c', 'sleep() { :; }\n' + hook + '\n' + script], {
        cwd: join(root, dir), encoding: 'utf8', timeout: 30000,
        env: { ...env, WRITE_LOCK: String(write), CLEAR_LOCK: String(!write) },
      })
      assert.ifError(res.error)
      return res
    }
  }
  return { edit, checkout, origin, head: () => origin('rev-parse', 'main') }
}

test('sentinel writes and clears exactly once and preserves unrelated concurrent changes', t => {
  const { checkout, origin, head, edit } = sentinelRepo(t)
  const run = checkout()
  edit('extra', 'keep me')
  const written = run(true)
  assert.equal(written.status, 0, written.stderr)
  assert.match(origin('show', 'main:' + lock), /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/)
  assert.equal(origin('show', 'main:extra'), 'keep me')
  assert.equal(origin('diff', '--name-only', 'main^', 'main'), lock)
  const locked = head()
  assert.equal(checkout()(true).status, 0)
  assert.equal(head(), locked)
  const cleared = checkout()(false)
  assert.equal(cleared.status, 0, cleared.stderr)
  assert.equal(origin('ls-tree', 'main', '--', lock), '')
  const unlocked = head()
  assert.equal(checkout()(false).status, 0)
  assert.equal(head(), unlocked)
})

test('stale checkouts cannot claim idempotency or overwrite a new, edited or removed lock', t => {
  const { checkout, head, edit } = sentinelRepo(t)
  for (const [text, write] of [['manual', false], ['edited', false], [null, true]]) {
    const run = checkout()
    edit(lock, text)
    const before = head()
    const result = run(write)
    assert.equal(result.status, 1, result.stdout + result.stderr)
    assert.match(result.stdout, /sentinel.*变更/)
    assert.equal(head(), before)
  }
})

test('a lock restored immediately after a successful push blocks alert closure', t => {
  const { checkout, origin, edit } = sentinelRepo(t)
  edit(lock, 'original')
  const result = checkout()(false, `
    git() {
      command git "$@" || return $?
      if [[ "$1" = push ]]; then (
        unset GIT_INDEX_FILE
        command git -C ../actor pull --ff-only origin main
        echo restored > ../actor/.github/extras-strict.lock
        command git -C ../actor add .github/extras-strict.lock
        command git -C ../actor commit -m restored
        command git -C ../actor push origin main
      )
      fi
    }`)
  assert.equal(result.status, 1, result.stdout + result.stderr)
  assert.match(result.stdout, /sentinel.*验证失败/)
  assert.equal(origin('show', 'main:' + lock), 'restored')
})

test('a rejected push retries against a fresh tip and stops after five failures', t => {
  const { checkout, origin, head } = sentinelRepo(t)
  const retry = checkout()(true, `
    first=true
    git() {
      if [[ "$1" = push && "$first" = true ]]; then
        first=false
        (
          unset GIT_INDEX_FILE
          echo unrelated > ../actor/extra
          command git -C ../actor add extra
          command git -C ../actor commit -m other
          command git -C ../actor push origin main
        )
      fi
      command git "$@"
    }`)
  assert.equal(retry.status, 0, retry.stderr)
  assert.match(retry.stdout, /验证成功.*第 2 次/)
  assert.equal(origin('show', 'main:extra'), 'unrelated')
  assert.notEqual(origin('ls-tree', 'main', '--', lock), '')
  const before = head()
  const failure = checkout()(false, `
    git() {
      if [[ "$1" = push ]]; then echo rejected; return 1; fi
      command git "$@"
    }`)
  assert.equal(failure.status, 1)
  assert.equal(failure.stdout.match(/^rejected$/gm)?.length, 5)
  assert.equal(head(), before)
})

test('alert assignment is additive, case-insensitive and excludes tracking and PRs', async () => {
  const api = sandbox()
  const decision = { decision: 'warning', issue_text: 'warning', actions: { create_issue: true },
    assignees: ['First', 'first'] }
  await alerts(api, decision)
  const alert = api.rows[0]
  alert.assignees = [{ login: 'maintainer' }, { login: 'FIRST' }]
  api.rows.unshift({ ...alert, number: 11 }, { ...alert, number: 12, pull_request: {} })
  await alerts(api, { ...decision, assignees: ['First', 'Second'] })
  await alerts(api, decision)
  assert.deepEqual(api.calls.map(([method]) => method), ['create', 'assign', 'update', 'assign', 'update'])
  assert.deepEqual(api.calls[1][1].assignees, ['First'])
  assert.deepEqual(api.calls[3][1].assignees, ['Second'])
  for (const [method, params] of api.calls) {
    if (method !== 'create') assert.equal(params.issue_number, 101)
    if (method !== 'assign') assert.equal(params.assignees, undefined)
  }
})

test('rejected or silently dropped assignments warn without losing the alert', async () => {
  const api = sandbox()
  const warnings = []
  api.core = { warning: text => warnings.push(text) }
  const decision = { decision: 'critical', issue_text: 'R4', actions: { create_issue: true },
    assignees: ['owner'] }
  api.github.rest.issues.addAssignees = async () => { throw new Error('permission denied') }
  await alerts(api, decision)
  api.github.rest.issues.addAssignees = async () => ({data: {assignees: []}})
  await alerts(api, decision)
  assert.equal(warnings.length, 2)
  assert.ok(warnings.every(text => text.includes('101') && text.includes('owner')))
  assert.deepEqual(api.calls.map(([kind]) => kind), ['create', 'update'])
  api.github.rest.issues.update = async () => { throw new Error('update failed') }
  await assert.rejects(alerts(api, decision), /update failed/)
})
