import argparse
import sys
import unicodedata
from pathlib import Path
from typing import Union


def fix_filenames_recursive(
    directory: Union[str, Path], *, dry_run: bool = True, verbose: bool = False
):
    """
    지정한 폴더와 그 하위 폴더(재귀) 전체에서 파일/폴더 이름을
    NFD(맥 방식) → NFC(윈도우 방식) 자소로 정규화합니다.
    """
    base_path = Path(directory).resolve()
    if not base_path.is_dir():
        raise NotADirectoryError(f"대상 경로가 폴더가 아닙니다: {base_path}")

    mode = "예행연습 (실제 변경 없음)" if dry_run else "실제 변경"
    print(f"[*] 대상 폴더: {base_path}")
    print(f"[*] 모드: {mode}")
    print("[*] 재귀 검사: 현재 폴더 + 모든 자식 폴더를 탐색합니다...\n")

    count = 0
    total_files = 0
    total_dirs = 0
    # 변경할 디렉터리 목록 (경로 깊이 내림차순으로 나중에 처리)
    dirs_to_rename: list[tuple[Path, str]] = []

    # rglob('*'): 현재 폴더 및 모든 하위 폴더의 파일·폴더를 재귀 탐색
    for item_path in base_path.rglob('*'):
        original_name = item_path.name
        fixed_name = unicodedata.normalize('NFC', original_name)

        if original_name == fixed_name:
            if verbose:
                kind = "파일" if item_path.is_file() else "폴더"
                print(f"[통과] ({kind}) {item_path.relative_to(base_path)} (이미 NFC)")
            if item_path.is_file():
                total_files += 1
            else:
                total_dirs += 1
            continue

        new_path = item_path.with_name(fixed_name)

        if item_path.is_file():
            total_files += 1
            if dry_run:
                print(f"[예정] (파일) {item_path.relative_to(base_path)} -> {fixed_name}")
                count += 1
            else:
                try:
                    item_path.rename(new_path)
                    print(f"[수정됨] (파일) {item_path.relative_to(base_path)} -> {fixed_name}")
                    count += 1
                except Exception as e:
                    print(f"[에러] {original_name} 변경 실패: {e}")
        else:
            total_dirs += 1
            dirs_to_rename.append((item_path, fixed_name))

    # 폴더는 깊은 경로부터 변경 (부모 경로가 바뀌지 않은 상태에서 rename)
    dirs_to_rename.sort(key=lambda p: len(p[0].parts), reverse=True)
    for dir_path, fixed_name in dirs_to_rename:
        new_path = dir_path.with_name(fixed_name)
        if dry_run:
            print(f"[예정] (폴더) {dir_path.relative_to(base_path)} -> {fixed_name}")
            count += 1
        else:
            try:
                dir_path.rename(new_path)
                print(f"[수정됨] (폴더) {dir_path.relative_to(base_path)} -> {fixed_name}")
                count += 1
            except Exception as e:
                print(f"[에러] (폴더) {dir_path.name} 변경 실패: {e}")

    suffix = "변경할 예정입니다." if dry_run else "변경했습니다."
    total_items = total_files + total_dirs
    print(f"\n[*] 작업 완료: 총 {count}개의 이름을 {suffix} (검사: 파일 {total_files}개, 폴더 {total_dirs}개)")
    if count == 0 and total_items > 0:
        print(
            "[*] 변경 대상이 없습니다. 해당 폴더(및 하위)의 이름이 이미 NFC(윈도우 호환) 형식이거나 "
            "한글이 자모 분리(NFD)로 저장된 항목이 없습니다. 상세 확인은 --verbose 를 사용하세요."
        )


def main():
    parser = argparse.ArgumentParser(
        description="지정한 폴더 및 하위 폴더의 파일명을 NFD(맥) → NFC(윈도우) 자소로 정규화합니다.",
        epilog="""
사용 예시:
  %(prog)s ./ --dry-run
    → ./ 안의 파일만 검사, 예행연습 (실제 변경 없이 결과만 출력)

  %(prog)s ./ -y
    → ./ 안의 파일명 실제 변경

  %(prog)s /경로/TO/폴더 -y
    → 해당 폴더 파일명 실제 변경
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "directory",
        help="파일명을 바꿀 대상 폴더 경로 (예: . 또는 ./)",
    )
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="예행연습 없이 바로 실제 변경",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="실제 변경 없이 변경될 파일만 출력 (기본 동작과 동일)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="이미 NFC인 파일도 [통과]로 출력해 검사 결과 확인",
    )

    def show_help_and_exit(msg: str = "") -> None:
        if msg:
            print(f"오류: {msg}\n", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    if len(sys.argv) == 1:
        show_help_and_exit("인자를 입력해 주세요.")
    parser.error = lambda msg: show_help_and_exit(msg)

    args = parser.parse_args()

    try:
        fix_filenames_recursive(
            args.directory, dry_run=not args.yes, verbose=args.verbose
        )
    except NotADirectoryError as e:
        print(f"오류: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
