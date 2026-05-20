# win-mac-filename-compat

Windows와 macOS 간 한글 파일명 호환성 문제를 해결하는 간단한 CLI 도구입니다.

## 문제 상황

macOS는 기본적으로 **NFD** (Normalization Form D)를 사용하여 Unicode 한글을 저장합니다.  
예: `가` → `ㄱ` + `ㅏ`

반면, Windows는 **NFC** (Normalization Form C)를 사용합니다.  
예: `가` → `가`

이로 인해 macOS에서 생성한 파일을 Windows로 옮기면 파일명이 깨지거나, 동일한 이름으로 인식되지 않는 문제가 발생합니다.

## 해결 방법

이 스크립트는 지정한 폴더와 그 하위 폴더 전체를 재귀적으로 검사하여,  
**NFD → NFC**로 파일명과 폴더명을 변환합니다.

## 설치

1. 리포지토리를 클론합니다:
```bash
cd ~/Documents/GitHub/haru398801/win-mac-filename-compat
```

2. Python 3이 설치된 환경에서 바로 실행할 수 있습니다. 별도의 추가 패키지는 필요하지 않습니다.

## 사용법

### 기본 사용법 (dry-run)
실제 변경 없이 어떤 파일이 바뀔지 먼저 확인합니다:

```bash
python file_name_win_mac_matcher.py ./ --dry-run
```

### 실제 변환
`-y` 또는 `--yes` 옵션으로 실제 변환을 수행합니다:

```bash
python file_name_win_mac_matcher.py ./ -y
```

### 상세 출력
`-v` 또는 `--verbose` 옵션으로 이미 NFC인 파일도 함께 확인합니다:

```bash
python file_name_win_mac_matcher.py ./ -v
```

## 옵션

| 옵션 | 설명 |
|------|------|
| `<directory>` | 기준이 될 폴더 경로 |
| `-y`, `--yes` | 예행연습 없이 바로 실제 변경 |
| `--dry-run` | 실제 변경 없이 변경될 파일만 출력 (기본 동작) |
| `-v`, `--verbose` | 이미 NFC인 파일도 [통과]로 출력 |

## 주의사항

- **dry-run 먼저 권장**: `-y` 옵션을 사용하기 전에 항상 `--dry-run`으로 먼저 확인하세요.
- macOS에서 Windows로 파일을 이동하기 전에 실행하면 Windows 호환성이 확보됩니다.
- 깊은 디렉터리 구조에서도 재귀적으로 동작합니다.

## 라이선스

MIT License
