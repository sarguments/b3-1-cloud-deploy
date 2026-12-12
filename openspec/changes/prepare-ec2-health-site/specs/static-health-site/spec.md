## Purpose

별도 백엔드 없이도 실습자가 정적 웹 서비스의 홈 화면과 독립된 정상 응답을 로컬에서 검증하고 동일한 파일을 웹 서버에 옮길 수 있도록 한다.

## ADDED Requirements

### Requirement: 홈과 상태 확인
공개 웹 루트는 홈과 방식 B 상태 확인 요청에 구별되는 고정 응답을 제공해야 한다 (SHALL).

#### Scenario: 홈 요청
- **WHEN** 클라이언트가 `GET /`을 요청한다
- **THEN** HTTP 200과 `/health`를 안내하는 한국어 HTML을 받는다

#### Scenario: 상태 확인
- **WHEN** 클라이언트가 `GET /health`를 반복한다
- **THEN** 매번 HTTP 200과 본문 정확히 두 바이트 `OK`를 받는다

### Requirement: 공개 경계
배포본은 두 응답 파일 이외에 저장소 정보나 실습 자료를 포함해서는 안 된다 (MUST NOT).

#### Scenario: 미등록 경로
- **WHEN** 존재하지 않는 경로나 README, 정리 기록, Git 설정을 HTTP로 요청한다
- **THEN** HTTP 404로 응답하며 해당 자료를 보내지 않는다

#### Scenario: 복사 대상 검사
- **WHEN** 실습자가 배포할 파일 목록을 확인한다
- **THEN** 홈 문서와 상태 응답 두 일반 파일만 있고 심볼릭 링크가 없다
