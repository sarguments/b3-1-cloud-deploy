# B3-1 · 웹사이트를 외부에 공개하기

과제는 외부 접속을 증명하는 방법 두 가지 중 하나를 고르게 한다. 방식 A는 브라우저로 `http://<퍼블릭IP>`를 열어 페이지가 보이는지 확인하고, 방식 B는 `GET http://<퍼블릭IP>/health`가 HTTP 200과 정해진 응답을 돌려주는지 확인한다.

이 저장소는 **방식 B**를 쓴다. 가상 서버(EC2) 밖의 PC에서 `/health`를 호출해 HTTP 200과 본문 `OK`를 확인한다. 상태 코드와 본문을 글자 그대로 대조할 수 있어서 이 방식을 골랐다. 홈이 보여도 상태 파일이 빠질 수 있어 홈(`/`)도 따로 검사한다.

**시작점:** [`public/index.html`](public/index.html)은 홈, [`public/health`](public/health)는 상태 응답이다. 제출물은 바로 아래 표에 모았고, 직접 해 볼 때는 [로컬 확인](#로컬에서-먼저-확인하기)부터 시작한다.

**검증 상태:** 2026-12-16 AWS 시드니(`ap-southeast-2`)에 실제로 배포해 EC2 밖에서 `/health` 200·`OK`를 확인하고 스크린샷을 남긴 뒤 자원을 모두 지웠다. 로컬 테스트 4건도 통과했다. 실습 계정이 가입 때 시드니 리전으로 정해져 있어 시드니에서 진행했다.

## 제출물

| 요구 | 파일 |
| --- | --- |
| 아키텍처 다이어그램 | 아래 [아키텍처 다이어그램](#아키텍처-다이어그램) 절과 [`docs/architecture.png`](docs/architecture.png) (원본 [`architecture.svg`](docs/architecture.svg)) |
| 외부 접속 증빙 | 아래 [외부 접속 증빙](#외부-접속-증빙--2026-12-16-시드니-실습) 절과 [`docs/screenshots/`](docs/screenshots/) |
| 트러블슈팅 | [`docs/troubleshooting.md`](docs/troubleshooting.md) |
| 리소스 정리 체크리스트 | [`docs/cleanup-checklist.md`](docs/cleanup-checklist.md) |

## 아키텍처 다이어그램

![외부 사용자에서 IGW·공개 서브넷·보안 그룹을 거쳐 EC2의 Nginx까지 가는 요청 흐름](docs/architecture.png)

그림의 요청 흐름을 글로 옮기면 다음과 같다. 응답은 같은 길을 거꾸로 돌아가며, 서브넷 경로표의 `0.0.0.0/0 → IGW` 규칙으로 인터넷에 나간다.

```text
외부 사용자 (브라우저·curl, GET /health, TCP 80)
  │
  ▼
인터넷 게이트웨이 (IGW, VPC에 연결)
  │
  ▼
VPC 10.0.0.0/16
  └─ 공개 서브넷 10.0.1.0/24 (경로표: 0.0.0.0/0 → IGW)
       └─ 보안 그룹 (IN: TCP 80 전체, TCP 22 실습자 IP/32 · OUT: TCP 80·443)
            └─ EC2 t3.micro · Ubuntu 24.04 · 공인 IPv4
                 └─ Nginx → /health 200·OK, / 200 (웹 루트에는 파일 두 개만)
```

IAM 역할은 이 흐름 밖에 있다. 실습자가 자원을 만들고 지울 때 전환해 쓰는 권한이며 서버(EC2)에 붙이지 않는다.

## 외부 접속 증빙 · 2026-12-16 시드니 실습

원문은 서울(`ap-northeast-2`) 리전을 요구한다. 이 실습 계정은 가입 때 시드니(`ap-southeast-2`)로 정해져 있었고, 운영진이 AWS 외 다른 무료 클라우드도 쓸 수 있다고 안내했으므로 시드니에서 진행했다.

- 방식: **방식 B** (`GET /health` → HTTP 200, 본문 `OK`)
- 접속 주소: `http://32.236.184.45/health` (실습 회차 `b31-202612160712`의 임시 공인 IPv4)
- **서버는 확인 뒤 삭제했다.** 지금 이 주소로 요청하면 응답이 없다.

![EC2 밖 터미널에서 curl -i로 /health 200 OK 확인](docs/screenshots/external-terminal-health.png)

EC2 밖에서 공인 IPv4로 `/health`, `/`, `/README.md`를 요청한 화면이다. 각각 200·`OK`, 200, 404가 나왔다. 터미널 프롬프트의 `outside-pc`는 캡처용으로 붙인 이름이다. 실제 실행 위치는 교육장 Mac 위의 Ubuntu VM이다. 같은 요청을 Mac에서도 보냈고 결과는 [실행 로그](docs/deploy-2026-12-16.txt) 3절에 있다.

| 브라우저 · 홈 `/` | 브라우저 · `/health` |
| --- | --- |
| ![브라우저로 연 홈 화면](docs/screenshots/external-browser-home.png) | ![브라우저로 연 /health 화면](docs/screenshots/external-browser-health.png) |

![외부에서 SSH로 접속해 Nginx와 내부 응답 확인](docs/screenshots/external-terminal-ssh.png)

SSH로 접속해 Nginx 설정 검사, 서버 안 `localhost`의 응답, `https://example.com`으로의 송신(200)을 확인한 화면이다.

진행 순서는 다음과 같다. 시각은 한국 시간이고, 자세한 기록은 [실행 로그](docs/deploy-2026-12-16.txt)에 있다.

| 시각 | 한 일 |
| --- | --- |
| 16:12:11 | 실습 전용 IAM 역할(AWS 조작 권한 묶음)을 만들다 신뢰 정책(그 역할을 누가 넘겨받아 쓸 수 있는지 정한 규칙) 오류로 멈췄다. 이때 만들어진 자원은 없다. 원인과 조치는 [트러블슈팅](docs/troubleshooting.md)에 적었다. |
| 16:12:51~16:13:02 | EC2·VPC·보안 그룹 작업만 허용한 역할 `b31-202612160712`을 만들고 그 역할로 전환했다. |
| 16:13:04~16:13:08 | VPC(AWS 안의 전용 네트워크) `10.0.0.0/16`(10.0.x.x 범위), 공개 서브넷(VPC를 나눈 구역 중 인터넷과 통하는 곳) `10.0.1.0/24`(10.0.1.x 범위), 인터넷 게이트웨이(IGW, VPC와 인터넷을 잇는 출입구), `0.0.0.0/0 → IGW` 경로표(모든 외부 주소는 IGW로 보내는 규칙)를 만들었다. 보안 그룹(서버 앞의 방화벽 규칙)은 TCP 80을 전체에, 22는 실습자 공인 IP `/32`(그 주소 하나)에만 열고, 송신은 TCP 80·443으로 제한했다. |
| 16:13:10~16:13:25 | Ubuntu 24.04 LTS `t3.micro` 한 대를 띄웠다. 루트 볼륨(서버에 붙은 기본 디스크, AWS 이름은 EBS)은 암호화된 `gp3`(범용 SSD 종류) 8 GiB이고 종료 시 삭제된다. |
| 16:14:36~16:15:17 | SSH로 접속해 Nginx를 설치하고 `public/`의 두 파일만 `/srv/b31/public`에 올렸다. `nginx -t` 통과, 서버 안 `/` 200, `/health` 200·`OK`, `/README.md` 404를 확인했다. |
| 16:15:29 | EC2 밖(Mac)에서 공인 IPv4로 같은 세 경로를 확인했다. |
| 16:15:55~16:16:24 | 보안 그룹의 80 규칙을 일부러 빼서 외부 요청이 시간 초과되는 장애를 재현하고 복구했다. |
| 16:18:19~16:18:54 | 위 스크린샷 네 장을 찍었다. |
| 16:19:43~16:20:48 | EC2를 종료하고 네트워크와 역할을 지운 뒤 남은 자원이 없음을 다시 조회했다. [정리 체크리스트](docs/cleanup-checklist.md) 참고. |

## 주요 파일과 폴더

- [`public/index.html`](public/index.html): Nginx(웹 요청에 파일을 보내는 서버)가 제공하는 첫 화면이다.
- [`public/health`](public/health): 외부 상태 확인에 쓰는 `/health` 응답 파일이다.
- [`docs/`](docs/): 다이어그램, 실행 로그, 스크린샷, 장애 기록, 자원 정리 체크리스트를 둔다.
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

## AWS에서 직접 다시 해 볼 때의 순서

1. **리전.** 계정이 가입 때 정해진 시드니(`ap-southeast-2`)를 그대로 쓴다. 시작 전에 남은 무료 크레딧과 서버·공인 IPv4·디스크 비용을 확인한다.
2. **권한.** 루트 대신 실습 전용 IAM 사용자 또는 Role 하나를 쓴다. IAM은 ‘누가 자원을 조작할 수 있는가’를 제한한다. EC2·VPC·보안 그룹의 필요한 조회·생성·태그·연결·해제·삭제 작업만 허용한다. 예를 들어 라우팅 조회가 거부되면 거부 로그에서 `ec2:DescribeRouteTables` 필요 여부부터 확인한다. 관리자 권한(`AdministratorAccess`)이나 무관한 S3·RDS 권한은 부여하지 않는다.
3. **네트워크.** [정리표](docs/cleanup-checklist.md)에 생성 즉시 ID를 기록한다. 태그 예시는 `Project=B3-1`, `Name=b31-<역할>`이다. VPC 1개에 Public Subnet 1개를 만들고 Internet Gateway(IGW)를 VPC에 연결한다. 이 서브넷에 연결한 Route Table의 `0.0.0.0/0 → IGW`가 외부로 나가는 기본 경로다. 인스턴스에도 공인 IPv4가 필요하다.
4. **접근 제어.** Security Group(SG)은 ‘어떤 통신이 도달하는가’를 제한한다. 인바운드는 TCP 80만 `0.0.0.0/0`, TCP 22는 학습자 공인 IPv4의 `/32` 또는 지정 대역만 허용한다. SSH 전 세계 공개나 전체 포트(0–65535) 공개는 금지한다. 관리 포트를 노출하면 불필요한 접속 시도가 가능하다. 연결된 SG 전체를 확인하고 아웃바운드는 설치·검증에 필요한 통신만 허용한다.
5. **서버.** 위 서브넷에 프리 티어 대상 micro급 EC2 1대, Ubuntu LTS, EBS 8~10 GiB, 키 페어(SSH 접속용 공개 키·개인 키 한 쌍) 1개를 사용한다. 개인 키는 저장소 밖에 보관한다. SSH로 접속한 뒤 `curl -I https://example.com`으로 외부 통신을 확인한다. HTTP 응답이 없으면 라우팅과 송신 규칙부터 점검한다.
6. **게시.** EC2에 Nginx를 설치하고 실행한다. 비어 있는 전용 웹 루트에 **`public/` 안의 `index.html`, `health` 두 파일만** 복사한다. 포트 80 기본 사이트가 이 루트를 읽고 홈 문서가 `index.html`인지 확인한다. 기존 기본 페이지, 디렉터리 목록, 다른 경로로의 리다이렉트는 사용하지 않는다. 설정 문법 검사(`nginx -t`)와 서비스 상태 확인 후 변경을 반영한다.
7. **실측.** EC2 안에서 `curl -i http://localhost/`의 200과 홈 내용, `curl -i http://localhost/health`의 200과 `OK`를 확인한다. 다음에는 **EC2 밖의 PC**에서 실제 공인 IP로 바꾼 `curl -i --max-time 10 'http://<퍼블릭IP>/health'`를 실행한다. URL·상태·본문이 한 화면에 보이도록 캡처한다. 실패하면 [장애 기록지](docs/troubleshooting.md) 순서대로 확인한다.
8. **종료.** 증거를 확보하면 평가를 기다리며 서버를 켜 두지 말고 [정리표](docs/cleanup-checklist.md)로 실습 자원만 정리한다. 실패·중단 시에도 같다.

**확장 검토:** 지연과 5xx(서버 쪽 오류 응답)가 지속되면 CPU·네트워크·Nginx 로그로 병목을 먼저 찾는다. 여러 대가 필요한 근거와 별도 예산이 있을 때만 ALB(요청을 여러 서버에 나눠 주는 AWS 부하 분산기)를 검토한다. 이번 실습에서는 추가 자원을 만들지 않는다.
