#!/bin/sh
# 격리된 Blender 설정(vendor/blender_user)으로 Blender를 백그라운드 실행
# 사용법: sh run_blender.sh [blend파일] 스크립트.py [-- 인자...]
HERE="$(cd "$(dirname "$0")" && pwd)"
export BLENDER_USER_RESOURCES="$HERE/vendor/blender_user"
BLENDER="${BLENDER:-D:/blender/blender-5.2.0-windows-x64/blender.exe}"
if [ "${1##*.}" = "blend" ]; then BLEND="$1"; shift; fi
SCRIPT="$1"; shift
case "$SCRIPT" in /*|?:*) ;; *) SCRIPT="$HERE/$SCRIPT";; esac
exec "$BLENDER" -b $BLEND --python-exit-code 1 --python "$SCRIPT" "$@"
