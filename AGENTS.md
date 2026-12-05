# 가이아와 같이 — 필수 개발 인수인계

**새 대화창, 새 개발 에이전트, 새 작업 환경에서 가장 먼저 읽을 것.**
이 파일은 `gaia` Android 게임에 적용한다. 확인하지 않은 사실을 완료로 기록하지 않는다.

## 1. 기준 소스와 작업 원칙
- 저장소: https://github.com/Alix1211/Gaia-Olympics
- 작업 브랜치: `gaia/rush-one-tap-extreme` (다른 브랜치, 특히 과거 `gaia-rumble` 또는 `main`으로 임의 전환 금지)
- 기준 R60, 버튼 잘림 수정 커밋 `6c99c047707697b82f0000faa0cfa7caeb523a5d`. 작업 시작 시 원격 HEAD를 확인하고 그 이후 변경사항 및 미커밋 작업도 확인한다.
- 1~13장 시나리오 및 장별 연출, 기존 리소스와 게임 디자인을 유지한다. 사용자가 지시하지 않은 시스템·미술·밸런스 변경 금지.
- 최신 작업: 능력창 기(技) 연계기 습득 버튼이 잘리는 문제의 CSS 수정이 커밋됨. 실제 R60 화면에서 선택자 일치, 버튼 표시와 터치, PP 차감 및 습득을 검증해야 한다. 현재 실제 APK 검증 미완료.
- 주 테스트 환경: 가로 2000×1200(5:3), 터치 및 안드로이드 뒤로가기. 소스/테스트/APK 결과를 구별하여 보고한다.

## 2. 앱 식별 및 서명 (절대 임의 변경 금지)
- 앱 표시 이름: `가이아와 같이`
- 패키지명: `com.alix1211.gaia.kamurocho`
- APK 파일명: **`Gaia.apk`** (버전/날짜/NEW/FINAL 등 접미사 금지). 버전은 Android 내부 versionCode/versionName으로 관리한다. 이후 업데이트는 설치된 버전보다 큰 versionCode를 사용한다.
- 서명키: `gaia-release.p12` (PKCS12), 별칭 `gaia`.
- 2026-12-05 사용자가 이전 APK를 제거하고 새 서명으로 한 번만 초기 설치하기로 승인했다. 새 키를 생성했으며 이 키로 서명된 첫 APK의 빌드/설치는 아직 확인되지 않았다. 이후 새 키 생성 금지. 기존 앱 삭제는 이번 최초 전환에만 필요하며 로컬 저장 데이터가 삭제될 수 있다.
- 고정 인증서 SHA-256: `C5:10:AD:71:F0:E7:C6:F7:3F:08:58:4E:55:C6:B3:EA:E9:AB:8A:07:65:DB:4E:10:57:A1:D9:B6:FD:73:63:B7`.
- 사용자가 보관할 비공개 백업: `Gaia-signing-backup.zip` (키와 암호). 비밀키와 암호를 저장소, 공개 릴리스, 로그, 채팅 본문에 넣지 않는다. 새 채팅에서 파일이 보이지 않는다고 새 키를 만들지 말고 기존 백업 또는 Actions Secrets를 사용한다.
- GitHub Actions Secrets: `GAIA_SIGNING_KEY_B64`(PKCS12 파일 전체의 Base64), `GAIA_SIGNING_PASSWORD`(암호). 새 키로 등록 완료 여부는 미확인. 기존 실패 기록에서는 키 값 누락으로 빌드가 중단됐다.

## 3. 빌드 및 검증
- `gaia/android/build.sh`는 `gaia/web/index.html`이 있으면 직접 사용한다. 없으면 `gaia/web/index.html.gz.part-*`를 합쳐 압축 해제 후 `gaia/web/update_r60.py`를 실행한다. 임의로 index.html을 추가해서 패치 적용을 우회하지 않는다.
- `gaia/web/chapter_presentation.py`, `.js`, `.css`, `chapter_scenes.json`은 장별 연출 패치에 사용된다.
- JDK 17, Android SDK platform 35 / build-tools 35.0.0. 로컬 빌드는 `ANDROID_HOME`, `VERSION_CODE`, `GAIA_SIGNING_KEY`, `GAIA_SIGNING_PASSWORD`를 설정한 후 `bash gaia/android/build.sh` 실행. 결과 `gaia/android/build/Gaia.apk`.
- `.github/workflows/gaia-apk.yml`: main push 또는 수동 실행. 현재 작업 브랜치에 커밋만 하면 자동 빌드되지 않는다. 비밀값 등록 후 작업 브랜치 지정하여 `gh workflow run gaia-apk.yml --repo Alix1211/Gaia-Olympics --ref gaia/rush-one-tap-extreme` 실행. 실행 결과 및 릴리스 APK 확인. main에 임의 병합하지 않는다.
- `apksigner verify --verbose --print-certs`로 APK 서명 검증 및 SHA-256 일치 확인. 패키지명과 versionCode도 확인하고 실제 기기 덮어쓰기 및 저장 유지 확인(최초 서명 전환 이후).
- 마지막 작업 기록은 아래에 날짜, 브랜치, 커밋, 변경 파일, 검증 범위, APK 링크/빌드 결과, 남은 문제를 갱신한다. 소스만 수정한 상태를 APK 완성이라고 하지 않는다.

## 4. 최근 작업 기록
- 2026-12-05: `ddf7bcc7805b9755a79765992bd179e1ac421151` 장별 삽화/내레이션 연출 추가.
- 2026-12-05: `6c99c047707697b82f0000faa0cfa7caeb523a5d` 연계기 습득 버튼 CSS 패치. 원격 커밋 확인, 실제 R60 UI 검증 필요.
- 2026-12-05: 새 고정 서명키 생성 및 백업. 현재 환경에 Android SDK 없음, 원격 PC 미연결, GitHub Secrets 쓰기 권한 미지원으로 새 키 등록/서명 APK 빌드 미완료. 다음 작업은 기존 백업 등록과 실제 최신 APK 빌드 및 테스트. 신규 키를 다시 생성하지 말 것.
