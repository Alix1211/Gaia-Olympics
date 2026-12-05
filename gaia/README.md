# 가이아와 같이

Android 게임은 R60의 웹 게임을 앱에 내장합니다. 다운로드 후 오프라인에서 플레이할 수 있습니다.

공개 저장소에서는 앱이 시작될 때 GitHub 최신 릴리스를 확인합니다. 새 버전의 다운로드를 선택하면 Android 설치 알림이 표시됩니다. 비공개로 전환한 뒤에는 저장소 권한이 있는 계정으로 GitHub Releases에서 APK를 내려받아 설치하세요.

업데이트 시 `gaia/web/index.html`을 교체합니다. 초기 R60은 gzip 분할 파일로 저장되며, 빌드할 때 자동 복원됩니다.

main에 게임 변경을 푸시하면 Actions가 비공개 Actions Secret `GAIA_SIGNING_KEY_B64`와 `GAIA_SIGNING_PASSWORD`로 기존 배포 키를 불러옵니다. 다음 APK를 설치해도 패키지명과 서명이 동일하므로 앱 내부 저장 공간이 유지됩니다.
