#!/usr/bin/env bash
# Output-fidelity eval. Copies a fixture into one directory per run, runs a
# skill there through `claude -p`, and checks what it wrote. The resume and
# linkedin cases start from evals/sample-profile. The init case builds a
# profile from the resume in evals/sample-source.
#
#   ./run.sh                    # resume, linkedin, and init, one run each
#   REPEAT=3 ./run.sh           # 3 runs per case, to surface flaky output
#   CASES="resume" ./run.sh
#   WORK=./out ./run.sh         # keep artifacts instead of using a temp dir
#
# Costs one full skill session per case per repeat. Each one reads the profile
# and writes files, so a run takes minutes, not seconds.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
WORK="${WORK:-$(mktemp -d)}"
REPEAT="${REPEAT:-1}"
PAR="${PAR:-4}"
read -ra CASE_LIST <<< "${CASES:-resume linkedin init}"

command -v claude >/dev/null || { echo "claude CLI not found on PATH" >&2; exit 1; }
python3 "$HERE/check.py" selftest

# The runs cannot answer questions, so each prompt says so.
NONINTERACTIVE="This is a non-interactive run. Do not ask questions. Proceed with defaults."
PROMPT_resume="/profile-builder:resume-generate Generate a 1-page resume for the job description in jd.md. $NONINTERACTIVE"
PROMPT_linkedin="/profile-builder:linkedin-generate Generate a full LinkedIn export. $NONINTERACTIVE"
PROMPT_init="/profile-builder:profile-init My only data source is the resume in jordan-rivera-resume.md. Do not open or fetch any URL in it. $NONINTERACTIVE"

# Each run works in a copy of the fixture outside the repo, so the
# repo's CLAUDE.md does not load. --plugin-dir loads this checkout of the
# plugin. --bare also drops the global CLAUDE.md and auto-memory, but it
# authenticates only with an API key, so it is used only when one is set.
ISOLATE=""
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  ISOLATE="--bare"
else
  echo "note: ANTHROPIC_API_KEY unset, so --bare is off and ~/.claude/CLAUDE.md still loads" >&2
fi

mkdir -p "$WORK"
: > "$WORK/jobs.txt"
for c in "${CASE_LIST[@]}"; do
  for r in $(seq 1 "$REPEAT"); do echo "$c-$r" >> "$WORK/jobs.txt"; done
done

run_one() {
  local job="$1" case="${1%-*}" prompt_var fixture=sample-profile
  prompt_var="PROMPT_${case}"
  if [ "$case" = init ]; then fixture=sample-source; fi
  rm -rf "${WORK:?}/$job"
  cp -r "$ROOT/evals/$fixture" "$WORK/$job"
  cd "$WORK/$job"
  # The prompt goes on stdin: --allowedTools takes several values and would
  # read a prompt argument after it as one more tool name.
  # shellcheck disable=SC2086  # ISOLATE is a flag list and must split
  printf '%s\n' "${!prompt_var}" | claude -p $ISOLATE --plugin-dir "$ROOT" --add-dir "$ROOT" \
    --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep" \
    > "$WORK/$job.reply.txt" 2> "$WORK/$job.err" || true
}
export -f run_one
export WORK ROOT ISOLATE PROMPT_resume PROMPT_linkedin PROMPT_init

echo "running $(wc -l < "$WORK/jobs.txt") sessions (concurrency $PAR)..."
xargs -P "$PAR" -I{} bash -c 'run_one "$@"' _ {} < "$WORK/jobs.txt" || true

for err in "$WORK"/*.err; do
  [ -s "$err" ] && { echo "--- $(basename "$err")"; head -5 "$err"; }
done

echo
status=0
python3 "$HERE/check.py" score "$WORK" || status=$?
echo
echo "artifacts: $WORK"
exit "$status"
