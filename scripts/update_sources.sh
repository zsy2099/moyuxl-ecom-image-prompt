#!/usr/bin/env bash
# 刷新电商详情图套件的六个上游源 / Refresh the six upstream sources of the detail-image suite.
# 只读拉取，不改任何仓库内容，不调用外部 API。Read-only pull, no external API.
set -u

ROOT="${SUITE_REPO_ROOT:-/home/user/repos}"
mkdir -p "$ROOT"

# 目录名|上游仓库|本地是否应为 zsy2099 fork
SOURCES=(
  "gpt-image2-ecommerce|buluslan/gpt-image2-ecommerce|1"
  "MxPage|ziguishian/MxPage|1"
  "OneMix|millerice/OneMix|1"
  "ecom-details-image|liangdabiao/ecom-details-image|0"
  "codexQIYU-image-workflow|QIYU-JACKMAN/codexQIYU-image-workflow|1"
  "ecommerce-visual-copywriting-skill|feichanggege/ecommerce-visual-copywriting-skill|1"
)

ok=0; fail=0
for row in "${SOURCES[@]}"; do
  IFS='|' read -r name up fork <<<"$row"
  dir="$ROOT/$name"

  if [ ! -d "$dir/.git" ]; then
    if git clone -q --depth 1 "https://github.com/$up.git" "$dir" 2>/dev/null; then
      printf "%-34s 克隆完成 %s\n" "$name" "$(git -C "$dir" rev-parse --short HEAD)"
      ok=$((ok+1))
    else
      printf "%-34s 克隆失败（%s）\n" "$name" "$up"
      fail=$((fail+1))
    fi
    continue
  fi

  before="$(git -C "$dir" rev-parse --short HEAD 2>/dev/null || echo '?')"
  # 先按现有 remote 快进；失败再直接向作者仓库取
  if ! git -C "$dir" pull -q --ff-only >/dev/null 2>&1; then
    git -C "$dir" remote get-url upstream >/dev/null 2>&1 || \
      git -C "$dir" remote add upstream "https://github.com/$up.git" 2>/dev/null
    git -C "$dir" fetch -q upstream >/dev/null 2>&1
    br="$(git -C "$dir" symbolic-ref --short HEAD 2>/dev/null || echo main)"
    git -C "$dir" merge -q --ff-only "upstream/$br" >/dev/null 2>&1
  fi
  after="$(git -C "$dir" rev-parse --short HEAD 2>/dev/null || echo '?')"

  if [ "$before" = "$after" ]; then
    printf "%-34s 已最新 %s\n" "$name" "$after"
  else
    printf "%-34s 更新 %s → %s\n" "$name" "$before" "$after"
  fi
  ok=$((ok+1))
done

echo "----------------------------------------"
echo "完成：$ok 个源就绪，$fail 个失败"
[ "$fail" -eq 0 ]
