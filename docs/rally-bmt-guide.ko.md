[English](rally-bmt-guide.md) | **Korean**

# Rally로 OpenStack 클라우드 테스트하기

> **관련 프로젝트이며, MCP-OpenStack-Ops의 기능이 아닙니다.** 이 가이드는 별도
> 도구로 OpenStack 클라우드 자체를 테스트합니다. MCP 서버를 설치하거나 사용하는
> 데 이 내용은 필요하지 않습니다.

![Rally task overview: 워크로드별 소요 시간, iteration, 오류, SLA 결과](../img/screenshot-rally-01-task-overview.png)

[Rally](https://rally.readthedocs.io/)는 OpenStack 클라우드에 정해진 워크로드를
실행하고, 워크로드마다 성공 여부와 각 API 호출 및 대기에 걸린 시간을
보고합니다.
[Rally-OpenStack-BMT](https://github.com/call518/Rally-OpenStack-BMT)는 이 MCP
서버가 다루는 서비스(Keystone, Nova, Cinder, Neutron, Glance, Heat, Octavia,
Barbican, Gnocchi, 쿼터, VM 데이터 플레인)를 하나의 Rally task로 묶은 별도
프로젝트입니다.

Rally와 MCP-OpenStack-Ops는 하는 일이 다르며 서로 의존하지 않습니다.

| 도구 | 하는 일 |
| --- | --- |
| MCP-OpenStack-Ops | MCP 클라이언트가 요청에 따라 OpenStack 리소스를 조회하고, 허용된 경우 변경하게 합니다 |
| Rally와 Rally-OpenStack-BMT | 테스트 리소스를 정해진 순서로 만들고 지워서 각 서비스가 동작하는지 확인하고 속도를 측정합니다 |

Rally 실행을 시작하거나 결과를 읽는 MCP 도구는 없습니다. Rally는 별도 호스트에서
실행합니다. 예를 들어 MCP 클라이언트를 연결하기 전에 클라우드를 점검하거나,
업그레이드나 설정 변경 후에 실행합니다.

이 가이드의 스크린샷은 단일 노드 Kolla-Ansible 실습 클라우드에서 기본 task
인자로 실행한 결과입니다. 리포트에 무엇이 나오는지 보여 주기 위한 것이며, 다른
클라우드의 기준값이 아닙니다.

## task가 확인하는 항목

task는 기본적으로 워크로드 134개로 구성됩니다. 각 워크로드는 Rally
시나리오(scenario) 하나를 정해진 횟수(`times`)만큼, 정해진 개수씩 동시에
(`concurrency`) 실행합니다.

| 종류 | 표시 | 목적 | 예 |
| --- | --- | --- | --- |
| 기능 | `[F]` | 기능이 처음부터 끝까지 동작하는지 확인 | 볼륨 연결, 볼륨 스냅샷에서 부팅, Heat 오토스케일링 그룹 스케일링, Barbican 인증서 컨테이너 생성 |
| 성능 | `[P]` | 동시 부하에서 소요 시간 측정 | 토큰 발급과 검증, 서버 부팅과 삭제, 볼륨 생성, 라우터 생성, 로드밸런서 생성 |
| VM 데이터 플레인 | `[F]`/`[P]` | 게스트에 접속되고 I/O가 되는지 확인 | 부팅, floating IP 연결, ping과 SSH 대기, 명령 실행, 게스트 안의 `dd` 부하 |

모든 워크로드의 SLA(service-level agreement)는 `failure_rate: max 0`입니다.
모든 iteration이 성공해야만 통과합니다. live/cold migration, resize, 배포되지
않은 서비스는 다루지 않으며, 프로젝트의
[테스트 범위](https://github.com/call518/Rally-OpenStack-BMT/blob/main/README.ko.md#테스트-범위)
항목에 목록이 있습니다.

## 결과로 알 수 있는 것

| 결과 | 리포트 위치 | 용도 |
| --- | --- | --- |
| 워크로드별 통과·실패 | Task overview의 **Success (SLA)** 열 | 이 클라우드에서 어떤 서비스 기능이 동작하는지 확인 |
| iteration과 atomic action별 소요 시간 | **Total durations** 표: Min, Median, 90%ile, 95%ile, Max, Avg | 서버가 `ACTIVE`가 되기까지의 대기처럼 작업에서 느린 단계 찾기 |
| 순서대로 본 iteration별 소요 시간 | duration 차트 | 실행 중 점점 느려지는 현상 발견 |
| 시간에 따른 동시 iteration 수 | **Load Profile** 차트 | 요청한 동시성에 실제로 도달했는지 확인 |
| 소요 시간 히스토그램과 성공 비율 | **Distribution** 차트 | 분산과 이상치 확인 |
| atomic action별 시간 비중 | **Details** 탭 | 여러 단계로 된 워크로드에서 시간을 가장 많이 쓰는 단계 확인 |
| 실패한 iteration별 예외 유형, 메시지, traceback | **Failures** 탭 | 클라우드 장애와 테스트 정의 문제 구분 |
| 기준 실행과의 비교, 추이 | `rally task report <uuid> <uuid>`, `rally task trends` | 변경 후 실행을 이전 실행과 비교 |

atomic action은 `nova.boot_server`나 `cinder_v3.create_volume`처럼 iteration
안의 API 호출 하나 또는 대기 하나를 말합니다.

## task 실행

아래 절차는
[Rally-OpenStack-BMT README](https://github.com/call518/Rally-OpenStack-BMT/blob/main/README.ko.md#설정)를
줄인 것입니다. 정확한 내용과 모든 task 인자는 그 README를 기준으로 하십시오.
README에는 rally-openstack 4.1.0, rally 5.2.0으로 테스트했다고 적혀 있습니다.

Rally 호스트의 사전 조건:

- Python 3.11 이상과 [uv](https://docs.astral.sh/uv/)
- 클라우드 API endpoint로의 네트워크 접근. 오토스케일링 워크로드용 Heat CFN
  API(`heat-api-cfn`, 포트 8000) 포함
- 클라우드 관리자(admin) 자격 증명
- 브라우저로 HTML 리포트를 보려면 웹 서버

1. 가상 환경에 Rally를 설치합니다.

   ```bash
   git clone https://github.com/call518/Rally-OpenStack-BMT.git
   cd Rally-OpenStack-BMT
   uv venv --seed --python 3.12 .venv
   uv pip install --python .venv rally-openstack
   source .venv/bin/activate
   ```

2. Rally 데이터베이스를 `/tmp` 밖에 둡니다. `~/.rally/rally.conf`의
   `connection`을 슬래시 네 개로 시작하는 절대 경로로 설정합니다. 예:
   `sqlite:////home/rally/rally.sqlite`

   ```bash
   mkdir -p ~/.rally
   cp rally.conf.template ~/.rally/rally.conf
   rally db create            # only for a new, empty database
   ```

3. 클라우드를 등록합니다. 먼저 `env.yaml`에 `auth_url`, 비밀번호, 사용자를
   채웁니다. 이 파일에는 자격 증명이 들어가며 git에서 제외됩니다.

   ```bash
   cp env.yaml.template env.yaml
   rally env create --name OpenStack-Kolla-Single --spec env.yaml
   rally env check
   ```

4. 저장소 루트에서 task를 검증하고 실행합니다. task 안의 Heat 템플릿 경로는
   현재 디렉터리 기준입니다.

   ```bash
   rally task validate kolla-single-full.yaml.jinja
   rally task start kolla-single-full.yaml.jinja
   ```

   `rally task start`는 모든 SLA가 통과하면 `0`, 하나라도 실패하면 `2`로
   종료합니다. 서비스를 건너뛰거나 부하를 바꾸려면 `--task-args`를 넘깁니다.
   예: `--task-args '{"enable_octavia": false, "perf_concurrency": 6}'`

5. HTML 리포트를 만듭니다.

   ```bash
   rally task report --out kolla-single-full.html    # report of the last task
   ```

   리포트는 AngularJS, D3, NVD3를 공개 CDN에서 불러오므로, 리포트를 여는
   브라우저에서 인터넷에 접속할 수 있어야 합니다.

6. 남은 리소스를 확인합니다. Rally는 자신이 만든 리소스(이름이 `s_rally_`
   또는 `c_rally_`로 시작)를 지우지만, 정리 실패는 경고로만 기록됩니다.

## 리포트 읽기

### Task overview

맨 위 스크린샷의 페이지는 모든 워크로드의 load duration, full duration,
iteration 수, 오류 수, SLA 결과를 보여 줍니다. 여기서 시작하십시오.
**Success (SLA)** 열의 빨간 X는 실패한 iteration이 하나 이상 있는 워크로드입니다.

*Load duration*은 iteration만의 시간이고, *full duration*은 여기에 테스트
사용자와 네트워크 같은 context를 Rally가 준비하고 정리하는 시간을 더한
값입니다.

### 워크로드 overview

![워크로드 overview: SLA, total durations, duration 차트, load profile, distribution](../img/screenshot-rally-02-scenario-overview.png)

왼쪽 메뉴에서 워크로드를 고릅니다. **Overview** 탭에는 다음이 나옵니다.

- **Service-level agreement**: 기준, 측정값, 결과
- **Total durations**: atomic action마다 한 행, 그다음 iteration 전체를 나타내는
  `total` 행. `duration`은 시나리오 수행 시간이고, `idle_duration`은
  시나리오가 스스로 요청한 대기(sleep) 시간입니다
- iteration별 소요 시간, 시간에 따른 동시 iteration 수(**Load Profile**),
  소요 시간 히스토그램(**Distribution**)

백분위수에는 iteration이 충분히 있어야 합니다. 대부분의 `[F]` 워크로드처럼
`times`가 1이나 2이면, 표를 통계가 아니라 한 번 실행한 기록으로 읽으십시오.

### atomic action 상세

![Details 탭: 서버 수명 주기 워크로드에서 atomic action별 시간 비중](../img/screenshot-rally-03-atomic-details.png)

**Details** 탭은 iteration을 atomic action 단위로 나눠 보여 줍니다. 이 예에서는
`nova.soft_reboot_server`가 수명 주기 워크로드 시간의 63%를 차지합니다. 게스트
이미지가 soft reboot 요청을 어떻게 처리하는지처럼, 살펴볼 단계를 알려 줍니다.

### Failures

![Failures 탭: 실패한 iteration별 예외 유형과 메시지](../img/screenshot-rally-04-failures.png)

**Failures** 탭은 실패한 iteration이 있을 때만 나타납니다. 타임스탬프,
iteration 번호, 예외 유형, 메시지를 보여 주며, ▶로 행을 펼치면 traceback이
나옵니다.

실패를 클라우드 장애로 보고하기 전에, 원인이 클라우드인지 테스트 정의인지
확인하십시오.

| 증상 | 보통의 의미 | 확인할 곳 |
| --- | --- | --- |
| 리소스가 `ERROR`가 되거나, 대기가 시간 초과되거나, API가 `5xx`를 반환 | 클라우드 장애 | 메시지의 request ID로 서비스 로그 확인 |
| 인자 값에 대한 `400`, 입력을 더 구체적으로 요구하는 `409`, traceback의 Python `TypeError`/`AttributeError` | task 인자 누락, 기능에 필요한 것보다 낮은 API microversion, 또는 시나리오 버그 | 워크로드의 **Input task** 탭, 시나리오 인자, `api_versions` context |

스크린샷의 실패는 두 번째 경우입니다. 프로젝트에서 보이는 네트워크가 둘 이상인데
요청에 네트워크가 지정되지 않아 Nova가 네트워크를 고를 수 없습니다.
rally-openstack 4.1.0의 `NovaServers.boot_and_delete_multiple_servers`는
`auto_assign_nic` 인자가 `true`일 때만 네트워크를 고릅니다.

### 수치의 한계

- Rally는 대기 시간을 polling으로 측정합니다. Cinder의 기본 polling 간격은
  2초(`rally.conf`의 `[openstack]` 섹션에 있는
  `cinder_volume_create_poll_interval` 등)이므로, 짧은 볼륨 작업은 백엔드의
  실제 지연과 관계없이 약 2초로 나타납니다.
- 기본값은 작은 테스트 클라우드용 가벼운 부하입니다. 용량 한계를 찾으려면
  프로젝트의 [부하](https://github.com/call518/Rally-OpenStack-BMT/blob/main/README.ko.md#부하)
  항목에 설명된 대로 프로젝트 쿼터를 먼저 늘린 뒤 `api_concurrency`,
  `perf_times`, `perf_concurrency`를 올리십시오.
- 소요 시간 한도는 클라우드마다 다르므로 설정하지 않았습니다. 한 실행의 task
  UUID를 기준(baseline)으로 보관하고 이후 실행과 비교하십시오.

  ```bash
  rally task list                                          # find task UUIDs
  rally task report <baseline-uuid> <new-uuid> --out compare.html
  rally task trends <uuid> <uuid> ... --out trends.html
  ```
