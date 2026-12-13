# B3-1 · 웹사이트를 외부에 공개하기

외부 검증은 **방식 B**를 선택한다. 목표는 외부에서 `GET http://<퍼블릭IP>/health`를 호출해 HTTP 200과 본문 `OK`를 확인하는 것이다. EC2는 AWS에서 빌리는 가상 서버다.

스마트팩토리 설비 상태 페이지를 예시로 쓴다. 페이지는 실습용이며 실제 설비 상태를 수집하지 않는다.

**시작점:** [`public/index.html`](public/index.html)은 홈, [`public/health`](public/health)는 상태 응답이다. 아래 로컬 확인 절차부터 시작한다.

**검증 상태:** 아직 AWS에 배포하지 않았다. 로컬 확인은 EC2의 외부 접속 증거가 아니다.

## 주요 파일과 폴더

- [`public/index.html`](public/index.html): 설비 상태 페이지. Nginx(웹 요청에 파일을 보내는 서버)가 제공하는 첫 화면이다.
- [`public/health`](public/health): 외부 상태 확인에 쓰는 `/health` 응답 파일이다.
- [`docs/`](docs/): 배포 중 장애 기록과 자원 정리 체크리스트를 둔다.
- [`tests/test_site.py`](tests/test_site.py): 로컬에서 홈·상태 경로와 공개 범위를 확인한다.

## 로컬에서 먼저 확인하기

저장소 루트에서 Python 3 표준 라이브러리만 사용한다. `python3`가 설치되어 있으면 macOS와 Linux에서 같은 명령으로 확인할 수 있다. 테스트는 같은 컴퓨터에서만 접속할 수 있는 루프백 주소의 빈 포트를 사용하고 종료한다. 8080을 이미 사용 중이면 미리보기와 아래 curl의 포트 번호를 함께 바꾼다.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -u -m http.server 8080 --bind 127.0.0.1 --directory public
```

다른 터미널에서 확인한 뒤 서버 터미널에서 `Ctrl+C`로 종료한다.

```sh
curl -q --noproxy '*' -siS --max-time 4 http://127.0.0.1:8080/
curl -q --noproxy '*' -siS --max-time 4 http://127.0.0.1:8080/health
curl -q --noproxy '*' -siS --max-time 4 http://127.0.0.1:8080/README.md
```

기대값은 순서대로 200과 한국어 홈, 200과 두 바이트 `OK`, 404다. 상태 파일은 확장자가 없어 미리보기 서버가 다운로드 형식으로 보낼 수 있다. 방식 B는 curl로 상태와 본문을 함께 본다. **Python 미리보기 서버를 외부에 열지 않는다.**

## AWS 서울 실습 순서 · 학습자 직접 수행

1. **시작 조건.** 원문은 AWS 서울(`ap-northeast-2`)을 요구한다. 계정의 프리 티어 적용 범위·잔여량과 인스턴스, 공인 IPv4, EBS, 전송 비용을 먼저 확인한다. 무료 범위가 불명확하면 생성하지 않는다. OCI 등 대체 환경은 교육기관이 허용한 범위와 증빙 방법을 문서로 확인하기 전에는 인정된 것으로 보지 않는다.
2. **권한.** 루트 대신 실습 전용 IAM 사용자 또는 Role 하나를 쓴다. IAM은 ‘누가 자원을 조작할 수 있는가’를 제한한다. EC2·VPC·보안 그룹의 필요한 조회·생성·태그·연결·해제·삭제 작업만 허용한다. 예를 들어 라우팅 조회가 거부되면 거부 로그에서 `ec2:DescribeRouteTables` 필요 여부부터 확인한다. 관리자 권한(`AdministratorAccess`)이나 무관한 S3·RDS 권한은 부여하지 않는다.
3. **네트워크.** [정리표](docs/cleanup-checklist.md)에 생성 즉시 ID를 기록한다. 태그 예시는 `Project=B3-1`, `Name=b31-<역할>`이다. VPC 1개에 Public Subnet 1개를 만들고 Internet Gateway(IGW)를 VPC에 연결한다. 이 서브넷에 연결한 Route Table의 `0.0.0.0/0 → IGW`가 외부로 나가는 기본 경로다. 인스턴스에도 공인 IPv4가 필요하다.
4. **접근 제어.** Security Group(SG)은 ‘어떤 통신이 도달하는가’를 제한한다. 인바운드는 TCP 80만 `0.0.0.0/0`, TCP 22는 학습자 공인 IPv4의 `/32` 또는 지정 대역만 허용한다. SSH 전 세계 공개나 전체 포트(0–65535) 공개는 금지한다. 관리 포트를 노출하면 불필요한 접속 시도가 가능하다. 연결된 SG 전체를 확인하고 아웃바운드는 설치·검증에 필요한 통신만 허용한다.
5. **서버.** 서울의 위 서브넷에 프리 티어 대상 micro급 EC2 1대, Ubuntu LTS, EBS 8~10 GiB, 키 페어 1개를 사용한다. 개인 키는 저장소 밖에 보관한다. SSH로 접속한 뒤 `curl -I https://example.com`으로 외부 통신을 확인한다. HTTP 응답이 없으면 라우팅과 송신 규칙부터 점검한다.
6. **게시.** EC2에 Nginx를 설치하고 실행한다. 비어 있는 전용 웹 루트에 **`public/` 안의 `index.html`, `health` 두 파일만** 복사한다. 포트 80 기본 사이트가 이 루트를 읽고 홈 문서가 `index.html`인지 확인한다. 기존 기본 페이지, 디렉터리 목록, 다른 경로로의 리다이렉트는 사용하지 않는다. 설정 문법 검사(`nginx -t`)와 서비스 상태 확인 후 변경을 반영한다.
7. **실측.** EC2 안에서 `curl -i http://localhost/`의 200과 홈 내용, `curl -i http://localhost/health`의 200과 `OK`를 확인한다. 다음에는 **EC2 밖의 PC**에서 실제 공인 IP로 바꾼 `curl -i --max-time 10 'http://<퍼블릭IP>/health'`를 실행한다. URL·상태·본문이 한 화면에 보이도록 캡처한다. 실패하면 [장애 기록지](docs/troubleshooting.md) 순서대로 확인한다.
8. **종료.** 증거를 확보하면 평가를 기다리며 서버를 켜 두지 말고 [정리표](docs/cleanup-checklist.md)로 실습 자원만 정리한다. 실패·중단 시에도 같다.

## 결과물과 실제 증거 · 아직 없음

**직접 그릴 설계도:** `docs/architecture.png` 또는 `docs/architecture.pdf` 중 한 장. VPC와 Public Subnet의 경계, VPC에 붙은 IGW, 서브넷의 EC2와 SG를 표시한다. 외부 요청이 공인 IPv4를 통해 IGW를 지나 EC2의 SG에서 TCP 80 허용을 받고 Nginx에 닿는 과정과 응답이 나가는 기본 경로를 구분한다. 실제 설정과 대조 후 이 문서에 연결한다.

| 실측 항목 | 실제 값·시각 또는 증거 링크 |
| --- | --- |
| VPC·서브넷·IGW 연결·경로표 연결 및 기본 경로 | |
| SG 인바운드·아웃바운드와 IAM 권한 근거 | |
| EC2·SSH·외부 통신·Nginx 실행·내부 HTTP 응답 | |
| 방식 B 외부 접속 URL 또는 공인 IP | |
| 외부 결과 스크린샷 1장 이상·HTTP 상태·본문 | |
| 직접 그린 설계도 | |

증거는 실측 후에만 채운다. 키·토큰·계정 정보와 개인 접속 IP는 공개하지 않는다. 제출 사본은 서버 URL과 응답이 보이도록 민감한 부분만 가린다. 장애 보고서와 정리 근거도 별도 문서에 작성한다.

**확장 검토:** 지연과 5xx가 지속되면 CPU·네트워크·Nginx 로그로 병목을 먼저 찾는다. 여러 대가 필요한 근거와 별도 예산이 있을 때만 ALB를 검토한다. 이번 실습에서는 추가 자원을 만들지 않는다.
