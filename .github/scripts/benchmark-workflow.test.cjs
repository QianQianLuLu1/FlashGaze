const assert = require('node:assert/strict')
const { test } = require('node:test')
const { readFileSync, mkdtempSync, mkdirSync, writeFileSync, rmSync } = require('node:fs')
const { join } = require('node:path')
const { tmpdir } = require('node:os')
const { execFileSync, spawnSync } = require('node:child_process')
const { runInNewContext } = require('node:vm')
const { createRequire } = require('node:module')

const workflow = readFileSync(join(__dirname, '../workflows/benchmark.yml'), 'utf8').replaceAll('\r', '')
const steps = workflow.split(/^      - name: /m).slice(1)
const find = needle => {
  const matches = steps.filter(step => step.includes(needle))
  assert.equal(matches.length, 1, needle)
  return matches[0]
}

const bash = process.platform === 'win32' ? join(process.env.ProgramFiles, 'Git/bin/bash.exe') : 'bash'
function block(step, keyword = 'run') {
  const lines = step.split(keyword + ': |\n')[1].split('\n')
  const indent = lines[0].match(/^ */)[0]
  return lines.filter(line => line.startsWith(indent)).map(line => line.slice(indent.length)).join('\n')
}
function tempDir(t) {
  const cwd = mkdtempSync(join(tmpdir(), 'benchmark-test-'))
  t.after(() => rmSync(cwd, { recursive: true, force: true }))
  return cwd
}

// The boolean guards use the JS-compatible subset of Actions expressions.
function active(step, event, { full = false, pages = true, failed = false, fork = false } = {}) {
  const github = {
    event_name: event, repository: 'owner/repo', actor: 'alice',
    event: { pull_request: { head: { repo: { full_name: fork ? 'other/repo' : 'owner/repo', fork } },
                             user: { login: 'alice' } } },
  }
  const ctx = {
    github, inputs: { full }, cancelled: () => false,
    steps: { ghpages: { outputs: { exists: String(pages) } } },
  }
  const mode = workflow.match(/^  BENCH_FULL: \$\{\{ (.*?) \}\}$/m)
  ctx.env = { BENCH_FULL: mode ? String(runInNewContext(mode[1], ctx)) : '' }
  const guard = step.replace(/>-(?:\n          [^\n]+)+/, folded => folded.slice(2).trim().replace(/\s+/g, ' '))
  const value = guard.match(/^        if: (.*)$/m)?.[1] ?? 'true'
  if (failed && !value.includes('cancelled()')) return false
  return Boolean(runInNewContext(value.replace(/^\$\{\{ (.*) \}\}$/, '$1'), ctx))
}

test('only scheduled and manually requested full runs prepare the 100-image corpus', () => {
  for (const step of [find('actions/cache@'), find('run: python tools/bench/make_images.py')]) {
    assert.equal(active(step, 'pull_request'), false)
    assert.equal(active(step, 'push'), false)
    assert.equal(active(step, 'workflow_dispatch'), false)
    assert.equal(active(step, 'workflow_dispatch', { full: true }), true)
    assert.equal(active(step, 'schedule'), true)
  }
})

test('only push and schedule may create or update gh-pages', () => {
  const bootstrap = find('git checkout --orphan')
  const push = find('python tools/ci/push_gh_pages.py')
  for (const event of ['push', 'schedule', 'pull_request', 'workflow_dispatch']) {
    const publish = ['push', 'schedule'].includes(event)
    assert.equal(active(bootstrap, event, { pages: false }), publish)
    assert.equal(active(bootstrap, event), false)
    assert.equal(active(push, event), publish)
  }
})

test('the trend action never comments, fails a regression or pushes directly', () => {
  const trend = find('uses: rhysd/github-action-benchmark@')
  assert.equal(active(trend, 'pull_request'), false)
  for (const event of ['push', 'schedule', 'workflow_dispatch']) assert.ok(active(trend, event))
  assert.equal(active(trend, 'workflow_dispatch', { pages: false }), false)
  const inputs = Object.fromEntries([...trend.matchAll(/^          ([\w-]+): (.+)$/gm)]
    .map(([, k, v]) => [k, v.replaceAll("'", '')]))
  for (const key of ['comment-on-alert', 'comment-always', 'fail-on-alert', 'auto-push']) {
    assert.equal(inputs[key], 'false', key)
  }
  assert.equal(inputs['summary-always'], 'true')
  assert.equal(inputs['benchmark-data-dir-path'], 'dev/bench')
  assert.equal(inputs['alert-threshold'], '115%')
})

test('failed PRs still publish the summary, artifact and same-repo comment', () => {
  const gate = find('python -m tools.bench.run_pr')
  assert.equal(active(gate, 'push'), false)
  assert.ok(active(gate, 'pull_request', { fork: true }))
  assert.doesNotMatch(gate, /^        continue-on-error: true/m)
  const comment = find('uses: actions/github-script@')
  const artifact = find('uses: actions/upload-artifact@')
  assert.match(artifact, /^          retention-days: 14$/m)
  assert.match(comment, /^        continue-on-error: true$/m)
  assert.equal(active(comment, 'pull_request', { fork: true }), false)
  for (const step of [comment, artifact, find('benchmark-pr/report.md')]) {
    assert.equal(active(step, 'push'), false)
    assert.ok(active(step, 'pull_request'))
    assert.ok(active(step, 'pull_request', { failed: true }))
  }
})

test('PR summary and comment share the report and link, including on an early failure', t => {
  const script = block(find('benchmark-pr/report.md'))
  const cwd = tempDir(t)
  const env = {
    ...process.env, RUNNER_TEMP: '.', GITHUB_STEP_SUMMARY: 'summary',
    GITHUB_SERVER_URL: 'https://github.test', GITHUB_REPOSITORY: 'org/name', GITHUB_RUN_ID: '123',
  }
  for (const report of ['', 'performance regression']) {
    if (report) {
      mkdirSync(join(cwd, 'benchmark-pr'))
      writeFileSync(join(cwd, 'benchmark-pr/report.md'), report)
    }
    writeFileSync(join(cwd, 'summary'), '')
    execFileSync(bash, ['-e', '-o', 'pipefail', '-c', script], { cwd, env })
    const result = readFileSync(join(cwd, 'summary'), 'utf8')
    assert.equal(result, readFileSync(join(cwd, 'benchmark-pr.md'), 'utf8'))
    assert.ok(result.includes('https://github.test/org/name/actions/runs/123'))
    assert.ok(result.includes(report || '未生成'))
  }
})

test('the PR shell propagates the runner exit code with the correct worktree and output directory', t => {
  const script = block(find('python -m tools.bench.run_pr'))
  // Stub external commands, never fetch a remote, create a worktree or run the benchmarks.
  const stubs = [
    'git() { [[ "$1" != merge-base ]] || echo 012345; }',
    'python() { printf "%s\\n" "$@"; return 7; }',
  ].join('\n')
  const env = { ...process.env, BASE_REF: 'main', RUNNER_TEMP: 'temp dir', BENCH_FAIL_THRESHOLD: '15%' }
  const result = spawnSync(bash, ['-e', '-c', stubs + '\n' + script], { cwd: tempDir(t), env, encoding: 'utf8' })
  assert.equal(result.status, 7, result.stderr)
  assert.deepEqual(result.stdout.trim().split('\n').slice(-8), [
    '-m', 'tools.bench.run_pr', '--baseline', 'temp dir/baseline',
    '--output-dir', 'temp dir/benchmark-pr', '--threshold', '15%',
  ])
})

test('non-PR measurement selects the intended suite and propagates a failed pytest through tee', t => {
  const step = find('python -m pytest benchmarks/')
  assert.equal(active(step, 'pull_request'), false)
  const script = 'python() { printf "%s\\n" "$@"; return 5; }\n' + block(step)
  for (const full of [true, false]) {
    const env = { ...process.env, BENCH_FULL: String(full) }
    const result = spawnSync(bash, ['-e', '-c', script], { cwd: tempDir(t), env, encoding: 'utf8' })
    assert.equal(result.status, 5, result.stderr)
    assert.equal(result.stdout.includes('not bench_full'), !full)
    assert.ok(result.stdout.includes('--benchmark-json=benchmark-head.json'))
  }
})

test('a read-only GitHub token skips publication with a warning, without failing the gate', async t => {
  const script = block(find('uses: actions/github-script@'), 'script')
  const cwd = tempDir(t)
  writeFileSync(join(cwd, 'benchmark-pr.md'), 'result')
  const warnings = []
  const pr = { user: { login: 'alice' }, head: { repo: { full_name: 'owner/repo', fork: false } } }
  await runInNewContext('(async () => {\n' + script + '\n})()', {
    require: createRequire(join(__dirname, '../../entry.cjs')),
    process: { env: { RUNNER_TEMP: cwd, GITHUB_RUN_ATTEMPT: '1' } },
    core: { warning: message => warnings.push(message) },
    context: { repo: { owner: 'owner', repo: 'repo' }, eventName: 'pull_request', payload: { pull_request: pr } },
    github: {
      rest: { issues: {} },
      paginate: async () => { throw Object.assign(new Error('Forbidden'), { status: 403 }) },
    },
  })
  assert.equal(warnings.length, 1)
})
