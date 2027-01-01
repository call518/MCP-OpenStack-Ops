[English](validation.md) | **Korean**

# 검증 근거

이 파일은 도구를 어떻게 검증했는지 기록합니다. 테스트 클라우드에서의 live 점검, Claude
Code 프롬프트 점검, 로컬 단위 테스트가 포함됩니다. README의
[OpenStack CLI와 MCP 도구 매핑](../README.ko.md#-openstack-cli와-mcp-도구-매핑)의
Status 열은 이 결과를 명령별로 요약한 것이고, 이 파일에는 그 근거가 되는 날짜, 소스
리비전, 테스트 조건, 결과 수치를 남깁니다.

live 분류는 도구 단위(중복 없는 도구 수)로 세고, 단위 테스트 결과는 테스트 케이스
수로 셉니다. partial check나 targeted check는 명시한 경로만 다루며, 이전의
전체 요약을 갱신하지 않습니다.

## 검증 기록

- **Live 스냅샷 (2026-11-04, `a57b165` 기반 작업 트리):** 이 live 스냅샷은 현재 작업
  트리의 변경보다 앞선 것입니다. 이 live 분류는 과거의 근거로 남아 있으며, 이번
  변경에 대해 다시 실행하지 않았습니다.
- **Live 도구 점검:** 그 리비전에 등록된 도구 105/105개를 실행했습니다. 76개 도구는
  최소 한 개의 live 경로가 통과했습니다. 28개 도구는 테스트 클라우드에 Octavia, Aodh,
  Neutron QoS, floating IP port-forwarding API가 없어 사용할 수 없었습니다. 도구
  하나(`set_server_dump`)는 지원하지 않는다는 결과를 반환했습니다. 당시 메시지는 SDK
  제약 탓으로 돌렸지만, Nova는 trigger-crash-dump를 제공하며 이 도구가 구현하지 않은
  것입니다. `set_snapshot` 상태
  수정은 전체 실행 후 따로 재검증했습니다. 실제 스냅샷이 `available`에 도달했고, 격리된
  테스트 프로젝트는 삭제했습니다. 이 수치는 개별 호출 수가 아니라 도구 단위 분류입니다.
- **Claude Code 프롬프트 점검:** 문서화된 예시 118/118개를 실제 MCP 서버에 요청했습니다.
  99개가 도구 작업을 완료했으며, 처음에 잘못된 자리표시자로 실패한 뒤 재시도로 성공한
  두 건을 포함합니다. 그 99개 중 두 건은 밝혀 둔 테스트용 대체 값을 써서 요청과 정확히
  같지는 않습니다. 복합 보고서 5개는 선택 API가 없어 부분 결과였고, 직접 요청 7개는
  해당 클라우드 서비스나 확장 기능이 없어 실행하지 못했으며, 조회성 요청 7개는 비대화형
  Claude 권한 정책 때문에 제한되었습니다.
- **후속 targeted check:** `/mcp/.well-known/openid-configuration`은 인증 없이 404를
  반환했습니다. 실제 Nova action 목록은 목록에 완료 시각이 없다고 명시적으로 보고했고,
  선택적인 이벤트 상세 조회는 이벤트 결과를 반환해 마지막 완료 시각을 계산했습니다. 새로
  추가된 HTTP 전용 다중 사용자 테스트 예외는 **Live unverified**입니다. 안전하게 실패하는
  기본값, 명시적 opt-in, endpoint 생성, 시작 시 경고만 로컬에서 테스트했습니다.
- **텔레메트리 targeted check (2026-11-08 UTC, partial, `d954eba` 기반의 커밋되지 않은
  작업 트리):** 테스트 클라우드에 Ceilometer, Gnocchi, Aodh를 추가한 뒤
  `set_alarms`와 새 `get_gnocchi_*` 도구 4개만 MCP 서버로 다시 실행했습니다. 이 partial
  check는 위의 105개 도구 live 요약을 갱신하지 않습니다. 다섯 도구 모두 최소 한 개의
  live 경로가 통과했습니다. metric UUID만으로 조회할 때의 metric 소유권 수정은 MCP
  서버를 다시 만든 뒤 live로 재검증했습니다. 테스트 클라우드의 ceilometer-compute
  agent가 시작 시 libvirt에 연결하지 못해 처음에는 polling metric이 없었고, 그 agent를
  재시작한 뒤 `cpu`, `memory.usage`, 디스크 I/O, 네트워크 I/O 측정값을 도구로 읽었습니다.
  Aodh는 `cpu` `rate:mean` 알람을 예상대로 `ok`와 `alarm` 상태로 평가했습니다. 테스트
  알람은 삭제했습니다.
- **집계 targeted check (2026-11-09 UTC, partial, `a5115d3` 기반의 커밋되지 않은 작업
  트리):** 새 `get_gnocchi_aggregates` 도구만 MCP 서버로 실행했습니다. 테스트 프로젝트에
  인스턴스가 하나뿐이어서 순위와 그룹화는 각각 시계열 하나를 반환했습니다. 그 실행 후
  null 구간 출력, metric 이름 검증, 실패 힌트를 바꿨고, 이 변경과 핵심 집계 경로를 현재
  작업 트리로 시작한 두 번째 streamable-HTTP MCP 서버로 다시 실행했습니다.
- **openstacksdk 사용 targeted check (2026-11-10 UTC, partial, PR #83을 병합하고
  openstacksdk 4.22.0을 고정한 커밋 `c2de34c`):** 그 병합으로 바뀐 경로만 실행했습니다.
  in-process MCP 클라이언트로, 변경 도구를 켜고, 관리자 계정으로, 고정된 의존성
  (openstacksdk 4.22.0, fastmcp 3.4.10)을 사용했습니다. 테스트 클라우드는 단일 노드
  배포(compute microversion 최대 2.100)로 Nova, Neutron, Cinder(백업 포함), Glance,
  Heat가 있었고 Octavia, Neutron QoS, port forwarding은 없었으며 compute 호스트는
  하나뿐이었습니다. 비동기 작업은 openstacksdk로 최종 상태까지 확인했습니다(상태당
  300초, 백업은 600초). 점검 73개 중 68개가 통과했고, 실패 5개는 테스트 스크립트에서
  비롯된 것이었습니다(출력 파싱, 문자열로 넘긴 metadata 인자, 잘못된 도구를 대상으로 한
  점검). 해당 경로를 재검증한 결과 lock/unlock 보고, metadata 설정, rebuild 후 metadata
  유지가 통과했습니다. `get_project_details`는 quota가 아니라 리소스 개수를 보고하므로,
  어떤 등록된 도구도 호출하지 않는 `get_project_info()`의 quota 필드 수정은 확인하지
  못하며 그 수정은 단위 테스트만 했습니다. 테스트 리소스는 모두 삭제했습니다. 이 partial
  check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **fastmcp 4 의존성 점검 (2026-11-10 UTC, partial, `aa668de` 기반의 커밋되지 않은
  작업 트리):** `uv.lock`을 fastmcp 4.1.6과 mcp 2.3.0으로 올렸고, `mcp-server` 이미지가
  이제 `uv.lock`의 패키지를 정확히 그대로 설치합니다. 위와 같은 targeted check를 이 의존성으로
  in-process MCP 클라이언트를 통해 다시 실행했으며, 테스트 스크립트 오류 3개를 고치고
  `get_project_details` 점검은 뺐습니다. `get_gnocchi_service_info`와
  `get_gnocchi_metrics`도 조회했습니다. 점검 74/74개가 통과했고 테스트 리소스는 모두
  삭제했습니다. 로컬에서 빌드한 `mcp-server` 이미지가 Streamable HTTP로 도구 110개를
  제공했고, 위에 이름이 나온 Gnocchi 조회 도구 두 개와 `get_gnocchi_resources`를 포함한
  조회 도구 13개가 결과를 반환했습니다. 로컬에서 빌드한 `mcpo-proxy` 이미지(mcpo 0.0.20,
  mcp 1.30.0, FastAPI 0.128.0)가 그 서버에 연결해 도구 110개를 노출했고,
  `get_service_status`, `get_gnocchi_resources`, `get_volume_list`가 결과를
  반환했습니다. 두 이미지 모두 배포하지 않았습니다. 이 partial check는 위의 105개 도구
  요약을 갱신하지 않습니다.
- **볼륨 부팅 targeted check (2026-11-10, `set_instance` 볼륨 부팅 변경이 들어간
  `84c346d` 기반 작업 트리를 로컬에서 다시 빌드한 `mcp-server` 이미지로 제공):**
  `boot_from_volume`과 `volume_size=10`을 준 `set_instance` 생성 호출 한 번으로
  `private-net`에 서버 3대를 만들었습니다. `get_instance`는 세 대 모두 ACTIVE로
  보고했고, `get_server_volumes`는 각각 `/dev/vda`에 연결된 부팅 가능하고 in-use인
  `__DEFAULT__` 타입 10 GB 볼륨을 보고했습니다. 기존 볼륨으로 부팅(`boot_volume`)과
  서버 삭제 시 볼륨 삭제는 확인하지 않았습니다. 서버 3대는 사용자를 위해 실행 상태로
  두었습니다. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **OpenStack 2026.1 live 점검 (2026-11-10 UTC, 일회용 OzarLand
  openstack-quick-lab 클라우드, Kolla-Ansible 22.2.0 all-in-one, compute
  microversion 최대 2.103, 관리자 계정):** 변경 도구를 켠 채
  `scripts/live_tool_check.py`를 openstacksdk 4.22.0과 4.9.0으로 in process 실행했고,
  PyPI 패키지를 서버로 써서 Streamable HTTP로도 실행했습니다. 최종 상태는
  openstacksdk로 폴링했으며 테스트 리소스는 남지 않았습니다.
  - **릴리스 3.7.3 (`aa668de`), Cinder가 없는 클라우드:** 변경 도구 실행마다 호출
    238/242개와 최종 상태 점검 54/54개, 읽기 전용은 호출 72/76개였습니다. 57개 도구가
    통과했고, 5개는 Cinder 부분을 사용할 수 없다고 보고하며 통과했고, 40개는 없는
    서비스가 필요했고, 3개는 오류 경로만 실행했습니다. 실패 4건은 Gnocchi가 없는
    클라우드에서의 `get_gnocchi_*` 호출이었고, `get_gnocchi_measures`는 호출하지
    않았습니다(110개 중 109개). 호출한 Cinder 도구 13개는 약
    0.01초 만에 엔드포인트 URL 없이 "Block Storage (Cinder) service is not
    available"을 보고했습니다.
  - **릴리스 3.7.6 (`f528b03`), Cinder 추가 (LVM, NFS 백업):** 변경 도구 실행마다 호출
    248/253개와 최종 상태 점검 59/59개였습니다(PyPI 설치는 fastmcp 4.1.7을 받음).
    74개 도구가 통과했고, 27개는 없는 서비스(Octavia, Aodh, Neutron QoS)가 필요했고,
    3개는 오류 경로만 실행했습니다. `set_volume_backups`는 partial이었고
    `get_gnocchi_*` 도구 4개는 실패했는데, 둘 다 다음 기록에서 고친 테스트 스크립트
    오류 때문이었으며, 다음 기록에서는 `get_gnocchi_measures`도 호출합니다(여기서는
    110개 중 109개 호출).
  - **3.7.6의 Cinder 및 볼륨 부팅 targeted check** (openstacksdk 4.22.0과 4.9.0): 연결과
    분리, 연결된 볼륨의 전체 및 증분 백업, 새 볼륨과 원본 볼륨으로의 복원, 스냅샷,
    transfer, Cinder가 포함된 종합 보고서가 통과했습니다(호출 30/30개, 점검 24/24개).
    `volume_type`을 지정한 새 1 GB 루트 볼륨, 부팅 가능한 기존 볼륨, 한 번의 호출로
    만든 서버 2대의 `set_instance` 생성이 ACTIVE에 도달했습니다. `boot_source`는 요약
    모드와 상세 모드에서 모두 맞았고, 루트 볼륨은 서버와 함께 삭제되었으며
    `delete_on_termination=false`이면 유지되었습니다. 잘못된 옵션 조합 6개는 서버를
    만들지 않고 거부되었고(호출 19/19개, 점검 20/20개), 사용 중인 부팅 볼륨을 준 별도
    호출도 같은 방식으로 거부되었습니다.
  - **Gnocchi 오류 및 live 스크립트 수정 (`f528b03` 기반 작업 트리):** openstacksdk
    4.22.0과 4.9.0에서 호출 256/256개와 최종 상태 점검 61/61개였고, 110개 도구를 모두
    호출했습니다. 75개가 통과했고, 32개는 없는 서비스가 필요했으며(이제 "Metric
    service (Gnocchi) is not available"을 보고하는 `get_gnocchi_*` 도구 5개 포함),
    3개는 오류 경로만 실행했고, partial이나 실패는 없었습니다.
  - **다중 사용자 HTTP 모드 (PyPI 3.7.6 서버, HTTP 전용 테스트 override):** 프로젝트
    2개에 각각 관리자가 아닌 `member` 사용자와 Application Credential을 두었습니다.
    서버의 관리자 `OS_*` 변수가 설정된 상태에서도 없거나 틀리거나 짝이 맞지 않는
    자격 증명은 401을 반환했습니다(fallback 없음). OAuth discovery 경로와
    `/register`는 404를 반환했습니다. 각 사용자는 자기 프로젝트의 서버와 네트워크만
    보았고, 다른 프로젝트의 서버를 찾거나 중지하지 못했으며, 자기 서버는 중지하고
    시작했습니다. 두 사용자의 동시 요청 20개도 각자의 신원을 유지했습니다. 공유
    Bearer 인증에서는 토큰이 없거나 틀리면 401을 반환했습니다. 삭제한 자격 증명은
    다음 요청에서 거부되었고 다른 사용자는 계속 동작했습니다. 서버 로그에는 자격
    증명 secret이 나타나지 않았고 `INSECURE TEST MODE` 경고가 기록되었습니다(점검
    28/28개).
  - **Docker:** 게시된 이미지 `call518/mcp-server-openstack-ops:1.0.5`(`uv.lock`과
    같은 fastmcp 4.1.6, mcp 2.3.0, openstacksdk 4.22.0)에 `docker-compose.yml`처럼
    3.7.6 소스를 마운트했습니다. 다음 기록의 live 스크립트로 읽기 전용은 호출
    78/78개, 변경 도구를 켜면 호출 256/256개와 최종 상태 점검 61/61개였습니다. 테스트
    네트워크의 프록시가 Rocky Linux 미러를 막아 `Dockerfile.MCP-Server`는 다시
    빌드하지 못했습니다.

  이 점검은 Octavia, Aodh, Neutron QoS, port forwarding, 데이터가 있는 Gnocchi, 두
  번째 컴퓨트 호스트가 필요한 경로에 대해서는 partial이며, 위의 105개 도구 요약을
  갱신하지 않습니다.
- **로컬 단위 테스트 (2026-11-10, Gnocchi 오류 및 live 스크립트 수정을 넣은
  `f528b03` 기반 작업 트리):** fastmcp 4.1.6과 openstacksdk 4.1.0, 4.9.0, 4.22.0에서
  479/479 (100%)이며, 실패나 건너뛴 테스트는 없습니다. 새 Gnocchi 회귀 테스트 3개는
  이전 코드에서 실패합니다.
- **로컬 단위 테스트 (2026-11-10, `prompt_template.md`의 깨진 제목 2곳을 고친
  `f528b03` 기반 작업 트리):** fastmcp
  4.1.6과 openstacksdk 4.1.0, 4.9.0, 4.22.0에서 `python -m pytest -q tests`로 실행해
  476/476 (100%)이며, 실패나 건너뛴 테스트는 없습니다. 이 테스트에는 `set_instance`
  생성의 루트 디스크 회귀 테스트(로컬 디스크, 이미지로 만드는 새 볼륨, 부팅 가능한 기존
  볼륨, 거부되는 옵션 조합), 인스턴스 `boot_source` 회귀 테스트,
  `services.core.get_service_status`의 identity 엔드포인트 fallback 회귀 테스트, MCP
  action 설명과 고급 파라미터 전달 회귀 테스트, 안전하지 않은 HTTP opt-in 회귀 테스트,
  Gnocchi 프로젝트 범위와 집계 입력 회귀 테스트, Claude Desktop 번들 manifest와 릴리스
  자산 점검, 실제 openstacksdk 리소스 객체로 만든 회귀 테스트, 모든
  `conn.<service>.<method>()` 호출과 키워드가 설치된 openstacksdk에 있는지 확인하는 정적
  검사가 포함됩니다. 이 테스트가 live 서비스 검증을 대신하지는 않습니다.
- **보안 그룹 규칙 로컬 테스트 (2026-11-11, `e522451` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0에서
  `python -m pytest -q tests`로 실행해 492/492 (100%)이며, 실패나 건너뛴 테스트는
  없습니다. 새 보안 그룹 규칙 회귀 테스트 16건은 정확한 create/delete SDK 호출, 단일
  포트 정규화, 명시적인 CIDR 또는 프로젝트 소유 원격 그룹 선택, 프로토콜, 포트 범위와
  IPv4/IPv6 검증, 다른 프로젝트의 그룹이나 다른 보안 그룹에 속한 규칙의 거부를
  다룹니다. 기존 등록 테스트에서도 새 도구의 읽기 전용 쓰기 차단을 확인합니다. 실제
  OpenStack 규칙은 생성하거나 삭제하지 않았으므로 `set_security_group_rules`는 **Live
  unverified**로 유지합니다.
- **로컬 통합 테스트 (2026-11-11, PR #85를 `c8d4f51`에 커밋 없이 병합하고 live
  harness 통합 수정을 포함한 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk
  4.22.0에서 `python -m pytest -q tests`로 실행해 497/497 (100%)이며, 실패나 건너뛴
  테스트는 없습니다. 새 harness 회귀 테스트 2건은 Gnocchi, Aodh, Heat, Cinder와
  Cinder Backup의 선택형 서비스 routing을 검증합니다. harness는 이제 111번째 도구인
  `set_security_group_rules`를 호출하고 제한 CIDR 규칙의 생성과 삭제를 확인하지만, 이번
  통합에서는 해당 harness 경로를 실제 클라우드에서 실행하지 않았으므로 기존 live
  상태는 바뀌지 않습니다.
- **Octavia targeted read check (2026-11-12, partial, `05dfd12` 기반의 커밋되지 않은
  작업 트리):** Octavia GET 응답은 풀과 헬스 모니터의 관계를 `listeners`,
  `loadbalancers`, `healthmonitor_id`, `pools`로만 보고하며, 생성 전용인
  `listener_id`와 `pool_id`는 `None`이었습니다. 또한 Octavia는
  `GET /v2.0/lbaas/pools?listener_id=...`를 400으로 거부했고, 이 때문에
  `get_load_balancer_details`가 실패했습니다. 수정 후 실행 중인 `mcp-server`
  컨테이너(소스 마운트, openstacksdk Octavia proxy)에서 서비스 함수를 호출했습니다.
  대상은 리스너 1개, 멤버 2개인 풀 1개, TCP 헬스 모니터 1개로 구성된 HTTP
  로드밸런서 1개입니다. `get_load_balancer_details`, `get_load_balancer_pools`
  (전체 및 리스너별), `set_load_balancer_pool` (show),
  `get_load_balancer_health_monitors` (전체 및 풀별),
  `set_load_balancer_health_monitor` (show)가 모두 기대한 관계 정보를
  반환했습니다(읽기 호출 7/7). 호출은 MCP 전송 계층이 아닌 서비스 계층을 거쳤습니다.
  `mcp-server` 컨테이너를 재시작한 뒤에는
  `get_load_balancer_details`도 같은 로드밸런서에 대해 OpenWebUI와 MCP 서버를 거쳐
  성공했습니다. 리소스를 생성하거나 변경하지
  않았습니다. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **로컬 로드밸런서 관계 필드 테스트 (2026-11-12, 같은 작업 트리):** fastmcp 4.1.6과
  고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 500/500 (100%)이며,
  실패나 건너뛴 테스트는 없습니다. 새 회귀 테스트 2건은 풀과 헬스 모니터를 Octavia
  GET 응답 형태로 구성하고, 기존 테스트는 풀 목록 조회에 `listener_id` 필터를 보내지
  않는지 확인합니다. 새 회귀 테스트 2건은 이전 코드에서 실패했습니다.
- **cross-project 조회 targeted check (2026-11-13 UTC, partial, `3882adc` 기반의 커밋되지
  않은 작업 트리):** issue #86의 `all_projects` 파라미터를 Kolla-Ansible 단일 노드
  OpenStack Epoxy 클라우드(compute microversion 최대 2.100)에서 openstacksdk 4.22.0,
  fastmcp 4.1.6으로 실행했습니다. 테스트 프로젝트에는 `member` 사용자 1명과 서버,
  1 GB 볼륨, 스냅샷이 있었고, 관리자 프로젝트에는 서버 2대와 볼륨 2개, `service`
  프로젝트에는 Octavia amphora 1대가 있었습니다. `get_instance_details`,
  `search_instances`, `get_instances_by_status`, `get_volume_list`,
  `get_volume_snapshots`, `get_project_details` 6개 도구를 고정 자격 증명 모드(프로세스
  안에서 도구 함수 호출, 관리자와 `member`, 스위치 on/off, 36회)와 다중 사용자
  모드(HTTP 전용 테스트 설정을 켠 로컬 Streamable HTTP 서버, 사용자별 Application
  Credential, 14회)에서 호출했습니다. 50회 호출 모두 기대한 결과를 반환했습니다.
  스위치가 꺼져 있으면 모든 `all_projects=true` 호출이 "Cross-project reads are
  disabled" 오류를 반환했습니다. 스위치를 켜면 관리자는 세 프로젝트의 서버, 두
  프로젝트의 볼륨, 다른 프로젝트의 스냅샷, 프로젝트 3개를 각 항목의 프로젝트 이름과
  함께 나열했습니다. `member`의 요청은 Nova와 Keystone이 거부(HTTP 403)했고 도구는 정책
  거부 오류를 반환했습니다. Cinder는 거부하지 않고 `member` 자신의 볼륨과 스냅샷만
  반환했으며, 이 결과에는 `scope.warning`이 붙었습니다. `all_projects`가 없는 호출은
  계속 현재 프로젝트만 다뤘습니다. 다중 사용자 서버 로그에는 자격 증명 secret이
  나타나지 않았습니다. 다루지 않은 범위: 방식 B(전용 Role + policy 재정의), 제한된
  Application Credential(방식 C), 이 클라우드의 정책 규칙 이름과 기본값. 테스트
  프로젝트, 사용자, Application Credential, 리소스는 추가 점검을 위해 남겨 두었습니다.
  이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **로컬 cross-project 조회 테스트 (2026-11-13, 같은 작업 트리):** fastmcp 4.1.6과
  고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 523/523 (100%)이며,
  실패나 건너뛴 테스트는 없습니다. 새 테스트 23건은 스위치가 꺼져 있을 때(OpenStack에
  연결하지 않음), 정책 거부의 오류 처리, 좁혀진 결과의 경고, 프로젝트 이름을 못 얻을
  때 ID로 대체, 다른 프로젝트 서버의 부트 볼륨 이미지 확인, 프로젝트 요약, 목록과 이름
  조회의 현재 프로젝트 기본 동작을 다룹니다.
- **로컬 server instructions 테스트 (2026-11-13, `86ac7f6` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해
  526/526 (100%)이며, 실패나 건너뛴 테스트는 없습니다. 이제 서버는
  `server_instructions.md`를 MCP server instructions로 보내고, `prompt_template_*`
  prompt 3개는 더 이상 등록하지 않습니다. 새 테스트 3건은 instructions가 4,096자
  이하인지, 그리고 기존(`initialize`) 프로토콜 모드와 현재(`server/discover`) 프로토콜
  모드의 in-process FastMCP 클라이언트가 instructions와 빈 prompt 목록을 받는지
  확인합니다. Claude Code, Claude Desktop, Open WebUI가 instructions를 모델에
  보여 주는지는 live로 확인하지 않았습니다.
- **cross-project 정책·방식 C targeted check (2026-11-13 UTC, partial, 소스 `cb2ae87`,
  코드 변경 없음):** 같은 Kolla-Ansible 클라우드의 컨트롤러에서
  `oslopolicy-policy-generator`로 Nova, Cinder, Keystone의 기본 정책을 읽었고, 정책
  override는 없었습니다. 규칙은 [cross-project 조회 가이드](cross-project-guide.ko.md#참고-정책-규칙과-위임-가능-여부)에
  정리했습니다. 이어서 관리자의 Application Credential 두 개를 로컬 다중 사용자
  Streamable HTTP 서버(HTTP 전용 테스트 override, `ALLOW_CROSS_PROJECT_READ=true`,
  `ALLOW_MODIFY_OPERATIONS=true`)로 사용했습니다.
  - Role을 `reader`로 제한: `all_projects=true`로 호출한 `get_instance_details`,
    `search_instances`, `get_instances_by_status`, `get_project_details`는 정책 거부
    오류를 반환했고, `get_volume_list`와 `get_volume_snapshots`는 `scope.warning`과
    함께 현재 프로젝트만 반환했습니다. 프로젝트 범위의 `get_instance_details` 호출은
    성공했습니다. `set_volume` 생성 시험도 성공했는데, Cinder 2025.1의
    `enforce_new_defaults` 기본값이 `false`이기 때문입니다. 시험 볼륨은 삭제했습니다.
  - `admin` Role에 compute, identity, image, network, `volume`의 `GET`만 허용하는
    access rules: 인스턴스 도구 3개와 `get_project_details`는 세 프로젝트를
    조회했고, `set_keypair` 생성 시험은 HTTP 401로 거부되어 키페어가 만들어지지
    않았습니다. Cinder는 조회를 포함한 모든 요청을 HTTP 401로 거부했습니다.
    Kolla-Ansible이 Cinder의 `[keystone_authtoken] service_type`을 카탈로그에 없는
    `volume`으로 설정하기 때문입니다. 규칙 서비스를 `block-storage`로 만든 첫
    credential도 같은 이유로 실패해 교체했습니다.

  다루지 않은 것: 방식 B, 그리고 `service_type`을 바꾼 뒤의 Cinder 방식 C. 두
  credential은 추가 점검을 위해 남겨 두었습니다. 이 partial check는 위의 105개 도구
  요약을 갱신하지 않습니다.
- **다른 프로젝트 상세 targeted check (2026-11-13 UTC, partial, `babe32b` 기반의 커밋되지
  않은 작업 트리):** 이제 `all_projects=true`와 한 프로젝트의 이름으로 호출한
  `get_project_details`는 그 프로젝트의 상세를 반환합니다. 같은 클라우드에서 고정
  자격 증명 모드로 도구 함수를 프로세스 안에서 호출했습니다. 관리자로 본 테스트
  프로젝트와 `service` 프로젝트의 상세(인스턴스, vCPU, RAM, 볼륨, 크기, 스냅샷,
  네트워크, 포트, 라우터, floating IP)는 openstacksdk로 직접 읽은 수와 일치했고,
  관리자 자신의 프로젝트는 `all_projects` 없는 호출 결과와 일치했습니다. `member`로는
  모든 `all_projects` 호출이 Keystone 정책 거부 실패를 반환했고, `all_projects` 없는
  호출은 member의 프로젝트를 반환했습니다. 9건 모두 기대한 결과였습니다. 다루지 않은
  것: 프로젝트 목록은 볼 수 있지만 Nova나 Cinder를 여러 프로젝트에 걸쳐 읽을 수 없는
  자격 증명. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **로컬 다른 프로젝트 상세 테스트 (2026-11-13, 같은 작업 트리):** fastmcp 4.1.6과
  고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 532/532 (100%)이며,
  실패나 건너뛴 테스트는 없습니다. 새 테스트 1건은 현재 프로젝트 상세를
  `all_projects` 없이 호출하는지 고정하며 변경 전에도 통과했습니다. 추가 5건은 다른
  프로젝트 상세의 이름·ID 조회, 모호한 이름, Nova 정책 거부, Cinder의 좁혀진 결과를
  다룹니다. server instructions가 바뀌었고 4,096자 이내입니다.
- **Neutron cross-project 조회 targeted check (2026-11-13 UTC, partial, `83b5d9a` 기반의
  커밋되지 않은 작업 트리):** `get_network_details`, `get_routers`,
  `get_security_groups`, `get_floating_ips`에 `all_projects`를 추가했습니다. 같은
  클라우드에서 고정 자격 증명 모드로 관리자와 `member`로 도구 함수를 프로세스 안에서
  호출했습니다. `all_projects` 없이 호출한 결과는 두 사용자 모두 변경된 코드와
  `83b5d9a`가 같았습니다(각 8건. Neutron이 보안 그룹 규칙의 순서를 유지하지 않아
  규칙은 ID로 비교). 스위치가 꺼져 있으면 모든 `all_projects=true` 호출이
  "Cross-project reads are disabled" 오류를 반환했습니다. 켜져 있을 때 관리자는
  `service` 프로젝트의 Octavia 그룹을 포함해 세 프로젝트의 네트워크와 보안 그룹을 경고
  없이 나열했습니다. 라우터와 floating IP는 처음에 관리자 프로젝트 것만 있어
  `scope.warning`이 붙었고, 테스트 프로젝트에 라우터 1개와 floating IP 1개를 추가한
  뒤에는 두 목록 모두 경고 없이 두 프로젝트를 보여 주었습니다. `member`는 자기
  리소스와, 네트워크의 경우 다른 프로젝트의 공유 외부 네트워크를 받았고, 모든 결과에
  `scope.warning`이 붙었으며, 프로젝트 목록을 볼 수 없어 행에는 프로젝트 ID가
  표시되었습니다. 변경된 코드로 호출한 32건 모두 기대한 결과였습니다. 테스트 라우터와
  floating IP는 추가 점검을 위해 남겨 두었습니다. 이 partial check는 위의 105개 도구
  요약을 갱신하지 않습니다.
- **로컬 Neutron cross-project 조회 테스트 (2026-11-13, 같은 작업 트리):** fastmcp
  4.1.6과 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 550/550
  (100%)이며, 실패나 건너뛴 테스트는 없습니다. 새 테스트 4건은 `all_projects` 없는
  호출과 결과를 고정하며 변경 전에도 통과했습니다. 추가 14건은 비활성 스위치, 다른
  프로젝트의 행과 이름, 소유자를 알 수 없는 항목, 경고의 공유 리소스 규칙, 도구 응답을
  다룹니다. 기존 테스트가 네트워크 도구의 서비스 기본 호출이 바뀐 것을 잡아냈고, 이를
  원래대로 되돌렸습니다.
- **백업, 볼륨 그룹, 서버 그룹 cross-project 조회 targeted check (2026-11-14 UTC, partial,
  `e9cd4ac` 기반의 커밋되지 않은 작업 트리):** `get_volume_backups`,
  `get_volume_groups`, `get_server_groups`에 `all_projects`를 추가했습니다.
  `member` 사용자가 테스트 프로젝트에 서버 그룹, 자기 볼륨의 백업, generic 볼륨 그룹을
  만들었습니다. Cinder가 내장 `default_cgsnapshot_type`을 consistency group
  마이그레이션 전용으로 예약해 두어, 관리자가 이를 위한 공개 group type을
  만들었습니다. 고정 자격 증명 모드로 도구 함수를 프로세스 안에서 호출했습니다.
  `all_projects` 없이 호출한 결과는 두 사용자 모두 변경된 코드와 `e9cd4ac`가
  같았습니다(각 3건). 스위치가 꺼져 있으면 모든 `all_projects=true` 호출이
  "Cross-project reads are disabled" 오류를 반환했습니다. 켜져 있을 때 관리자는 테스트
  프로젝트의 백업, 그룹, 서버 그룹을 프로젝트 이름과 함께 경고 없이 나열했습니다. 첫
  실행에서 Cinder가 그룹의 `project_id`를 microversion 3.58부터만 반환하고, 백업과
  그룹의 소유자를 관리자에게만 보여 준다는 것을 확인했습니다
  (`backup:backup_project_attribute`와 `group:group_project_attribute`가
  `rule:admin_api`). 이제 그룹 소유자는 3.58로 읽고, 소유자가 하나도 보이지 않는
  결과에는 별도의 경고가 붙습니다. `member`의 경우 백업과 그룹 목록은 소유자 없이 그
  경고와 함께 자기 항목을 반환했고, 서버 그룹 목록은 좁혀진 결과 경고와 함께 자기
  그룹을 반환했습니다. 최종 코드로 호출한 18건 모두 기대한 결과였습니다. 테스트
  리소스와 group type은 추가 점검을 위해 남겨 두었습니다. 이 partial check는 위의 105개
  도구 요약을 갱신하지 않습니다.
- **로컬 백업, 볼륨 그룹, 서버 그룹 테스트 (2026-11-14, 같은 작업 트리):** fastmcp
  4.1.6과 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 565/565
  (100%)이며, 실패나 건너뛴 테스트는 없습니다. 새 테스트 3건은 `all_projects` 없는
  호출과 결과를 고정하며 변경 전에도 통과했습니다. 추가 12건은 비활성 스위치, 다른
  프로젝트의 행, 정책 거부, 좁혀진 결과와 소유자가 숨겨진 경우의 경고, microversion
  3.58로 읽는 그룹 소유자를 다룹니다.
- **이미지, Heat, 로드밸런서 cross-project 조회 targeted check (2026-11-14 UTC, partial,
  `cc45211` 기반의 커밋되지 않은 작업 트리):** `get_image_detail_list`,
  `get_heat_stacks`, `get_load_balancer_list`에 `all_projects`를 추가했습니다. 먼저
  컨트롤러에서 Glance, Heat, Octavia의 기본 목록 정책을 읽었습니다. Glance는 다른
  프로젝트의 private 이미지를 관리자에게만 보여 주고, Heat의 `stacks:global_index`는
  `rule:deny_everybody`이며, Octavia의 `loadbalancer:get_all-global`은 `role:admin`이
  필요합니다. `member` 사용자가 테스트 프로젝트에 private 이미지, Heat 스택,
  로드밸런서를 만들었습니다. 로드밸런서는 Octavia worker가 관리망으로 새 amphora에
  접속하지 못해 `ERROR`로 끝났지만, 이 점검에는 목록에 나오는 것으로 충분했습니다.
  고정 자격 증명 모드로 도구 함수를 프로세스 안에서 호출했습니다. `all_projects` 없이
  호출한 결과는 두 사용자 모두 변경된 코드와 `cc45211`이 같았습니다(각 3건. 매번
  바뀌는 시간 필드는 제외). 스위치가 꺼져 있으면 모든 `all_projects=true` 호출이
  "Cross-project reads are disabled" 오류를 반환했습니다. 켜져 있을 때 관리자는 세
  프로젝트의 이미지와 두 프로젝트의 로드밸런서를 경고 없이 나열했습니다. `member`는
  자기 이미지와 public 이미지, 그리고 자기 로드밸런서만 받았고 각각
  `scope.warning`이 붙었습니다. 두 사용자 모두 Heat에서 정책 거부 오류를 받았습니다.
  첫 실행에서는 대신 빈 스택 목록이 나왔습니다. SDK proxy는 `raise_exc=True`를
  넘기지 않으면 직접 보낸 요청의 오류 응답을 그대로 반환하고, keystoneauth의
  `Forbidden`은 거부로 인식되지 않았기 때문입니다. 둘 다 고쳤고 볼륨 그룹 소유자 요청에도
  적용했습니다. 최종 코드로 호출한 18건 모두 기대한 결과였습니다. 실패한
  로드밸런서와 그 amphora를 포함한 테스트 리소스는 그대로 두었습니다. 이 partial check는
  위의 105개 도구 요약을 갱신하지 않습니다.
- **로컬 이미지, Heat, 로드밸런서 테스트 (2026-11-14, 같은 작업 트리):** fastmcp
  4.1.6과 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해 576/576
  (100%)이며, 실패나 건너뛴 테스트는 없습니다. 새 테스트 3건은 `all_projects` 없는
  호출과 결과를 고정하며 변경 전에도 통과했습니다. 추가 8건은 비활성 스위치, 다른
  프로젝트의 행, 범위 판단에서의 public 이미지, Heat의 `global_tenant` 요청과
  keystoneauth `Forbidden`을 통한 거부, 페이지 전체 기준의 로드밸런서 scope, 좁혀진
  결과의 경고를 다룹니다.
- **정책 override를 적용한 방식 B·C targeted check (2026-11-14 UTC, partial, 소스
  `4dfd71f`, 코드 변경 없음):** Kolla-Ansible로 테스트 클라우드를 바꿨습니다. 새
  `cross_project_reader` Role을 추가하는 Nova(`servers:*:get_all_tenants`),
  Keystone(`identity:list_projects`), Heat(`stacks:global_index`) 정책 override와,
  Cinder의 `[keystone_authtoken] service_type`을 `block-storage`로 바꾸는 설정을 넣고
  `kolla-ansible reconfigure -t nova,keystone,heat,cinder`를 실행했습니다(실패 task
  없음). `member` 사용자에게 테스트 프로젝트에서 이 Role을 부여했습니다. 관리자 소유의
  서버 그룹과 Heat 스택을 추가한 뒤, 고정 자격 증명 모드로 `all_projects=true`를 넣어
  도구 함수를 프로세스 안에서 호출했습니다. Role을 받은 `member`는 세 프로젝트의 서버,
  모든 프로젝트, 두 프로젝트의 Heat 스택을 경고 없이 나열했습니다. 서버 그룹, 볼륨,
  네트워크, 이미지, 로드밸런서는 member가 볼 수 있는 범위로 좁혀진 채
  `scope.warning`이 붙었습니다. Nova는 `os-server-groups:index:all_projects` 규칙보다
  먼저 코드에서 `context_is_admin`을 검사하므로 이를 위해 넣은 override는 효과가 없었고,
  두 번째 `kolla-ansible reconfigure -t nova`로 제거했습니다. 관리자의 결과는
  일치했습니다. 이어서 `admin` Role과 `GET` 전용 access rules(볼륨 규칙의 서비스는
  `block-storage`)를 가진 새 Application Credential로 로컬 다중 사용자 Streamable HTTP
  서버에서 방식 C를 다시 확인했습니다. 1단계 도구 6개 모두 여러 프로젝트를
  조회했고(두 프로젝트의 볼륨과 다른 프로젝트의 스냅샷 포함), `set_volume`과
  `set_keypair` 생성 시험은 HTTP 401로 거부되어 아무것도 만들지 않았습니다. 모든 호출이
  기대한 결과였습니다(방식 B: 사용자마다 도구 8개, 리소스 추가 뒤 3개 재호출. 방식 C:
  조회 7건과 시험 2건). override, Role, 테스트 리소스는 그대로 두었습니다. 이 partial
  check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **`mcp-remote`를 통한 Claude Desktop 다중 사용자 targeted check (2026-11-14 UTC, partial,
  소스 `6f9157f`, 코드 변경 없음):** Docker Compose `mcp-server`를
  `MCP_MULTI_USER=true`, HTTP 전용 테스트 override, `ALLOW_CROSS_PROJECT_READ=true`로,
  Bearer 인증 없이 실행했습니다. Windows의 Claude Desktop이
  `claude_desktop_config.json`에서 `mcp-remote@0.15.2`를 시작하고, 테스트 `member`
  사용자의 새 Application Credential(Role `member`, `cross_project_reader`)을 `env` 값을
  통해 `X-OpenStack-Application-Credential-*` 헤더 두 개로 보냈습니다. 자기 프로젝트의
  VM을 묻자 Claude는 테스트 프로젝트의 서버만 나열했습니다. 모든 프로젝트의 VM을 묻자
  세 프로젝트의 서버를 나열했고, 모든 프로젝트의 볼륨을 묻자 member의 볼륨만 나열하며
  좁혀진 결과 경고를 전했습니다. 서버 로그에는 실패 없는 도구 호출 4건이 기록됐고,
  credential ID와 secret은 없었습니다. secret의 첫 글자를 바꾸자 Claude Desktop의 도구
  호출이 인증 오류로 실패했습니다. 마지막 글자만 바꿨을 때는 호출이 성공했습니다.
  Keystone을 직접 확인해 보니 73번째 글자부터는 어떻게 바꿔도 통과했고, 71번째와
  72번째 글자를 바꾸면 거부되었습니다. Keystone의 기본 `password_hash_algorithm`이
  bcrypt이고, bcrypt가 86글자 secret의 앞 72바이트만 쓰기 때문입니다. 이는 Keystone의
  동작이며, 서버는 secret을 바꾸지 않고 그대로 전달합니다. 다루지 않은 것: secret 헤더가
  빠진 경우, credential 헤더와 Bearer 인증의 동시 사용, HTTPS. 이 partial check는 위의 105개 도구 요약을 갱신하지
  않습니다.
- **로컬 Heat 스택 입력 테스트 (2026-11-15, `3dcc6b2` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해
  582/582 (100%)이며, 실패나 건너뛴 테스트는 없습니다. 새로 추가하거나 바꾼 7건은
  `set_heat_stack`의 `files`, `environment`, `timeout_mins` 입력이 SDK 요청 본문에
  들어가는지(이전의 `timeout` 키워드는 SDK가 버렸음), 빈 tags를 요청에서 빼는지,
  `existing=true`인 `update`가 넘긴 필드만 `PATCH`로 보내는지, 기본 `update`가
  files와 함께 `PUT`으로 가는지, `validate`가 템플릿·files·environment를
  `/validate`에 보내는지, 잘못된 `files`를 거부하는지, `get_heat_stack_details`가
  `nested_depth`를 넘기는지를 다룹니다. 이 코드로 live 스택을 생성·수정·검증하지
  않았으므로 이 경로는 **Live unverified**로 남습니다.
- **Heat 오토스케일링 targeted check (2026-11-15, partial, 릴리스 3.9.1, 소스
  `4125321`):** 단일 노드 Kolla 테스트 클라우드(QEMU TCG)에서 MCP 클라이언트가
  Octavia 로드밸런서와 `OS::Heat::AutoScalingGroup`(최소 2, 최대 4)을 만들었습니다.
  멤버(서버와 pool member)는 `OS::Heat::Stack` 없이 `files`로 넘긴 중첩 템플릿으로
  만들었고, Aodh CPU 알람(5분 단위, 평가 4회, cooldown 1200초)을 붙였습니다. 같은
  릴리스로 한 앞선 시도에서 `set_heat_stack`의 `validate`가 `files`에 중첩 멤버
  템플릿을 넣은 템플릿을 통과시켰습니다. 스택은 멤버 2대로 배포되었습니다.
  `stress-ng`로 두 멤버의 CPU를 100%로 유지하자 알람이 약 20~30분 간격으로 3번째와
  4번째 멤버를 추가했고, 사용자가 4대 모두 ONLINE이며 floating IP가 각 멤버에서
  돌아가며 응답하는 것을 확인했습니다. `stress-ng`를 멈춘 뒤 멤버가 1대씩 줄어 2대가
  되었습니다. 그 뒤 스택 상태는 complete였고, `timeout_mins`는 90으로 조회되었으며, pool에는
  남은 멤버 2개만 ONLINE으로 있었습니다. 이전에 멤버가 `OS::Heat::Stack` 리소스였을 때는 확장이 HTTP 403(trust
  재위임)으로 실패했습니다. 결과는 사용자가 관찰한 것이며 저장된 명령 출력은 없습니다.
  확인하지 않은 것: 스택 이벤트의 실패 여부, `environment`, `existing=true`인 `update`, `nested_depth`. 이 경로들은 **Live
  unverified**로 남습니다. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **로컬 Barbican과 TLS 리스너·pool 테스트 (2026-11-15, `e161831` 기반의 커밋되지
  않은 작업 트리):** fastmcp 4.1.6, 고정된 openstacksdk 4.22.0, cryptography 50.0.0에서
  `uv run --frozen pytest -q`로 실행해 608/608 (100%)이며, 실패나 건너뛴 테스트는
  없습니다. `tests/test_key_manager.py`의 새 테스트 26건은 autospec한 openstacksdk
  key-manager와 Octavia proxy로 Barbican 도구 10개, 리스너 TLS 파라미터, pool의 backend
  re-encryption 파라미터를 검사합니다. 시크릿
  목록은 페이지를 넘기며 payload 필드를 버립니다. 이름, ID, href로 시크릿을 찾을 때
  메타데이터 API를 쓰고, payload를 내려받는 SDK의 `get_secret`/`find_secret`은
  호출하지 않습니다. 모호한 이름은 거부합니다. 자체 서명 시크릿은 요청한 IP와 DNS
  SAN을 가진, 읽을 수 있는 PKCS#12 번들이며, 결과에는 개인키와 payload가 없습니다.
  `set_secret`은 payload 성격의 액션을 거부하고 payload 파라미터가 없습니다.
  컨테이너는 시크릿 이름을 변환합니다. 비대칭 주문은 RSA 2048 기본값을 쓰고
  `container_ref`를 유지합니다. ACL `add_users`는 사용자를 병합하고 `set`은 사용자와
  프로젝트 접근을 교체합니다. `key-manager` endpoint가 없으면 사용 불가로 보고합니다.
  `default_tls_container_ref` 없는 `TERMINATED_HTTPS`는 Octavia 호출 전에 거부합니다.
  create와 set에서 시크릿 이름과 certificate 컨테이너 이름을 href로 변환합니다.
  인증서 오류에는 사전 조건 안내가 붙고, 리스너 결과에 TLS 참조가 표시됩니다. pool은
  `tls_enabled`, CA, TLS 버전을 SDK로 보내며 CA 이름을 href로 변환합니다.
  `tls_container_ref`(mTLS)가 있으면 SDK 대신 Octavia API로 `POST /lbaas/pools` 또는
  `PUT /lbaas/pools/{id}`를 보내고, PUT에는 변경 가능한 필드만 넣습니다. `show`는
  Octavia 응답에서 `tls_container_ref`를 읽고, 목록에는 TLS 필드가 표시됩니다. 도구는
  잘못된 `tls_enabled` 값을 거부하고 쉼표 목록을 나눕니다. 도구 등록 테스트는 이제
  조회 도구 61개를 기대하고, 새 `set_*` 도구 4개의 런타임 쓰기 차단을 확인합니다.
  라이브 클라우드에는 연결하지 못했으므로(랩 호스트 응답 없음) 모든 Barbican 경로,
  TLS 리스너와 pool 파라미터, non-terminated HTTPS 구성은 **Live unverified**로 남습니다.
- **로컬 점검 수정 테스트 (2026-11-16, `e161831` 기반의 커밋되지 않은 작업 트리):**
  fastmcp 4.1.6, 고정된 openstacksdk 4.22.0, cryptography 50.0.0에서
  `uv run --frozen pytest -q`로 실행해 611/611 (100%)이며, 실패나 건너뛴 테스트는
  없습니다. 새로 추가하거나 바꾼 테스트는 리스너 결과에 `provisioning_status`와
  `operating_status`가 포함되는지, `set_load_balancer`의 `status`가 Octavia 상태
  트리를 읽는지(그 호출이 실패하면 실패를 반환하는지), `get_quota`가 각 서버에 포함된
  flavor에서 컴퓨트 사용량을 합산하고 flavor 크기를 알 수 없으면 0 대신
  `unsized_instances`와 함께 null을 보고하는지를 검사합니다. 설명과 메시지 수정
  (구현되지 않은 액션을 적어 둔 Octavia 도구 4개, 리스너의 지원 액션 메시지,
  `set_server_dump`)에는 전용 테스트가 없습니다.
- **로컬 비동기 결과 메시지 테스트 (2026-11-16, `9ffc449` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6, 고정된 openstacksdk 4.22.0에서 `uv run pytest -q`로 실행해
  626/626 (100%)이며, 실패나 건너뛴 테스트는 없습니다. OpenStack이 접수만 한 쓰기
  작업의 결과가 더 이상 완료를 주장하지 않습니다. 로드밸런서, 리스너, 풀, 멤버, 헬스
  모니터, L7 정책과 규칙의 Octavia 생성, 수정, 삭제 결과는 "successfully" 대신
  "accepted"라고 표시하고, 생성과 수정 결과에는 "check provisioning_status before
  use"를 덧붙입니다. 로드밸런서 `set`, L7 정책 생성, L7 규칙 생성 결과에는 이제
  `provisioning_status`가 포함됩니다. Cinder 볼륨 생성, 삭제, 확장, 연결, 분리,
  스냅샷 생성과 삭제, 스냅샷에서 볼륨 생성은 "accepted"로 표시합니다. Nova start,
  stop, pause, unpause, suspend, resume, delete, shelve, unshelve, rescue,
  unrescue, resize confirm과 revert, migration confirm, revert, abort,
  force-complete는 "initiated"로 표시합니다. 새 테스트 15개가 Octavia 쓰기 경로 4개,
  인스턴스 액션 13개, 볼륨 생성을 검사합니다. 이 변경에 대한 라이브 점검은 실행하지
  않았습니다.
- **Barbican, TLS 리스너, 상태, 쿼터 targeted check (2026-11-15, 2026-11-16, partial,
  `e161831` 기반의 커밋되지 않은 작업 트리):** 단일 노드 Kolla 테스트 클라우드에서
  Docker Compose 스택을 단일 계정 모드와 관리자 계정으로 실행했습니다. OpenWebUI를
  통해 `set_secret`(`create_self_signed_tls`)이 IP SAN 2개를 가진 시크릿을 만들었고,
  결과에는 href, 공개 인증서, fingerprint, 만료 시각만 있고 키나 payload는
  없었습니다. 이어서 `set_load_balancer_listener`가 시크릿을 이름으로, 기존 HTTP
  pool을 지정해 443 포트 `TERMINATED_HTTPS` 리스너를 만들었습니다. MCP 컨테이너
  안에서 openstacksdk로 읽은 결과, 이 리스너와 기존 HTTP 리스너는 ACTIVE/ONLINE이고
  pool을 공유하며, pool의 멤버 2개는 ONLINE이었습니다. 그 실행에서는 리스너 결과에
  상태 필드가 없어 모델이 완료를 확인하지 못했습니다. 수정 후 컨테이너에서 호출한
  `set_load_balancer` `status`는 같은 상태를 트리로 반환했습니다. `get_quota`는
  `m1.small` 서버 2대에 대해 vCPU 2, 4096 MB를 보고했습니다(수정 전에는 0과 0).
  2026-11-15 늦게 사용자가 같은 요청을 Claude 클라이언트로 실행해, 같은 방식으로 새
  시크릿(인증서 유효 시작 16:09:37 UTC, 생성 시각보다 5분 앞)과 리스너를 만들었습니다.
  멤버 VM에서 floating IP와 VIP에 보낸 `curl -vk`는 그 자체 서명 인증서(CN과 issuer
  192.168.35.169)로 TLSv1.3 핸드셰이크(`TLS_AES_256_GCM_SHA384`, h2 협상)를 마쳤고,
  각각 HTTP 멤버 2대 중 서로 다른 멤버에서 HTTP 200을 받았습니다. 출력은 사용자가
  공유했습니다. 클라이언트의 리스너 상태 반복 조회 결과는 공유되지 않았습니다.
  확인하지 않은 것: 관리자가 아닌 계정의 Barbican 정책,
  `sni_container_refs`, 나머지 Barbican 도구, pool의 backend re-encryption,
  MCP 클라이언트가 읽은 리스너 상태 필드. 이 partial check는 위의 105개 도구 요약을 갱신하지
  않습니다.
- **무시되던 파라미터 수정 로컬 테스트 (2026-11-17, `568b098` 기반의 커밋되지 않은
  작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 639/639 (100%)였고, 실패나 건너뛴 테스트는 없었습니다. 새 테스트 13개:
  `set_subnets` 생성은 지정하지 않은 `gateway_ip`를 보내지 않고, 명시한 값과
  `description`은 전달합니다. `set_network_ports` 생성은 지정하지 않은
  `security_groups`를 보내지 않고, 명시한 그룹과 `description`은 전달합니다.
  `set_volume`은 구현되지 않은 파라미터 7개 각각을, `set_project`는 `parent`와
  `tags`를 백엔드 호출 없이 거부합니다. openstacksdk 4.22.0 오프라인 직렬화 확인 결과,
  이전 호출은 `"gateway_ip": null`과 `"security_groups": []`를 보냈습니다. live 점검은
  실행하지 않았으므로 서브넷과 port 생성 경로는 **Live unverified**입니다.
  `set_network_agents`의 enable/disable 경로도 **Live unverified**로 바꿨습니다. live
  도구 스크립트는 action="list"만 호출합니다. 2026-11-04 요약의 `set_server_dump`
  서술을 바로잡았으며 수치는 바뀌지 않았습니다.
- **Glance 소유권과 일괄 상한 로컬 테스트 (2026-11-17, `b0bcada` 기반의 커밋되지
  않은 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run pytest -q`를 실행해 652/652 (100%)였고, 실패나 건너뛴 테스트는
  없었습니다. 새 테스트 13개: `set_image` update와 delete, `set_image_metadata`
  set, `set_image_visibility` set은 다른 프로젝트의 public 이미지를 거부하고,
  같은 이름의 다른 프로젝트 이미지가 있어도 소유한 이미지를 고르며, 소유한
  이미지 이름이 모호하면 거부합니다. `show`는 다른 프로젝트의 public 이미지를
  여전히 읽습니다. `set_image` create는 데이터 없는 레코드라고 보고합니다.
  `set_instance`는 `name_contains` 검색이 200개를 넘게 일치하면 작업 없이
  거부하고, 결과가 완전하면 그대로 실행합니다. delete는 이전에 다른 프로젝트의
  public, shared, community 이미지도 받아들이는 조회를 썼습니다. live 점검은
  실행하지 않았으므로 이 이미지 쓰기 경로는 **Live unverified**입니다.
- **쿼터 사용률, 목록 상한, 인스턴스 필터 로컬 테스트와 정리 (2026-11-17, 같은
  커밋되지 않은 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run pytest -q`를 실행해 674/674 (100%)였고, 실패나 건너뛴 테스트는
  없었습니다. 새 테스트 26개. `get_quota`는 `usage_percent`를 보고하며, 한도가
  무제한이거나 0이거나 없을 때와 사용량을 모를 때는 null입니다. 백업이나 보안 그룹
  규칙 개수 조회에 실패하면 0 대신 오류와 함께 null을 보고합니다.
  `LIST_MAX_LIMIT`(기본값 100, 이전에는 고정 200)은 `get_instance_details`와
  `search_instances`의 한 페이지를 제한하며, 잘못된 값이면 `get_load_balancer_list`를
  포함해 변수 이름을 담은 오류로 실패합니다. 필터를 쓰는 `set_instance`는 이제
  프로젝트를 한 번 조회하고 지정한 필터가 모두 일치해야 합니다. 이전에는
  `name_contains`와 `status`를 함께 주면 둘의 합집합을 선택했고, `flavor_contains`와
  `image_contains`는 dict 값인 flavor와 image에서 실패하거나 단독으로는 아무것도
  고르지 못했습니다. `INSTANCE_FILTER_MAX_MATCHES`(기본값 100)보다 대상이 많으면
  작업 없이 거부하고, 잘못된 값과 상태는 거부하며, 목록 조회 실패 내용은 계속
  가립니다. 앞 기록의 `set_instance` 테스트 2개는 대체했습니다. 제거한 미사용 코드
  (`services/core.py`)의 테스트 2개는 삭제했습니다. live 점검은 실행하지
  않았습니다.
- **Cinder QoS 연결 로컬 테스트 (2026-11-17, `b4a1a41` 기반의 커밋되지 않은
  작업 트리):** 고정된 openstacksdk 4.22.0으로 `.venv/bin/python -m pytest -q`를
  실행해 679/679 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다.
  QoS와 등록 targeted 테스트 7개는 associate, 수락됐지만 아직 확인되지 않은 상태
  보고, disassociate, disassociate-all, 연결 목록, 없거나 이름이 모호한 Volume
  Type, 변경 비활성화 등록 guard를 검사했습니다. `compileall`도 통과했습니다.
  제한된 Codex sandbox에서는 독립적인 `asyncio.to_thread(lambda: 42)`를 포함해 모든
  Python thread 전달이 멈췄습니다. 앞서 멈췄던 같은 테스트를 sandbox 밖에서 실행하자 통과했고,
  전체 suite도 124.62초에 완료됐습니다. 실제 Cinder 연결은 변경하지 않았으므로 새
  연결 경로는 **Live unverified**입니다.
- **Catalog endpoint 로컬 테스트 (2026-11-20, `74de4a4` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run --locked --extra dev python -m pytest -q tests`를 실행해 695/695 (100%)가
  통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 새 테스트 17개는
  `OS_ENDPOINT_SOURCE`와 `OS_INTERFACE`의 기본값, 허용되는 값과 거부되는 값, 잘못된
  값의 시작 시 거부, 두 연결 모드의 catalog endpoint와 변경되지 않은 configured
  endpoint, catalog URL에 대한 HTTPS 전용 session, catalog 모드의 Cinder 부재 감지를
  검사합니다.
- **Catalog endpoint targeted check (2026-11-20 UTC, partial, 같은 작업 트리):**
  admin이 아닌 role을 가진 프로젝트 범위 Application Credential 하나로 다중 사용자
  모드를 `ALLOW_MODIFY_OPERATIONS=false`로 실행하고 `127.0.0.1`의 Streamable HTTP로
  호출했습니다. 대상 클라우드는 서비스마다 자체 HTTPS 호스트 이름을 쓰며, internal
  catalog endpoint는 클라이언트에서 접근할 수 없는 평문 HTTP 클러스터 주소입니다.
  기준선으로 release 4.0.4(configured endpoint)는 인증에 성공했지만 compute,
  network, volume, image, Heat 호출이 설정 포트의 Keystone 호스트로 가서 실패했고,
  Octavia와 Barbican 호출은 internal catalog endpoint가 HTTP라서 거부됐습니다.
  `OS_ENDPOINT_SOURCE=catalog`와 `OS_INTERFACE=public`으로는 등록된 도구 61개가 모두
  목록에 나왔습니다. 필수 매개변수가 없는 도구 48개를 인자 없이 호출했고
  (`get_instance`는 `all_instances=true`로도 호출), 모든 호출이 의도한 서비스
  호스트에 도달했습니다. 도구 단위 분류: 31개 통과, 9개는 admin이 아닌 role에 대한
  클라우드 정책으로 거부(`get_domains`, `get_hypervisor_details`,
  `get_identity_groups`, `get_key_manager_quotas`, `get_load_balancer_amphorae`,
  `get_role_assignments`, `get_secret_orders`, `get_user_list`,
  `get_volume_qos`), `get_resource_monitoring`은 identity 부분이 거부돼 partial,
  Gnocchi 도구 4개는 metric 서비스 부재를 보고, API 3개는 이 클라우드가 제공하지
  않음(`get_network_qos_policies`와 `get_volume_groups`는 404,
  `get_secret_stores`는 단일 secret store backend 보고). 리소스 이름 등 필수 인자가
  필요한 도구 13개는 호출하지 않았고 변경 도구는 등록되지 않았으므로, 그 경로와 단일
  계정 모드의 catalog 모드는 **Live unverified**입니다. 이어서 Claude Code CLI
  프롬프트로 같은 서버를 통해 volume type 목록을 조회했습니다. 서버 로그에는
  credential ID와 secret이 모두 없었습니다. 이 partial check는 위의 105개 도구 요약을
  갱신하지 않습니다.
- **Flavor 표시 로컬 테스트 (2026-11-20, `74de4a4` 기반의 커밋되지 않은 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run --locked --extra dev python -m pytest -q tests`를 실행해 704/704 (100%)가
  통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 새 테스트 26개는 다중 사용자 HTTPS
  session에서 같은 origin의 GET/HEAD 리다이렉트를 따르는 동작(상대 경로와 기본 포트
  대상, 최대 횟수)과 다른 호스트·포트·다운그레이드·GET 이외 리다이렉트의 거부, 목록에서
  가져오거나 microversion 2.61 미만에서 따로 조회하고 읽을 수 없으면 오류와 함께
  `null`로 보고하는 flavor extra spec, accelerator 해석, `get_flavors`의 필터·정렬·경고,
  그리고 서버 flavor 이름 조회와 알 수 없는 크기의 `null` 보고를 검사합니다. 읽기 전용
  도구 수 검사는 이제 62개입니다.
- **Flavor 표시 targeted check (2026-11-20 UTC, partial, 당시 병합 전이던 PR #89의
  catalog endpoint 변경과 함께 적용):** 대상 클라우드는 서비스마다 자체 HTTPS 호스트
  이름을 쓰므로 이 리비전만으로는 접근할 수 없어, 두 변경을 합친 작업 트리에서 서버를
  실행했습니다. admin이 아닌 role을 가진 프로젝트 범위 Application Credential 하나로 다중
  사용자 모드를 `ALLOW_MODIFY_OPERATIONS=false`로 실행하고 `127.0.0.1`의 Streamable
  HTTP로 호출했습니다. 변경 전에는 compute 버전 탐색이 같은 origin 리다이렉트(`/v2.1`에서
  `/v2.1/`로)를 받았지만 session이 이를 거부해, 모든 compute와 block storage 요청이
  기본 microversion을 썼습니다. 그래서 flavor 목록에 extra spec이 없었고 서버에는
  flavor ID만 있었습니다. 변경 후 session은 compute 2.96, block storage 3.71, placement
  1.39를 협상했습니다. `get_flavors`는 flavor 24개를 모두 extra spec과 함께 반환했고,
  `accelerators_only=true`는 PCI passthrough GPU flavor 2개를 반환했습니다.
  `get_instances_by_status`는 활성 인스턴스 11개 모두의 flavor 이름과 크기를
  보고했습니다. `flavor`에 대한 `search_instances`는 예상한 인스턴스 6개와 일치했고,
  `None`이라는 검색어는 아무것과도 일치하지 않았습니다. 필수 매개변수가 없는 읽기 도구
  49개를 실행했을 때 새 실패는 없었습니다. 404를 반환하던 `get_volume_groups`는 이제
  통과했고(Cinder group은 microversion 3.13 필요), 나머지 실패는 admin이 아닌 role에
  대한 정책 거부, Gnocchi 서비스 부재, 이 클라우드가 제공하지 않는 API였습니다. 이
  이름으로 일치시키는 `set_instance`의 `flavor_contains`는 실행하지 않았으므로 **Live
  unverified**이며, configured endpoint에서의 이 변경도 마찬가지입니다. 이 partial
  check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **PR #90과 PR #89 통합 후 로컬 테스트 (2026-11-21, PR #90의 `b70c778`에
  `9326358`을 병합한 커밋 전 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk
  4.22.0으로 `uv run --locked --extra dev python -m pytest -q tests`를 실행해
  721/721 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 병합 충돌은 문서에만
  있었으며, 병합된 트리에서 live 점검은 다시 하지 않았습니다.
- **Codex 클라이언트 경로 (2026-11-21, partial, 소스 `c47c2f5`, 문서만 변경):**
  ChatGPT 데스크톱 앱의 Codex가 `~/.codex/config.toml`에서
  `uvx mcp-openstack-ops --type stdio`로 서버를 시작했습니다. OpenStack 계정은 `env`
  표에, `startup_timeout_sec = 120`을 두었고 도구를 사용할 수 있었습니다. 앱과 패키지
  버전, 실행한 호출은 기록하지 않았습니다. Codex CLI, IDE 확장, HTTP `url` 경로는
  **Live unverified**입니다. 코드 변경이 없어 단위 테스트는 다시 실행하지 않았습니다. 이
  partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **번들 설정 설명을 바꾼 후 로컬 단위 테스트 (2026-11-21, `f1ab24f` 기반 커밋 전
  작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 722/722 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 이제 Claude
  Desktop 번들은 `OS_HEAT_STACK_CFN_PORT`를 선택 항목으로 표시하고 서버가 읽지 않는다고
  명시하며, 현재 Placement API를 호출하는 도구가 없다고 안내합니다. 서버 동작은 바뀌지
  않아 live 점검은 하지 않았습니다.
- **Neutron QoS 규칙과 연결 로컬 테스트 (2026-11-22, `96ad042` 기반 커밋 전 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 734/734 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 새 테스트
  12건은 다른 프로젝트가 공유한 정책의 분리 나열, 공유 정책 경고, `shared`를 생략한
  `update`가 현재 값을 유지하는지, 프로젝트가 소유하지 않은 정책의 규칙 변경 거부, 규칙
  유형과 필드 검사, `update_rule`/`delete_rule`이 정책에서 유형을 읽는지, read-back으로
  확인된 port 연결과 확인되지 않은 port 연결, 다른 프로젝트 대상과 알 수 없는 대상 유형
  거부, 지정한 정책을 요구하는 floating IP 연결 해제, `network_id`와
  `qos_policy_id`만 보내는 라우터 게이트웨이 연결을 다룹니다. 등록 테스트는 새
  `set_network_qos_policies` action과 변경 차단도 확인합니다. 이 기록에는 live 점검이
  포함되지 않으며, 다음 기록을 참고하세요.
- **Neutron QoS targeted check (2026-11-21 UTC, partial, 같은 커밋 전 작업 트리):**
  Kolla-Ansible all-in-one OpenStack 2025.1, hybrid iptables firewall을 쓰는 ML2/OVS,
  QoS 서비스 플러그인, OVS agent `qos`와 L3 agent `fip_qos,gateway_ip_qos` 확장
  환경입니다. 작업 트리의 서버를 FastMCP in-memory 클라이언트로 프로젝트 관리자 계정과
  `ALLOW_MODIFY_OPERATIONS=true`로 호출했고, 배포된 서버는 갱신하지 않았습니다. 스크립트
  실행은 64개 점검 중 62개가 통과했습니다. MCP 호출 39개가 모두 기대한 성공 또는
  오류를 반환했고, 다시 읽기와 OVS 점검 25개 중 23개가 통과했습니다. 정책 생성, 조회, 이름 변경,
  설명 변경, 공유 켜기와 끄기(생략 시 값 유지), 삭제를 확인했습니다. 다섯 유형의 규칙을
  하나씩 추가하고, 대역폭 규칙 수정과 DSCP 규칙 삭제를 모두 다시 읽어 확인했습니다.
  알 수 없는 규칙 필드, 알 수 없는 규칙 유형, 알 수 없는 규칙 ID, 빈 update, 알 수
  없는 대상 유형, 게이트웨이 없는 라우터, 대상이 쓰지 않는 정책의 연결 해제, 다른
  프로젝트의 port를 거부했으며, 그 port는 바뀌지 않았습니다. 잘못된 DSCP 값은 Neutron이
  거부했습니다. port가 없는 네트워크, 주소로 지정한 연결되지 않은 floating IP, fixed
  IP와 SNAT이 그대로인 라우터 게이트웨이에서 연결과 해제를 다시 읽어 확인했습니다. 실패한
  2개는 도구가 아니라 스크립트 문제였습니다. `tap` OVS port를 찾았지만 hybrid firewall에서는
  `qvo` port입니다. 실행 중인 VM port(`qvo`)로 다시 실행한 점검은 통과했습니다. 송수신
  10 Mbps 정책이 `ingress_policing_rate` 10000, `ingress_policing_burst` 8000과,
  queue의 `max-rate` 10000000, `burst` 8000000인 linux-htb QoS를 설정했고, 연결 해제 후
  둘 다 제거되었습니다. QoS 도구 2개(고유 도구 2개)가 모두 통과했습니다. **Live
  unverified:** 측정 처리량, 연결한 네트워크 소속 port와 floating IP·게이트웨이 정책의
  라우터 namespace 적용, 다른 프로젝트가 공유한 정책(존재하지 않아
  `shared_from_other_projects`가 비어 있음), `shared=true`로 정책 생성, 사용 중인 정책의
  공유 해제를 Neutron이 거부하는지. 두 번의 실행에서 만든 리소스(정책, 네트워크 1개,
  라우터 2개, floating IP 1개)는 모두 삭제하고 없음을 확인했으며, VM port에는 QoS 정책이
  남지 않았습니다. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **Glance property targeted check (2026-11-22 UTC, partial):** Kolla-Ansible
  all-in-one OpenStack 2025.1(Glance 30.2.1) 환경이며, 이미지 property는 Glance
  원시 API로 다시 읽어 확인했습니다. 수정 전 Claude Code 세션에 연결된 MCP 서버(소스
  revision은 기록하지 않았고, create 메시지는 `b4a1a41` 이후와 같음)로 확인한 결과,
  `set_image` create는 property를 최상위에 저장했고 `set_image_metadata` set은
  property를 추가하면서 나머지를 유지했습니다. 그러나 새 property를 넣은 `set_image`
  update는 openstacksdk의 `owner_specified.openstack.*`를 포함해 다른 사용자 property를
  모두 삭제했습니다. 원인은 update가 목록에서 가져온 `Image` 객체를 `update_image`에
  넘겨, SDK의 JSON patch가 요청에 없는 property마다 삭제를 넣은 것입니다. 수정 후
  (`4916f16` 기반 커밋 전 작업 트리, update가 이미지 ID를 넘김) 작업 트리의 서비스
  함수를 서버 계정으로 직접 호출했습니다. create, update, metadata set이 각각 property를
  추가하면서 앞서 넣은 값을 모두 유지했고, delete는 소유 이미지를 삭제했습니다. 테스트용
  이미지 3개는 모두 삭제했고 404를 확인했습니다. 다른 프로젝트 이미지 거부는 이
  점검에 포함되지 않았습니다. 이 partial check는 `set_image`와 `set_image_metadata`
  (고유 도구 2개)를 다루며 위의 105개 도구 요약을 갱신하지 않습니다.
- **`set_image` update property 수정 후 로컬 단위 테스트 (2026-11-22, 같은 커밋 전
  작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 736/736 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 이미지
  테스트 fixture는 이제 openstacksdk의 `Proxy._get_resource`처럼 리소스를 만들고 JSON
  patch를 기록합니다. 새 테스트 2건은 `set_image` update와 `set_image_metadata` set이
  새 property에 대한 `add`만 보내는지 확인합니다. `set_image` 케이스는 수정 전에 기존
  property의 `remove`가 더해져 실패했습니다.
- **Octavia VIP QoS targeted check (2026-11-22 UTC, partial, `unset` 경고를 추가하기
  전의 `0009b39` 기반 커밋 전 작업 트리):** Kolla-Ansible all-in-one OpenStack
  2025.1(Octavia 16.1.1, SINGLE 토폴로지의 amphora provider, ML2/OVS), TCG 전용
  환경입니다. 작업 트리 서버를 FastMCP 인메모리 클라이언트로 프로젝트 관리자 계정과
  `ALLOW_MODIFY_OPERATIONS=true`로 호출했고, amphora VRRP port는 Neutron에서 직접
  읽었습니다. 스크립트로 17개 항목을 점검해 16개가 통과했습니다. DSCP 정책을
  `vip_qos_policy`로 지정한 `set_load_balancer` `create`는 수락되어 586초 뒤 ACTIVE가
  되었고, 로드밸런서와 VRRP port 모두 그 정책을 다시 읽어 확인했으며
  `get_load_balancer_details`도 이를 표시했습니다. 대역폭 정책으로 바꾼 `set`도
  ACTIVE가 되었고 두 곳 모두 새 정책을 다시 읽어 확인했습니다. 없는 정책과 연결되지
  않은 정책의 `unset`은 거부되었습니다. 연결된 정책의 `unset`은 ACTIVE가 되어
  로드밸런서의 `vip_qos_policy_id`를 비웠지만, VRRP port에는 대역폭 정책이
  남았습니다(실패한 항목). Octavia의 update flow는 `UpdateLoadbalancerInDB`보다
  `ApplyQos`를 먼저 실행하고, `ApplyQos`는 요청이 정책을 비우면 저장된 정책으로
  대체합니다. 이제 `unset`은 이에 대한 `warning`을 반환하며, 이는 단위 테스트로만
  확인했습니다. `admin_state_up=false`로 바꾼 뒤 description만 바꾼 `set` 후에도
  false가 유지되었습니다. cascade 삭제로 로드밸런서를 지웠고 없음을 확인했습니다.
  **Live unverified:** 트래픽의 DSCP 마킹과 속도, 다른 프로젝트가 공유한 정책, 다른
  provider와 ACTIVE_STANDBY 토폴로지. 이 partial check는 `set_load_balancer`와
  `get_load_balancer_details`(고유 도구 2개)를 다루며 위의 105개 도구 요약을 갱신하지
  않습니다.
- **Octavia VIP QoS 변경 후 로컬 단위 테스트 (2026-11-22, `unset` 경고를 포함한 같은
  커밋 전 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run pytest -q`를 실행해 742/742 (100%)가 통과했고, 실패하거나 건너뛴 테스트는
  없었습니다. 새 테스트 6건은 `create`가 정책 이름을 `vip_qos_policy_id`로 바꾸는지,
  다른 프로젝트가 공유한 정책으로 `set`하는지, 없는 정책을 거부하는지, `unset`이
  연결되지 않은 정책을 거부한 뒤 `vip_qos_policy_id=None`과 `warning`을 보내는지,
  `get_load_balancer_details`가 `vip_qos_policy_id`를 표시하는지, description만 바꾸는
  `set`에서 도구가 `admin_state_up`을 빼는지 확인합니다.
- **Octavia 부분 update 수정 후 로컬 단위 테스트 (2026-11-22, 같은 커밋 전 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 749/749 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 새 테스트
  7건은 pool, 멤버, 헬스 모니터에서 이름만 바꾸는 `set`이 이름만 보내는지, 빈 `set`이
  거부되는지, 멤버 `weight=0`이 전송되는지, `create`가 기존 기본값을 유지하는지,
  그리고 리스너, pool, 멤버, 헬스 모니터 도구가 생략된 값을 지정하지 않은 값으로
  넘기는지 확인합니다. 기존 mTLS pool 테스트 하나는 PUT body에
  `admin_state_up: true`가 있기를 기대했는데 이것이 결함이었으므로, 이제
  `tls_container_ref`만 기대합니다.
- **Octavia 부분 update targeted check (2026-11-22 UTC, partial, 같은 커밋 전 작업
  트리):** Kolla-Ansible all-in-one OpenStack 2025.1(Octavia 16.1.1, amphora
  provider), TCG 전용 환경입니다. 작업 트리 서버를 FastMCP 인메모리 클라이언트로
  프로젝트 관리자 계정과 `ALLOW_MODIFY_OPERATIONS=true`로 호출했고, 값은 Octavia에서
  다시 읽었습니다. 테스트 로드밸런서에 비활성 HTTP 리스너, 비활성
  `LEAST_CONNECTIONS` pool, weight 10인 비활성 backup 멤버, 비활성 HTTP 헬스
  모니터(delay 30, timeout 7, 재시도 4/5, `HEAD /health`, `200-204`)를 만들었습니다.
  네 리소스 각각에 이름만 바꾸는 `set`이 수락되었고, 나머지 값은 모두 바뀌지 않은
  채로 다시 읽혔습니다. 멤버 `weight=0`이 적용되었고 빈 pool `set`은 거부되었습니다.
  12개 항목이 모두 통과했으며, cascade 삭제한 로드밸런서가 없음을 확인했습니다. 같은
  날 앞선 두 번의 시도는 `set` 호출이 수락된 뒤, lab 호스트에 부하가 걸린 상태에서
  작업 환경에서 Octavia API로 가는 조회가 `RemoteDisconnected`로 끝나 멈췄습니다. 그
  시도들의 재조회는 끝나지 않았으므로 집계하지 않았습니다. 통과한 실행은 이런 조회를
  재시도하도록 했습니다(재시도는 필요 없었음). 이 partial check는
  `set_load_balancer_listener`, `set_load_balancer_pool`,
  `set_load_balancer_pool_member`, `set_load_balancer_health_monitor`(고유 도구
  4개)를 다루며 위의 105개 도구 요약을 갱신하지 않습니다.
- **`set_volume` 스냅샷 원본과 이미지 업로드 추가 후 로컬 단위 테스트 (2026-11-22,
  `9931271` 기반 커밋 전 작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로
  `uv run pytest -q`를 실행해 759/759 (100%)가 통과했고, 실패하거나 건너뛴 테스트는
  없었습니다. 새 테스트 10건은 스냅샷 이름으로 만드는 create(더 클 때만 size 전송)와
  다른 프로젝트 스냅샷 거부, `upload_to_image`가 지정한 옵션만 보내는지, 요청 뒤 읽은
  이미지와 볼륨 상태를 보고하는지, 상태 조회 실패를 오류와 함께 null로 보고하는지,
  `image_name` 누락, `force` 없는 in-use 볼륨, error 상태 볼륨, 다른 프로젝트 볼륨을
  거부하는지, `force`가 있으면 in-use 볼륨을 허용하는지, 그리고 도구가 옵션을
  전달하고 여러 볼륨을 거부하며 결과를 비동기로 표시하는지 확인합니다. 결과 처리기는
  이제 `set_volume` `snapshot` 결과도 비동기로 표시합니다.
- **`set_volume` 스냅샷→이미지 targeted check (2026-11-22 UTC, partial, `9931271`
  기반의 같은 커밋 전 작업 트리):** Kolla-Ansible all-in-one OpenStack 2025.1, Cinder LVM, TCG 전용
  환경입니다. 작업 트리 서버를 FastMCP 인메모리 클라이언트로 프로젝트 관리자 계정과
  `ALLOW_MODIFY_OPERATIONS=true`로 호출했습니다. 원본은 0바이트 볼륨 부팅 서버 스냅샷
  이미지가 가리키는 기존 20 GB Cinder 스냅샷(타입 `__DEFAULT__`)이며 읽기만 했습니다.
  없는 `source_snapshot`은 거부되었고, 스냅샷에서 만든 볼륨은 15초 만에 스냅샷의
  크기와 ID로 available이 되었습니다. `disk_format=qcow2`로 `upload_to_image`를
  요청하자 이미지 `queued`, 볼륨 `uploading` 상태로 수락되었고 비동기로 표시되었으며,
  이미지는 90초 만에 849,084,416바이트(qcow2/bare)로 `active`가 되었고 볼륨은
  available로 돌아왔습니다. 그 이미지로 SDK를 직접 호출해(도구 경로 아님) 만든
  `vt-qos-test-fe-pergb-min` 볼륨은 available이고 부팅 가능으로 표시되었습니다. 9개
  항목이 모두 통과했고, 테스트 볼륨 2개와 테스트 이미지는 삭제 후 없음을 확인했습니다.
  **Live unverified:** `visibility`, `protected`, `container_format`, in-use 볼륨의
  `force`, 이미지로 서버 부팅, 스냅샷과 다른 `volume_type`. 앞선 한 번의 시도는 원본
  스냅샷이 이미 삭제되어 있어 아무것도 만들기 전에 멈췄습니다. 이 partial check는
  `set_volume`(고유 도구 1개)을 다루며 위의 105개 도구 요약을 갱신하지 않습니다.
- **조회 필드 수정 후 로컬 단위 테스트 (2026-11-23, `afde6f7` 기반 커밋 전 작업
  트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를 실행해
  774/774 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 이제 조회 도구가
  변경 도구로 설정하지만 조회 결과에서 빠져 있던 값을 보고합니다. 새 테스트 15건은
  port의 `qos_policy_id`와 `qos_network_policy_id`, 네트워크와 floating IP의
  `qos_policy_id`, 로드밸런서의 `vip_qos_policy_id`, `flavor_id`,
  `availability_zone`, 리스너의 `connection_limit`, port·네트워크·서브넷·보안 그룹
  규칙·인스턴스·사용자의 `description`, 라우터의 `routes`, 그리고 라우터 인터페이스
  조회 실패를 빈 목록 대신 `null`과 `interfaces_error`로 보고하는지 확인합니다.
  15건 모두 `afde6f7` 소스에서는 실패했고 지금은 통과합니다. port와 네트워크 테스트는
  `description` 확인이 더해지면서 기존 테스트 이름 2개가 바뀌었습니다. 이 필드들은
  **Live unverified**이며, 이번 변경에 대해 live check는 실행하지 않았습니다.
- **`set_network_ports` 조회 범위 제한 후 로컬 단위 테스트 (2026-11-23, 같은 커밋 전
  작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.22.0으로 `uv run pytest -q`를
  실행해 777/777 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다. 이제
  `list`와 `show`는 Neutron에 현재 프로젝트의 port만 요청합니다. `list`에
  `all_projects=true`를 주면 자격 증명이 볼 수 있는 모든 port를 나열하며
  `ALLOW_CROSS_PROJECT_READ=true`가 필요합니다. 새 테스트 3건은 스위치가 꺼졌을 때,
  다른 프로젝트의 Octavia VRRP port에 프로젝트 정보를 붙이고 `scope`를 반환하는
  전체 프로젝트 list, `show`가 `all_projects`를 거부하는지를 확인합니다. 기존 port
  조회 테스트는 `project_id`와 프로젝트 필터도 확인합니다. 이 테스트들은 `afde6f7`
  소스에서 실패합니다. VRRP port의 소유 프로젝트는 랩의 Octavia 16.1.1 소스
  (`_plug_amphora_vip`이 `project_id`를 보내지 않음)와 `octavia.conf`(`[service_auth]`
  프로젝트 `service`, `[neutron]` 인증 없음)를 읽기만 해서 확인했습니다. 랩에
  로드밸런서가 없어 실제 port는 조회하지 않았습니다. **Live unverified.**
- **openstacksdk 4.24.0 고정 후 로컬 단위 테스트 (2026-11-23, `9d32402` 기반 커밋 전
  작업 트리):** fastmcp 4.1.6과 고정된 openstacksdk 4.24.0으로 `uv run pytest -q`를
  실행해 777/777 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다.
  Dependabot PR #91이 `uv.lock`을 갱신하지 않고 `pyproject.toml`의 상한만
  `<=4.24.0`으로 올려 CI의 `uv sync --locked`가 실패했습니다.
  `uv lock --upgrade-package openstacksdk`는 openstacksdk만 바꿨습니다(4.22.0에서
  4.24.0). 위에 기록된 live check는 4.22.0 이하로 수행했으며, 4.24.0으로 실행한 live
  check는 없습니다.
- **Live unverified 경로 targeted check (2026-11-23 UTC, partial, 소스
  `20318dc`):** Kolla-Ansible all-in-one OpenStack 2025.1(Octavia 16.1.1, SINGLE
  topology의 amphora provider, secret store가 하나인 Barbican, ML2/OVS), TCG
  전용입니다. 실행 중인 Docker Compose `mcp-server` 컨테이너를 통해 Claude Code에서
  도구를 호출했습니다. 이 컨테이너의 `src/`는 마운트된 작업 트리이며(컨테이너
  패키지 fastmcp 4.1.6, openstacksdk 4.24.0), 단일 계정 모드의 프로젝트 관리자로
  `ALLOW_MODIFY_OPERATIONS=true`와 `ALLOW_CROSS_PROJECT_READ=true`를 사용했습니다.
  이번 점검을 위해 운영자가 Neutron의 `port_forwarding` 서비스 플러그인과 L3 agent
  extension을 활성화했습니다. 두 번째 프로젝트에 public 이미지, 공유 QoS 정책,
  네트워크, floating IP를 두었습니다. Octavia flavor·가용 영역 profile과 PEM CA·클라이언트
  인증서 시크릿은 이를 만드는 도구가 없어 API로 만들었습니다. 결과는 도구와
  Neutron, Cinder, Heat, Octavia, Barbican API로 다시 읽어 확인했고, Octavia 상태는
  5초 간격으로 최대 10분까지 폴링했습니다. 로드밸런서 VIP로 보내는 HTTP 요청은 라우터
  namespace에서 보냈습니다. 고유 도구 58개를 호출했습니다. 57개는 live 경로를
  하나 이상 통과했고, `get_secret_stores`는 랩에 secret store가 하나뿐이어서 문서에
  적힌 오류에만 도달했습니다. 로드밸런서 생성에는 약 6분, amphora failover에는 470초,
  로드밸런서 failover에는 390초가 걸렸으며, 각각의 뒤에도 HTTP 트래픽과 L7
  리다이렉트가 동작했습니다. 발견한 결함(다음 두 기록에서 수정): port forwarding의
  `delete`, `show`, `set`이 floating IP 주소를 받지 않았고, 모든 action이 다른 프로젝트의
  floating IP를 받아들였습니다. `set_volume_qos`와 `get_volume_types`가 비공개 볼륨
  유형을 찾지 못했습니다. Heat 리소스의 `nested_depth`가 버려졌습니다.
  `get_resource_monitoring`에서 Nova가 빼는 용량이 이유 없이 `null`이었습니다. 리스너
  `show`에 `connection_limit`이 없었습니다. Octavia 시각이 문자열 "None"이었고, port
  forwarding과 사용자 시각은 "unknown" 또는 "N/A"였습니다. amphora `configure`가 받아들여진
  비동기 요청을 "updated"로 보고했습니다. `get_user_list` 설명이 도메인의 모든 사용자를
  반환한다고 주장했습니다. 매핑이 endpoint를 읽지 않는 `get_service_status`에
  `openstack endpoint list`를 연결했습니다. **Live unverified:** 포워딩된 트래픽(랩
  호스트에서 외부 네트워크에 접근할 수 없음), 라우터 `interfaces_error` 경로,
  `crl_container_ref`, mTLS를 요구하는 멤버, 전체 프로젝트 port 목록의 amphora VRRP
  port, `get_secret_stores`의 성공적인 목록 조회, 두 번째 compute 호스트가 필요한 서버
  evacuation. 테스트 리소스는 모두 삭제하고 없어진 것을 확인했으며, 기존 VM에 설정한
  description은 지웠습니다. 이 partial check는 위의 105개 도구 요약을 갱신하지 않습니다.
- **live check 결함 수정 후 로컬 단위 테스트 (2026-11-23, `20318dc` 기반 커밋 전 작업
  트리):** fastmcp 4.2.2와 고정된 openstacksdk 4.24.0으로 `uv run pytest -q`를 실행해
  788/788 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다(변경 전 777/777).
  새 테스트 11건은 port forwarding의 `show`, `set`, `delete`가 floating IP 주소로
  동작하는지, 다섯 action 모두 다른 프로젝트의 floating IP를 거부하는지,
  `get_volume_types`가 Cinder에 비공개 유형을 요청하는지, 리스너 `show`가
  `connection_limit`을 보고하는지, `get_resource_monitoring`이 빠진 용량이 `null`인 이유를
  보고하는지 확인합니다. 기존 테스트는 이제 `set_volume_qos`가 비공개 유형을
  요청하는지, `nested_depth`를 준 Heat 리소스 조회가 Heat API를 읽고
  `parent_resource`를 보고하는지(이전 테스트는 버려지는 파라미터를 기대함), 사용자
  email과 시각이 `null`인지 확인합니다. 새 테스트와 바뀐 테스트는 `20318dc` 소스에서
  실패합니다. Octavia 시각, amphora `configure` 메시지, `get_user_list`·
  `get_service_status`·리스너 파라미터 설명은 새 테스트 없이 바뀌었습니다.
- **live check 결함 수정 재검증 (2026-11-23 UTC, partial, 같은 커밋 전 작업 트리):**
  같은 테스트 클라우드, 관리자입니다. 작업 트리 서버를 FastMCP의 in-memory
  클라이언트(fastmcp 4.2.2, openstacksdk 4.24.0)와 저장소의 `.env`로 호출했으며, 실행
  중인 컨테이너는 재시작하지 않았습니다. 19/19 점검이 통과했습니다: floating IP
  주소로 지정한 port forwarding create, set, show, delete, `show`의 `null` 시각, 이후
  빈 목록, 다섯 action 모두의 다른 프로젝트 floating IP 거부, `get_volume_types`의
  비공개 유형 나열, `set_volume_qos`로 그 유형을 이름으로 연결하고 해제, `nested_depth=1`
  Heat 리소스 조회가 `parent_resource`와 함께 중첩 리소스를 반환하고 depth 0은 최상위만
  반환, `get_resource_monitoring`의 `capacity_error`에 담긴 microversion 2.88 이유,
  `get_user_list`가 반환한 description과 `null` email·시각. 리스너 `show`의
  `connection_limit`, Octavia 시각, amphora `configure` 메시지는 로드밸런서가 필요해
  live로 다시 확인하지 않았습니다. 테스트 리소스는 모두 삭제했습니다. 이 partial
  check는 고유 도구 6개를 다루며 위의 105개 도구 요약을 갱신하지 않습니다.
- **서비스 상태와 placeholder 수정 후 로컬 단위 테스트 (2026-11-23, `91f2df1` 기반
  커밋 전 작업 트리):** fastmcp 4.2.2와 고정된 openstacksdk 4.24.0으로
  `uv run pytest -q`를 실행해 793/793 (100%)가 통과했고, 실패하거나 건너뛴 테스트는
  없었습니다(변경 전 788/788). 새 테스트 5건은 `get_service_status`가 API probe 행을
  표시하는지, Heat engine 레코드를 읽는지, 카탈로그에 있을 때만 선택 서비스를
  probe하는지, 요약에서 probe를 서비스 레코드와 따로 세는지, 그리고 `get_heat_stacks`가
  `timeout_mins`를 빼고, 정해지지 않은 값을 `null`로 두며, 가짜 스택 대신 오류를
  올리는지 확인합니다. 연결 실패 후 고정된 행을 기대하던 테스트는 이제 오류를
  기대합니다. 새 테스트는 `91f2df1` 소스에서 실패합니다.
- **Live unverified 경로 두 번째 targeted check (2026-11-23 UTC, partial, 같은 커밋 전
  작업 트리):** 같은 테스트 클라우드에서, 따로 적지 않으면 프로젝트 관리자로 FastMCP의
  in-memory 클라이언트(fastmcp 4.2.2, openstacksdk 4.24.0)를 통해 호출했습니다. 고유
  도구 23개를 호출했고, 모두 여기 적은 경로를 통과했습니다. `get_service_status`는
  Nova, Cinder, Heat engine 레코드와 Neutron agent, API probe 6개를 반환했고, Glance API
  컨테이너를 멈춘 동안에는 해당 probe가 오류를 보고했습니다. 외부 브리지에 붙인 network
  namespace에서 floating IP로 보낸 port forwarding 트래픽이 사설 네트워크에만 연결된 새
  인스턴스에 도달했습니다(기존 테스트 인스턴스는 외부 port도 있어 응답이 라우터를 거치지
  않았음): `create` 후 HTTP 200, 내부 포트 443으로 바꾼 `set` 후 HTTPS 200, `delete` 후
  응답 없음. Neutron 앞에 port 목록 요청에만 503을 반환하는 프록시를 두자 `get_routers`가
  `null` 인터페이스와 `interfaces_error`를 반환했습니다. Kolla override와 reconfigure로
  Barbican의 `enable_multiple_secret_stores`를 켜자 `get_secret_stores`가 store를
  나열했고, 이후 override를 지우고 Barbican을 다시 reconfigure했습니다.
  `set_secret_container`로 `rsa` 컨테이너를 만들었습니다. `reader` 사용자로는
  `get_service_status`가 Nova, Cinder, Heat engine에 대해 403 행, Barbican probe 403을
  반환했고 Neutron agent는 반환하지 않았습니다(오류가 아니라 빈 목록).
  `get_resource_monitoring`은 403 이유와 함께 용량 `null`과 실패한 identity 섹션을
  반환했고, `get_user_list`는 명시적으로 실패했습니다. 테스트 CA의 인증서로 HTTP, HTTPS,
  클라이언트 인증서를 요구하는 HTTPS를 제공하는 인스턴스 앞의 로드밸런서에서 스크립트로
  20개 점검을 실행했고 19개가 통과했습니다: 신뢰하는 CA의 재암호화는 200, 다른 CA는 503,
  멤버 인증서를 폐기한 CRL은 503, 빈 CRL은 200. mTLS 멤버는 `tls_container_ref`를 지정한
  뒤 클라이언트 인증서의 CN과 함께 200을 반환. HTTPS passthrough는 멤버의 인증서를
  제공했고 `TLS-HELLO` 모니터가 멤버를 `ONLINE`으로 표시. `TERMINATED_HTTPS`는 SNI가
  없으면 기본 인증서, SNI가 있으면 `sni_container_refs` 인증서를 제공했고, 리스너 `set`이
  기본 인증서를 교체. 리스너 `show`가 `connection_limit`을 보고했고, 새 로드밸런서의
  `updated_at`은 `null`이었으며, amphora `configure`는 "accepted"를 보고했습니다. 실패한
  점검은 클라이언트 인증서 없는 mTLS 멤버에서 503을 기대했지만, HAProxy가 거부된
  핸드셰이크에 502를 반환했습니다. 요청은 의도대로 거부되었고 점검의 기대값이
  틀렸습니다. 다른 프로젝트가 공유한 QoS 정책으로 바꾼 `set_load_balancer` `set`이
  ACTIVE가 되었고, `all_projects=true`인 `set_network_ports`로 `service` 프로젝트 아래
  나열된 amphora VRRP port에서 그 정책을 다시 읽었습니다. **달성하지 못한 것:** 서버
  evacuation. 랩의 `nova-compute` 옆에 설정 사본으로 fake driver를 쓰는 두 번째
  `nova-compute`를 띄웠지만, conductor로 보낸 RPC가 시간 초과되어 등록되지 않았습니다.
  이를 제거했고 서비스 레코드는 남지 않았습니다. 테스트 리소스, namespace, 테스트 인증서,
  설정 사본은 모두 삭제했고 Barbican은 원래 설정으로 돌아갔습니다. 이 partial check는
  위의 105개 도구 요약을 갱신하지 않습니다.
- **in-use 스냅샷과 force 업로드 수정 후 로컬 단위 테스트 (2026-11-23, `23938e1` 기반
  커밋 전 작업 트리):** fastmcp 4.2.2와 고정된 openstacksdk 4.24.0으로
  `uv run pytest -q`를 실행해 798/798 (100%)가 통과했고, 실패하거나 건너뛴 테스트는
  없었습니다(변경 전 793/793). MCP 클라이언트로 실행한 Heat 오토스케일링 요청에서, 모델이
  서버 스냅샷으로 우회하기 전에 in-use 루트 볼륨에 대한 `force=true` `upload_to_image`와
  `set_snapshot` create가 거부된(HTTP 400) 것이 Cinder 로그에 남았습니다. 원인: Cinder는
  `enable_force_upload=True`일 때만 force 업로드를 받아들이며(기본값 False, 랩에는 설정
  없음), `set_snapshot`에는 `force`가 없었습니다. 새 테스트 5건은 force 업로드 거부를
  대안과 함께 설명하는지, 다른 업로드 오류는 바꾸지 않는지, `set_snapshot`이 create에서만
  `force`를 넘기는지, 서비스가 이를 Cinder로 보내는지 확인합니다. 그중 3건은 `23938e1`
  소스에서 실패하고, 나머지 2건은 이미 올바르던 동작을 다룹니다.
- **in-use 스냅샷과 force 업로드 수정 targeted check (2026-11-23 UTC, partial, 같은 커밋
  전 작업 트리):** 같은 테스트 클라우드에서 실행 중인 서버의 in-use 루트 볼륨을 대상으로,
  프로젝트 관리자로 FastMCP의 in-memory 클라이언트를 통해 확인했습니다. `force=true`인
  `set_volume` `upload_to_image`는 `enable_force_upload` 설명과 대안을 반환했고 이미지는
  만들어지지 않았습니다. `force` 없는 `set_snapshot` create는 Cinder의 400을 반환했고,
  `force=true`로는 스냅샷이 available(20 GB)에 도달한 뒤 `set_snapshot`으로 삭제되었습니다.
  이 partial check는 `set_volume`과 `set_snapshot`(고유 도구 2개)을 다루며 위의 105개 도구
  요약을 갱신하지 않습니다.
- **`set_*` 도구에서 조회를 분리한 뒤 로컬 단위 테스트 (2026-11-24, `bc23582` 기반 커밋
  전 작업 트리):** fastmcp 4.2.2와 고정된 openstacksdk 4.24.0으로 `uv run pytest -q`를
  실행해 886/886 (100%)가 통과했고, 실패하거나 건너뛴 테스트는 없었습니다(변경 전
  798/798). `set_*` 도구 34개가 받던 모든 조회 action(`list`, `show`, `stats`, `status`,
  `associations` 등 도구/action 쌍 52개)은 이제 OpenStack 요청 전에
  `READ_ACTION_USE_GET_TOOL`로 거부되고, 그 조회는 변경 도구 없이도 등록되는 `get_*`
  도구가 맡습니다. 새 도구는 10개(`get_network_ports`, `get_subnets`,
  `get_network_agents`, `get_floating_ip_port_forwardings`, `get_alarms`,
  `get_server_migrations`, `get_roles`, `get_services`, `get_compute_agents`,
  `get_load_balancer_status`)입니다. `get_domains`, `get_identity_groups`,
  `get_volume_backups`, `get_volume_groups`, `get_keypair_list`, `get_floating_ips`,
  `get_image_detail_list`, `get_load_balancer_pools`에는 항목 하나를 조회하는 이름 또는
  ID 파라미터가 추가되었습니다. `set_services`와 `set_compute_agents`는 `get_services`와
  `get_compute_agents`가 되었고, 메트릭도 로그도 반환하지 않던 `set_metrics`와
  `set_service_logs`는 제거되었습니다. 등록 도구: `ALLOW_MODIFY_OPERATIONS=true`일 때
  조회 72개와 `set_*` 56개(128개), 아닐 때 72개(이전 62개와 60개, 122개). 새 테스트
  90건은 거부되는 모든 쌍, 새 파라미터 각각의 라우팅, 새 오류 경로, 아래의 프로젝트 범위
  제한을 확인하며, 옮겨진 조회를 호출하던 기존 테스트는 이제 `get_*` 도구를 호출합니다. 새 도구 대부분은 이전과
  같은 service 함수를 호출하지만 일부 동작은 달라졌습니다. Floating IP 하나는 현재
  프로젝트의 Floating IP 중에서만 찾고(`all_projects=true` 제외), 이미지 `show`는
  visibility로 거른 목록을 쓰며, 다른 프로젝트의 상세에는 `all_projects=true`인
  `get_project_details`가 필요하고, `get_compute_agents`에서 Nova 서비스 목록 조회
  실패는 빈 성공이 아니라 실패입니다. 관리자에게 프로젝트를 구분하지 않던 옮겨진 조회 2개는
  이제 다른 조회 도구와 같은 프로젝트 규칙을 따릅니다. `get_subnets`는 현재 프로젝트의
  서브넷과 공유·외부 네트워크의 서브넷을 남기고, `instance_name` 없는
  `get_server_migrations`는 현재 프로젝트의 migration을 남깁니다. 둘 다 모든 프로젝트는
  `all_projects=true`와 `ALLOW_CROSS_PROJECT_READ=true`일 때만 나열합니다. 이 변경 뒤 live check는 실행하지 않았으므로, 옮겨진
  경로는 다음 전체 live 실행 전까지 README 매핑에서 **Live unverified**입니다.
  `scripts/live_tool_check.py`는 `get_*` 도구를 호출하도록 갱신했습니다.
- **`set_*` 도구에서 조회를 분리한 뒤 전체 live check (2026-11-24 UTC, full, 같은 커밋
  전 작업 트리):** Kolla-Ansible all-in-one OpenStack 2025.1(TCG, compute 호스트 1대),
  `admin` 프로젝트의 관리자 계정. 서버는 재기동한 Docker Compose `mcp-server`(Streamable
  HTTP, 작업 트리의 `./src`를 마운트)이며 `ALLOW_MODIFY_OPERATIONS=true`,
  `ALLOW_CROSS_PROJECT_READ=false`였습니다. 스크립트는 openstacksdk 4.24.0으로 최종 상태를
  폴링했습니다(상태당 900초).
  - HTTP로 실행한 `scripts/live_tool_check.py`: 등록 도구 128개, 호출 도구 119개.
    호출 254/260과 최종 상태 점검 63/63이 통과했습니다. 실패한 호출 6건은 변경한 경로
    밖입니다. `get_secret_stores`(랩의 secret store가 하나라 Barbican이 문서에 적힌 404를
    반환), 프로젝트 전체 `cpu`에 대한 `get_gnocchi_aggregates`(프로젝트 metric이 5분과
    1분 두 archive policy를 써서 Gnocchi가 "No granularity match"를 반환), `set_users`
    create와 delete(비밀번호 변수가 서버가 아니라 스크립트 프로세스에만 있었음),
    `set_project` update(스크립트가 구현되지 않은 `tags`를 보냄), 없는 프로젝트 ID에 대한
    `set_load_balancer_quota` reset(Octavia는 어떤 프로젝트 ID든 받아들이는데 스크립트는
    오류를 기대함).
  - 같은 서버로 실행한 두 번째 스크립트는 하니스가 닿지 않는 성공 경로를 다뤘습니다.
    호출 141/141과 최종 상태 점검 79/79가 통과했습니다. `set_*` 도구 34개의 조회 action
    52개가 모두 `READ_ACTION_USE_GET_TOOL`로 거부되고 존재하는 `get_*` 도구를 알려 주는지,
    network agent 비활성화와 활성화, port forwarding create, list, show, set, delete, Aodh
    알람의 생성, 목록, 이름과 ID로 조회, 삭제, 볼륨 attach와 detach, 백업 create, show,
    delete, 테스트 group type으로 만든 generic group의 생성, 조회, 삭제, Barbican 자체 서명
    TLS secret과 ACL 변경, container, key order(ACTIVE), Octavia flavor와 availability
    zone(profile은 openstacksdk로 생성)을 쓴 로드밸런서(ACTIVE)와 리스너, pool, 멤버,
    헬스 모니터, L7 policy와 rule, `get_load_balancer_status`, pool 하나를 조회하는
    `get_load_balancer_pools`, amphora `configure`, quota set과 reset을 확인했고, 모두 이후
    삭제했습니다.
  - 같은 작업 트리의 in-process 클라이언트로 한 프로젝트 범위 점검: 호출 39/39, 점검
    6/6. 스위치를 끈 상태에서 `get_subnets`는 `service` 프로젝트의 `lb-mgmt-subnet`을
    빼고 이름으로도 거부했으며, port는 프로젝트 안에 머물렀고, `all_projects=true` 조회
    16개는 스위치 비활성 오류를 명시적으로 반환했습니다. 스위치를 켜자 같은 16개가 성공했고
    `get_subnets`는 `lb-mgmt-subnet`을 `service` 아래 `scope.warning` 없이 나열했습니다.
  - 남은 성공 경로: resize를 확정한 뒤 남겨 둔 서버가 `instance_name` 없는
    `get_server_migrations`(Docker 서버)에 `project_id`와 함께, `all_projects=true`
    (in-process)에 `project_name`과 함께 나왔습니다. `set_users`는 비밀번호 변수를 설정한
    in-process 서버에서 사용자를 만들고 삭제했습니다. `get_secret_stores`는 점검 동안
    Barbican의 `enable_multiple_secret_stores`를 켰을 때 store를 나열했고 설정은 원래대로
    되돌렸습니다. `get_gnocchi_aggregates`는 `filters`로 리소스를 한 archive policy로
    좁혔을 때(`{"id": ...}` 또는 `{"ended_at": null}`) 성공했습니다. 추가 호출 1건은 필터를
    도구의 등호 형식이 아니라 Gnocchi 쿼리 문법으로 넘겨 실패했고 Gnocchi가 500을
    반환했습니다.
  - 고유 도구: 128/128 호출. 126개가 성공 경로를 하나 이상 통과했고, `set_server_dump`는
    문서에 적힌 미지원 결과를 반환했으며, `set_server_migration`은 오류 경로만 거쳤습니다
    (live migration과 evacuation에는 두 번째 compute 호스트가 필요). 같은 이유로
    `migration_id`를 준 `get_server_migrations`는 **Live unverified**로 남습니다.
    로드밸런서와 리스너 카운터는 트래픽 없이 반환되었고 failover는 다시 실행하지
    않았습니다. 테스트 리소스는 모두 삭제되어 없음을 확인했고, metadata agent는 다시
    활성화했으며 Barbican 설정은 복원했습니다. 이 full run은 이 리비전에 등록된 모든 도구를
    다루며, 위의 2026-11-04 snapshot은 그 리비전의 기록으로 남습니다.
- **Hibiscus live check 수정 뒤 로컬 단위 테스트 (2026-11-29, `318e7af` 기반의 커밋 전
  작업 트리):** fastmcp 4.2.2와 고정된 openstacksdk 4.24.0으로 `uv run pytest -q`를
  실행해 896/896 (100%), 실패와 skip 없음(이전 886/886). 새 테스트 10건은 아래 live
  check에서 찾은 결함을 다룹니다. `set_server_migration`과 `get_server_migrations`는
  show, abort, force_complete에서 openstacksdk에 migration ID, 서버 순으로 넘기고(이전에는
  뒤바뀜) 없는 migration ID는 각각 오류입니다. `set_floating_ip_port_forwarding` `set`은
  `external_port`를 보냅니다. 없는 port forwarding 규칙, keypair, L7 rule을 삭제하면
  성공 보고가 아니라 오류입니다(openstacksdk 삭제는 `ignore_missing=False`가 아니면 404를
  무시함). 새 테스트는 수정 전 코드에서 실패했습니다.
- **OpenStack 2026.2 전체 live check (2026-11-29 UTC, full, 같은 커밋 전 작업 트리):**
  Kolla-Ansible 23.0.0 all-in-one OpenStack 2026.2(Hibiscus, Ubuntu 24.04, KVM, compute
  호스트 1대. compute microversion 최대 2.104, block storage 3.71, Octavia amphora
  provider와 SINGLE topology), `admin` 프로젝트의 관리자 계정. 랩은 2025.1에서 막
  업그레이드한 상태였습니다. 스크립트는 작업 트리의 MCP 서버를 FastMCP 클라이언트로
  in-process 실행했고 `ALLOW_MODIFY_OPERATIONS=true`였으며, `ALLOW_CROSS_PROJECT_READ`는
  이를 켜는 구간 외에는 false였습니다. openstacksdk 4.24.0으로 최종 상태를
  폴링했습니다(상태당 900초, 로드밸런서 생성은 1,200초). 외부 네트워크가 작업 PC의 LAN과
  같아 트래픽 점검은 Floating IP로 보낸 일반 HTTP와 HTTPS 요청으로 했습니다. Streamable
  HTTP와 Docker 경로는 이번에 반복하지 않았습니다.
  - 수정 전에 실행한 `scripts/live_tool_check.py`: 등록 도구 128개, 호출 도구 119개.
    호출 257/260과 최종 상태 점검 63/63이 통과했습니다. 실패한 호출 3건은 도구 결함이
    아닙니다. `get_secret_stores`(secret store가 하나라 Barbican이 문서에 적힌 404를
    반환), `set_project` update(스크립트가 구현되지 않은 `tags`를 보냄), 없는 프로젝트
    ID에 대한 `set_load_balancer_quota` reset(Octavia는 어떤 프로젝트 ID든 받아들이는데
    스크립트는 오류를 기대함).
  - 하니스가 닿지 않는 성공 경로를 위한 두 번째 스크립트, 수정 전 첫 실행: 호출 234/236,
    최종 상태 점검 134/142. `set_*` 도구 34개의 조회 action 52개가
    `READ_ACTION_USE_GET_TOOL`로 거부되는지, network agent 비활성화와 활성화, 네트워크,
    port, Floating IP, 라우터의 Neutron QoS, 볼륨 attach와 detach, 전체·증분 백업, 복원,
    스냅샷, 이미지 업로드, 볼륨 부팅, generic volume group, Barbican secret, container,
    order, ACL, Heat nested stack과 업데이트, 스위치를 끄고 켠 cross-project 조회를
    확인했습니다. 실패 중 2건은 도구 결함이었습니다(예전 외부 포트를 유지한 port
    forwarding `set`, 없는 ID의 migration abort가 접수로 보고됨). 나머지는 스크립트(60초
    archive만 있는 metric에 300초 알람 granularity, 볼륨 QoS 연결 조회, migration 기대값,
    랩의 Heat 정책이 관리자에게 허용하는 `all_projects=true` `get_heat_stacks`)와 랩
    (업그레이드된 Octavia CA 키가 passphrase와 맞지 않아 amphora가 인증서를 받지 못하고
    로드밸런서가 `PENDING_CREATE`에 머묾. Octavia 인증서를 다시 만들고 Octavia를
    reconfigure함) 때문이었습니다.
  - 수정 뒤 targeted 재실행: 호출 139/146과 점검 91/98, 호출 57/58과 점검 43/43, 호출
    85/85와 점검 56/56. 통과 항목: port forwarding `create`(8080 포트로 HTTP), 외부 포트
    8000으로 바꾼 `set`(8000으로 HTTP, 8080은 응답 없음), `delete`와 두 번째 `delete`의
    Neutron 404, `granularity=60`인 Aodh `cpu` `rate:mean` 알람이 `ok`로 평가됨, Cinder
    QoS spec 연결과 해제, `get_server_migrations`가 resize를 ID와 함께 나열하고 `revert`와
    `confirm`이 기대한 flavor로 ACTIVE에 도달하며, 없는 ID의 show, abort, force_complete가
    서버, migration 순으로 Nova에 요청되어 오류를 반환함, keypair import, delete, 두 번째
    delete의 404, 그리고 Octavia 전체 흐름: 로드밸런서, Octavia flavor와 availability
    zone, HTTP와 `TERMINATED_HTTPS` 리스너(Barbican 자체 서명 PKCS12 secret, 인증서 CN
    확인), pool, 멤버, 헬스 모니터, L7 policy와 rule, VIP Floating IP를 통한 round-robin
    트래픽, quota set과 reset, amphora failover(56초)와 로드밸런서 failover(56초) 뒤
    트래픽, amphora `configure`, 없는 L7 rule ID 삭제의 Octavia 404, 모든 객체 삭제.
    첫 재실행의 실패 호출 7건과 실패 점검 7건(스크립트의 Octavia 구간을 끝낸 예외 1건
    포함)은 스크립트 때문이었습니다. 스크립트가 로드밸런서는 ACTIVE로 둔 채 worker 작업이
    계속 도는 amphora `configure` 바로 뒤에 amphora failover를 실행했고, 그 작업이 교체된
    amphora를 약 16분 기다리는 동안 로드밸런서 failover가 스크립트 대기 시간을 넘긴 17분
    뒤에 끝났으며, 이어진 삭제는 409로 거부되었습니다. `configure`를 두 failover 뒤로
    옮기자 흐름이 통과했습니다. 두 번째 재실행의 실패 호출은 Barbican 구간을 건너뛴 실행의
    TLS 리스너 삭제로, 리스너가 만들어지지 않은 상태였습니다.
  - 남은 성공 경로: `get_secret_stores`는 점검 동안 Barbican의
    `enable_multiple_secret_stores`를 켰을 때 store를 나열했고 설정은 원래대로
    되돌렸습니다. `set_project`는 `tags` 없이 description을 바꿨고 재조회로 확인했습니다.
  - 고유 도구: 128/128 호출. 127개가 성공 경로를 하나 이상 통과했고 `set_server_dump`는
    문서에 적힌 미지원 결과를 반환했습니다. `set_server_migration`은 `confirm`과
    `revert`가 통과했고, `migrate`, `evacuate`, `abort`, `force_complete`와
    `migration_id`를 준 `get_server_migrations`는 두 번째 compute 호스트나 진행 중인 live
    migration이 필요해 **Live unverified**로 남습니다. 이번 실행에서 2025.1과 2026.2
    사이의 API 변경으로 깨진 도구는 없었습니다. 테스트 리소스는 모두 삭제되어 없음을
    확인했고, network agent는 다시 활성화했으며 Barbican 설정은 복원했습니다. 이 full
    run은 이 리비전에 등록된 모든 도구를 다룹니다.
- **ruff 도입 뒤 로컬 단위 테스트 (2026-11-30, 커밋 `8790245`, `44c18e9`, `ba80ee6`,
  이어서 `ba80ee6` 기반의 커밋 전 작업 트리):** ruff 0.17.6을 `BLE001`을 뺀 기본
  규칙으로 `dev` extra에 추가했습니다. ruff가 보고한 죽은 코드를 지우고, 안전한 자동
  수정을 적용했으며(172개 파일의 808건), `set_image`, `set_instance`, `set_keypair`,
  `set_networks`, `set_snapshot`, `set_volume`이 리소스 상태를 읽기 전에 호출하던
  `time.sleep(2)` 10곳을 `await anyio.sleep(2)`로 바꿨습니다. 요청은 여전히 2초를
  기다리지만 그동안 이벤트 루프가 다른 요청을 처리합니다(이 도구들의 OpenStack 호출은
  여전히 이벤트 루프에서 실행됨). 단계마다 등록 도구(`ALLOW_MODIFY_OPERATIONS=true`일 때
  128개, 아닐 때 72개)와 입력 schema를 직전 커밋과 비교했고 바뀌지 않았습니다. CI 명령
  `uv run --locked --extra dev python -m pytest -q tests`로 앞의 세 단계 뒤에는 각각
  895/895, sleep 변경 뒤에는 897/897 (100%), 실패와 skip 없음. `tests/` 밖의
  `test_project_isolation.py`는 매번 1/1 통과. 새 테스트 2건은 `ba80ee6`에서
  실패했습니다. ruff는 경우마다 판단이 필요한 지적 59건을 보고합니다. 이 변경 뒤 live
  check는 실행하지 않았습니다.
- **선택 도구 파라미터에 null 허용 뒤 로컬 단위 테스트 (2026-11-30, `fbb5355` 기반의 커밋
  전 작업 트리):** `uv run --locked --extra dev python -m pytest -q tests`로 908/908
  (100%), 실패와 skip 없음(이전 897/897). `test_project_isolation.py`는 1/1.
  `set_quota`(12개), `set_project`(`enable`, `disable`), `set_server_properties`
  (`metadata`, `properties`), `set_server_backup`(`metadata`)의 파라미터 17개가 이제
  `X | None` 타입과 `null` 기본값을 가져, 명시적 `null`도 생략한 값처럼 받아들입니다.
  이전에는 FastMCP 입력 검증이 거부했습니다. 두 `metadata`와 `properties`의 기본값은 더
  이상 공유되는 `{}`나 `[]`가 아닙니다. schema 비교에서 이 파라미터들 외에는 바뀐 것이
  없었고, 읽기 전용 도구 72개의 schema는 그대로입니다. 새 테스트 11건 중 9건은
  `fbb5355`에서 실패했고, 그곳에서도 통과하는 2건은 이 파라미터 없이 도구를 호출합니다.
  ruff 지적은 0건입니다.
- **null 허용 파라미터 targeted check (2026-11-30 UTC, partial, 같은 작업 트리):**
  Kolla-Ansible 23.0.0 all-in-one OpenStack 2026.2, 관리자 계정, FastMCP in-memory
  클라이언트로 호출(JSON 인자와 원격 클라이언트와 같은 입력 검증)하고 매번 openstacksdk로
  재조회했습니다. 두 번 실행해 매번 점검 25/25가 통과했습니다. 테스트 프로젝트에서 다른
  필드를 `null`로 보낸 `cores=3`의 `set_quota`는 `cores`만 바꾸고 Cinder나 Neutron에는
  요청을 보내지 않았고, 생략한 필드는 그대로였으며, `null` 필드를 섞은 한 번의 호출로 Nova,
  Cinder, Neutron 한도가 바뀌었고, `null` 필드만 있는 호출은 변경 없이 거부됐으며,
  `cores="many"`는 여전히 거부됐고, `delete`는 기본값을 되돌렸습니다. `set_project`는
  `enable`과 `disable`이 `null`일 때 설명을 바꿨고, 프로젝트를 비활성화했다가 다시
  활성화했으며, `enable=null`은 비활성 프로젝트를 그대로 두었습니다. boolean이 아닌
  `enable`은 거부됐습니다. 임시 CirrOS 서버에서 `set_server_properties`는 다른 파라미터를
  `null`로 보내거나 생략한 채 metadata를 설정·해제하고 description을 설정했으며, 바꿀 것이
  없는 호출은 거부했습니다. `metadata`를 `null`로 보낸 경우와 생략한 경우의
  `set_server_backup`은 각각 active 백업 이미지를 만들었고, `rotation=2`로 둘 다
  남았습니다. 테스트 리소스는 모두 삭제했습니다.
- **ruff 변경 뒤 전체 live 재실행 (2026-11-30 UTC, full, 커밋 `8790245`부터 `fbb5355`까지를
  포함하는 같은 작업 트리):** 같은 랩과 in-process 클라이언트, `ALLOW_MODIFY_OPERATIONS=true`,
  openstacksdk 4.24.0, 상태당 900초. `scripts/live_tool_check.py`: 등록 도구 128개, 호출
  도구 119개, 호출 257/260과 최종 상태 점검 63/63. 실패한 호출 3건은 2026-11-29 실행과
  같은 스크립트 쪽 사례입니다(secret store가 하나인 `get_secret_stores`, 구현되지 않은
  `tags`를 보낸 `set_project`, 없는 프로젝트 ID에 대한 `set_load_balancer_quota` reset).
  성공 경로용 보조 스크립트(TLS, failover, 트래픽을 포함한 Octavia, Cinder 백업과 복원,
  Neutron QoS, port forwarding, Aodh, Heat, cross-project 조회 등 모든 구간)는 호출
  292/292와 점검 192/192가 통과했습니다. 고유 도구: 128/128 호출. 125개가 이 두 실행에서
  성공 경로를 통과했고, `set_project` update는 위 targeted check에서 통과했으며,
  `get_secret_stores`는 Barbican 다중 secret store가 필요하고(2026-11-29에 이를 켜서
  통과), `set_server_dump`는 문서에 적힌 미지원 결과를 반환했습니다. 테스트 리소스는 모두
  삭제되어 없음을 확인했습니다.
- **`set_heat_stack`에 Aodh 알람 동작 검사를 추가한 뒤 로컬 단위 테스트 (2026-11-30,
  `e3d0001` 기반의 커밋 전 작업 트리):** `uv run --locked --extra dev python -m pytest -q
  tests`로 1050/1050 (100%), 실패와 skip 없음. `test_project_isolation.py`는 1/1.
  이제 validate, create, update는 템플릿이나 `files` 항목의 `OS::Aodh::*`
  `alarm_actions`, `ok_actions`, `insufficient_data_actions`가 스케일링 정책의
  `signal_url`이나 Heat signal URL 문자열을 `trust+` 접두어 없이 쓰면 요청을 보내기 전에
  거부합니다. `alarm_url`과 heat-api-cfn URL은 `warnings` 항목과 함께 허용합니다. 새
  테스트 46건은 동작 키와 동작마다 거부되는 형식, `existing=true` update에서 `files`의
  중첩 템플릿 검사, 허용되는 형식(`str_replace`, `list_join`, 문자열로 붙인 `trust+`,
  다른 notifier, `get_param`), 경고, outputs의 `signal_url`을 다룹니다. 새 테스트를
  `e3d0001`에서 실행하지는 않았습니다. `docs/heat-autoscaling-tutorial.ko.md`의 `trust+`
  템플릿은 오류나 경고 없이 검사를 통과합니다. 변경한 파일에 대한 ruff 지적은 0건입니다.
  거부 경로는 live 클라우드에서 실행하지 않았습니다(⚠️ Live unverified).
- **모든 목록 도구에 페이지 처리를 적용한 뒤 로컬 단위 테스트 (2026-12-04,
  `fb45885` 기반의 커밋 전 작업 트리):** `uv run --locked --extra dev python -m pytest -q
  tests`로 1225/1225 (100%), 실패와 skip 없음(이전 1050/1050). `test_project_isolation.py`는
  1/1. 조회 도구 72개를 모두 분류했습니다. 54개는 `LIST_MAX_LIMIT`을 상한으로
  `limit`/`offset`에 따라 한 페이지를 반환하고 `count`, `total_count`, `limit`,
  `offset`, `has_next`, `next_offset`을 보고합니다. 2개(`get_compute_agents`,
  `get_availability_zones`)는 목록별로 `pagination` 아래에 보고합니다.
  `get_gnocchi_resources`는 같은 상한으로 marker 방식 페이지 처리를 유지합니다. 15개는
  리소스 목록을 반환하지 않습니다. `get_instance_details`와 `get_load_balancer_list`의
  `include_all`을 제거했습니다. 없앤 항목별 조회: 인스턴스 이미지는 해당 페이지에 대해서만
  이미지마다 한 번 읽고, 라우터 인터페이스 포트, 네트워크 subnet, floating IP pool의
  subnet과 floating IP는 한 번만 나열하며, 로드밸런서 pool member는 해당 페이지의
  pool에 대해서만 읽습니다. 새 `tests/test_large_listings.py`의 172건은 목록마다 리소스
  1,200개를 흉내 낸 클라우드로 페이지 크기와 필드, 모든 항목을 한 번씩 반환하는 `offset`
  순회, 그리고 SDK 기반 목록 도구 48개에 대해 리소스가 30개에서 1,200개로 늘어도
  메서드별 API 호출 수가 늘지 않는지 확인합니다. 기존 테스트 파일 8개를 새 필드와 호출
  형태에 맞게 고쳤습니다. 변경한 파일에 대한 ruff 지적은 0건입니다. 페이지 처리는 live
  클라우드에서 실행하지 않았습니다(⚠️ Live unverified).
- **목록 도구를 OpenStack API 수준에서 페이지 처리한 뒤 로컬 단위 테스트 (2026-12-04,
  `9d39270` 기반의 커밋 전 작업 트리):** `uv run --locked --extra dev python -m pytest -q
  tests`로 1433/1433 (100%), 실패와 skip 없음(이전 1225/1225).
  `test_project_isolation.py`는 1/1. 목록 도구는 `limit`, `marker`,
  `include_total_count`를 받고 `count`, `limit`, `has_next`, `next_marker`를 보고하며,
  `total_count`는 요청할 때만 보고합니다. `offset`은 제거했습니다. 도구 42개는 API에 한
  페이지(marker 다음 `limit + 1`개)를 요청합니다. 37개는 openstacksdk 목록 호출로, 5개는
  Aodh, Barbican, Gnocchi의 페이지 처리로 요청합니다. 15개는 전체 목록을 메모리에서
  나눕니다. 서버가 marker를 무시하거나(응답이 marker에 담긴 컬렉션 첫 항목으로 시작하거나
  marker 항목을 포함) 페이지 요청이 SDK 오류를 내면 그 호출은 페이지 파라미터 없이 전체를
  나열해 메모리에서 나눕니다. 페이지 처리와 관계없는 오류는 그 나열도 실패시키고
  보고됩니다. `total_count`는 도구 자체의 필터를 적용합니다.
  `tests/test_large_listings.py`의 380건은 목록마다 리소스 1,200개를 흉내 낸 클라우드로
  페이지 크기와 필드, 요청 시 `total_count`, marker를 따르는 서버와 (SDK로 페이지를 읽는
  도구 37개는) marker를 무시하는 서버와 페이지 요청이 실패하는 서버에서 `next_marker`
  순회가 모든 항목을 한 번씩 반환하는지, 이 도구들이 페이지마다 컬렉션에서 최대
  `limit + 1`개만 읽는지, 이들이 호출하는 openstacksdk proxy 메서드가 query 파라미터를
  받는지, 리소스가 30개에서 1,200개로 늘어도 메서드별 API 호출 수가 늘지 않는지
  확인합니다. 기존 테스트 파일 10개를 새 파라미터와 호출 형태(`limit=51`, `project_id`
  필터, `page`, Gnocchi `sorts`)에 맞게 고쳤습니다. `src`와 `tests`에 대한 ruff 지적은
  0건입니다.
- **live 페이지 처리와 도구 점검 (2026-12-04 UTC, 목록 도구는 전체, 같은 작업 트리):**
  Kolla 2026.2 랩, in-process 클라이언트, openstacksdk 4.26.0. *페이지 처리:*
  `LIST_MAX_LIMIT=1`로 목록 도구 57개를 `include_total_count=true`부터 모든
  `next_marker`까지 순회했습니다. 임시 리소스(keypair, 보안 그룹, server group, subnet이
  있는 네트워크, 라우터, floating IP, 스냅샷이 있는 볼륨, Heat stack, member 프로젝트 두
  개가 있는 shared 이미지, 리스너 두 개·member 두 개인 pool·rule 두 개인 L7 정책이 있는
  로드밸런서)로 랩이 허용하는 범위에서 목록마다 항목을 두 개 이상 만들었습니다. 57개 중
  56개가 반복 없이 정확히 `total_count`개를 반환했고(최대 435페이지),
  `get_secret_stores`는 Barbican 다중 secret store가 필요합니다. Barbican
  secret·container·order, Aodh 알람, Cinder backup·group·transfer는 항목이 없어 marker
  경로가 실행되지 않았습니다. 서버가 marker를 따른 경우: Nova 서버, Neutron, Cinder
  볼륨·스냅샷, Glance 이미지, Keystone domain, Gnocchi 리소스, Octavia
  리스너·member·L7 rule. 전체 나열로 대체된 경우: Nova keypair·server group, Keystone
  role·service, Octavia provider·quota, Glance 이미지 member. 첫 live 실행에서 단위
  테스트가 놓친 결함 네 가지를 찾았습니다. 서버가 `limit`을 무시할 때 SDK가 무한 반복을
  멈추는 경우(keypair, role, service, provider)와 marker를 받은 Octavia quota의 HTTP
  500을 처리하지 못했고, `Proxy.server_migrations()`는 query 파라미터를 받지 않으며,
  `total_count`가 도구가 걸러 내는 항목까지 셌고(이미지, 네트워크, subnet), 정렬하지 않은
  Gnocchi marker 페이지 처리가 리소스를 반복했습니다(124개에 127건). 모두 여기 기록한
  실행 전에 고쳤습니다. *도구:* `ALLOW_MODIFY_OPERATIONS=true`, 상태당 900 s로
  `scripts/live_tool_check.py`를 실행: 등록 도구 128개 중 119개 호출, 호출 257/260과
  최종 상태 점검 63/63. 실패한 호출 3건은 2026-11-30과 같은 스크립트 쪽 사례입니다(secret
  store가 하나인 `get_secret_stores`, 구현하지 않은 `tags`를 쓴 `set_project`, 알 수
  없는 프로젝트 ID로 한 `set_load_balancer_quota` reset). 2026-11-30의 보조 성공 경로
  스크립트는 다시 실행하지 않았습니다. 테스트 리소스는 모두 삭제되어 없음을 확인했고,
  사용자 VM 두 대는 ACTIVE를 유지했습니다.
- **라우터 게이트웨이 action 추가와 키페어 생성 거부 후 로컬 단위 테스트 (2026-12-05,
  `78fbe0a` 기반의 커밋 전 작업 트리):** `uv run --locked --extra dev python -m pytest -q
  tests`로 1447/1447 (100%), 실패와 skip 없음(이전 1433/1433).
  `test_project_isolation.py`는 1/1. 새 케이스 14개: `set_routers`의
  `set_external_gateway`를 외부 네트워크 이름과 ID로 각각 실행, `unset_external_gateway`,
  재조회로 확인되지 않은 게이트웨이 변경을 실패로 보고, 그리고 라우터를 바꾸지 않는
  거부 8건(이미 게이트웨이가 있는 라우터, 없거나 내부용이거나 이름이 모호한 외부
  네트워크, `external_network` 누락, 게이트웨이 없는 라우터의 해제, 다른 프로젝트의
  라우터, 알 수 없는 action). `set_keypair` create는 `public_key`가 없으면 Nova를
  호출하지 않고 거부하고, 키를 주면 private key 없이 결과를 반환함.
  `scripts/live_tool_check.py`는 이제 임시 라우터의 게이트웨이를 설정했다가 해제하고,
  로컬에서 생성한 public key로 키페어를 가져옵니다. 이 버전의 스크립트는 실행하지
  않았습니다. ruff는 `src`, `tests`, `scripts`에서 문제를 보고하지 않았습니다.
  게이트웨이 action과 키페어 거부는 live 클라우드에서 실행하지 않았습니다(⚠️ Live
  unverified).
- **라우터 interface action 추가 후 로컬 단위 테스트 (2026-12-05, `4727637` 기반의
  커밋 전 작업 트리):** `uv run --locked --extra dev python -m pytest -q tests`로
  1458/1458 (100%), 실패와 skip 없음(이전 1447/1447). `test_project_isolation.py`는
  1/1. `set_routers`의 새 케이스 11개: 서브넷 이름, 서브넷 ID, 포트 ID로 각각
  `add_interface`, 서브넷으로 `remove_interface`, 재조회로 확인되지 않은 interface
  변경을 실패로 보고, 그리고 라우터 interface API를 호출하지 않는 거부 6건(`subnet`과
  `port`를 둘 다 주거나 둘 다 주지 않음, 다른 프로젝트의 서브넷을 이름과 ID로 지정, 없는
  서브넷, 라우터에 없는 interface 제거). `add_interface`가 action이 되었으므로 기존 거부
  케이스 하나는 다른 알 수 없는 action 이름을 쓰도록 바꿨습니다.
  `scripts/live_tool_check.py`는 임시 서브넷에 interface를 추가했다가 제거하는 점검도
  합니다. 이 버전의 스크립트는 실행하지 않았습니다. ruff는 `src`, `tests`, `scripts`에서
  문제를 보고하지 않았습니다. interface action은 live 클라우드에서 실행하지
  않았습니다(⚠️ Live unverified).
- **Claude Code 요청문 점검 (2026-12-04 UTC, partial, `bcf88bb`):** Kolla 2026.2 랩에서 Claude Code가 MCP 서버를 호출했고, 사용자가 한국어
  다단계 요청문 하나를 실행했으며, 결과는 클라이언트의 최종 보고에서 가져왔습니다.
  요청문은 [엔드투엔드 요청문 점검](development.ko.md#엔드투엔드-요청문-점검)에 있는
  요청문의 이전 형태로, cirros 이미지를 썼습니다.
  접두어를 붙인 테스트 리소스를 단계별로 만들고 모두 삭제했으며, 클라이언트의 마지막
  조회에서 남은 리소스는 없었고 quota도 시작 시점 값으로 돌아왔습니다. 새로 추가했거나
  바뀐 경로: `set_routers`의 `set_external_gateway`와 `unset_external_gateway`,
  서브넷으로 한 `add_interface`와 `remove_interface`는 라우터를 다시 조회해 확인됐습니다.
  두 번째 게이트웨이 설정, subnet과 port 없는 `add_interface`, `public_key` 없는
  `set_keypair` create는 OpenStack을 호출하기 전에 도구가 거부했고 keypair는 만들어지지
  않았습니다. public key 가져오기는 성공했습니다. 이렇게 연결한 서브넷에서 Floating IP,
  `internal_port_id`로 만든 포트포워딩 규칙, 멤버 두 개가 ONLINE인 로드밸런서가
  동작했습니다. 같은 실행에서 인스턴스 생명주기 action, resize와 shelve, 사용 중인
  볼륨의 `force` 스냅샷과 백업, 스냅샷에서 만든 볼륨과 백업 복원, 메타데이터를 붙인 이미지
  스냅샷, L7 정책과 규칙, Barbican 키 order와 ACL, Gnocchi 측정값, `ok`에 도달한 Aodh
  알람, 그리고 클라이언트가 직접 작성해 `files`에 중첩 템플릿을 넣은 Heat 스택(네트워크,
  라우터, Octavia 로드밸런서, 데이터 볼륨을 붙인 서버의 ResourceGroup)의 생성과
  `existing=true`로 서버 1대에서 2대로 늘린 scale-out도 확인됐습니다. 클라이언트의 첫 Heat
  validate는 자신이 쓴 템플릿 문제(`OS::Octavia::HealthMonitor`의 `name` 속성)로 HTTP
  400이 났고, 수정 후 통과했습니다. 클라이언트는 요청문에서 두 번 벗어났습니다(앞 볼륨
  삭제를 재조회하기 전에 다음 볼륨 삭제를 보냈고, 대기와 이벤트 출력 읽기에 셸을
  사용함). 어느 쪽도 결과에 영향을 주지 않았습니다. interface action의 `port` 경로는
  live로 실행하지 않았습니다. 전체 도구 요약이 아닙니다.
- **단일 계정 HTTP를 stateless로 바꾼 후 로컬 단위 테스트 (2026-12-06, `982f24d` 기반의
  커밋 전 작업 트리):** `uv run pytest -q`로 1459/1459 (100%), 실패와 skip 없음. 새
  케이스는 없고, 기존 단일 계정 HTTP 케이스(Bearer 사용/미사용)가 `stateless_http=True`도
  확인합니다. 로컬 in-process 점검(`httpx.ASGITransport`, 네트워크 리스너 없음,
  OpenStack 호출 없음)으로 서버 HTTP 앱의 변경 전후를 비교했습니다. 세션 사용 시
  2025-06-18 클라이언트는 `Mcp-Session-Id`를 받았고, 세션 ID 없이 400, 오래된 세션 ID로
  404를 받았습니다. stateless에서는 세션 ID를 받지 않았고 두 경우 모두 200과 도구 72개를
  받았습니다. fastmcp 클라이언트는 두 모드 모두 `2026-07-28`로 합의하고 도구 72개를
  조회했습니다.
- **Docker Compose stateless HTTP 점검 (2026-12-05, partial, 같은 작업 트리, 사용자가
  실행):** 로컬에서 빌드한 이미지 `call518/mcp-server-openstack-ops:1.0.7`(fastmcp
  4.2.6, mcp 2.3.0)과 `call518/mcpo-proxy-openstack-ops:1.0.5`(mcpo 0.0.20, mcp
  1.30.0), 단일 계정, 결과는 컨테이너 로그에서 확인했습니다. 서버는 `streamable-http`
  (stateless)로 시작했고 세션 ID를 발급하지 않았습니다. MCPO는 `2025-11-25`로 합의해
  연결했고, OpenWebUI는 MCPO의 OpenAPI 스키마를 읽었습니다. MCPO를 통한 `get_flavors`는
  200을 반환했고, `mcp-server`만 재시작한 뒤 MCPO를 그대로 두고 다시 연결하지 않은
  상태에서 `get_instance`가 200을 반환했으며 서버는 OpenStack에 연결했습니다. 404나
  `Session terminated`는 나타나지 않았습니다. OpenWebUI의 직접 MCP 연결과 Claude
  Code는 확인하지 않았습니다.
- **`get_instance` 설명 수정 후 로컬 단위 테스트 (2026-12-06, `89db4c4` 기반의 커밋 전
  작업 트리):** `uv run pytest -q`로 1460/1460 (100%), 실패와 skip 없음(이전
  1459/1459). 새 케이스 1개: `get_instance`에는 `all_projects` 파라미터가 없으므로, 설명이
  다른 인스턴스 도구를 통합한다고 주장하지 않고, 현재 프로젝트만 조회한다고 밝히며,
  다른 프로젝트 조회에는 `get_instance_details`, `get_instances_by_status`,
  `search_instances`를 안내하는지 확인합니다. 이전 설명에서는 이 케이스가 실패했습니다.
  설명과 사용 가이드만 바뀌었고 도구 동작은 그대로이며 live 점검은 하지 않았습니다.
- **읽기 전용 annotation 추가와 읽기 도구 설명 개정 후 로컬 단위 테스트 (2026-12-06,
  `9b549e6` 기반의 커밋 전 작업 트리):** `uv run pytest -q`로 1460/1460 (100%), 실패와
  skip 없음. 새 케이스는 없고, `ALLOW_MODIFY_OPERATIONS`를 끈 상태와 켠 상태로 실행하는
  기존 등록 케이스가 `get_*`, `search_*` 도구 72개 모두에 `readOnlyHint: true`가 붙고
  어떤 `set_*` 도구도 이를 주장하지 않는지도 확인합니다. annotation을 붙이기 전에, 공유
  `set_*` 서비스 함수를 호출하는 모든 `get_*` 도구가 고정된 읽기 action(`list`, `show`,
  `associations`, `stats`, `status`)만 넘기고 그 분기가 GET 또는 find 호출만 하는지
  점검했습니다. 읽기 도구 설명 29개(Glama가 C로 평가한 14개, B로 평가한 12개, 그리고
  `get_load_balancer_list`, `get_load_balancer_details`, `get_load_balancer_status`)를 언제 쓰는지와 그 밖의 경우 쓸 형제 도구를 밝히도록
  고쳤고, 설명에 나오는 도구 이름은 모두 등록된 도구입니다. 읽기 도구 설명 2개는 언급한
  `set_*` 도구가 `ALLOW_MODIFY_OPERATIONS=true`일 때만 존재한다고 밝힙니다. ruff는 변경
  파일에서 문제를 보고하지 않았습니다. 설명과 annotation만 바뀌었고 도구 동작은 그대로이며
  live 점검은 하지 않았습니다. Glama TDQS 점수는 다시 측정하지 않았습니다.
- **Rally 리포트 도구 추가 후 로컬 단위 테스트 (2026-12-07, `133f560` 기반의 커밋 전
  작업 트리):** `uv run pytest -q`로 1517/1517 (100%), 실패와 skip 없음(이전
  1460/1460). `tests/test_rally_reports.py`의 새 케이스 57개가 목록과 페이지 처리,
  경로, URL, 숨김 파일과 링크 파일 거부, 크기 제한, JSON 우선 선택, HTML 파싱,
  workload 키, 오류 묶기와 cloud / task_or_client / unknown 추정(heuristic), 필터,
  baseline 비교, 자격 증명 가리기, 출력 줄이기, `RALLY_REPORT_DIR`이 있을 때만 등록되는
  동작(하위 프로세스에서 확인)을 다룹니다. 기존 등록 테스트는 `RALLY_REPORT_DIR`을
  빈 값으로 두므로 도구 수 72개가 그대로이고, 페이지 처리 분류 테스트에는 두 도구를
  추가했습니다. ruff는 문제를 보고하지 않았고, `mcpb validate`는 manifest
  스키마를 통과했으며 빌드 때 복사되는 `icon.png`가 없다는 것만 보고했습니다.
- **Rally 리포트 도구 targeted check (2026-12-07, targeted, 같은 작업 트리):**
  `RALLY_REPORT_DIR`을 Kolla 랩의 Rally 5.2.0 task 리포트 두 개(각각 JSON과 HTML)의
  복사본, HTML만 있는 복사본 하나, 심볼릭 링크, Rally가 아닌 JSON 파일이 있는
  디렉터리로 설정한 in-process MCP 클라이언트로 점검했습니다. OpenStack API는 호출하지
  않았습니다. 도구 74개가 등록되었고 두 Rally 도구에는 `readOnlyHint: true`가
  붙었습니다. `get_rally_report_list`는 리포트 3개를 나열하고 링크와 Rally가 아닌 파일은
  건너뛰었습니다. `limit=2`로는 리포트 2개, `has_next`, `total_count` 3을 반환했고
  다음 페이지에서 세 번째를 반환했습니다. `get_rally_report_analysis`는 JSON(우선)과 HTML
  형식을 분석했고, 실패한 workload(5개)와 서비스 하나로 걸러 보았고, workload 하나의
  상세를 보였고, 두 실행을 비교했습니다(새로 통과 5개, 새로 실패 없음). 경로, URL,
  Rally가 아닌 파일은 각각 `INVALID_REPORT_NAME`, `INVALID_REPORT_NAME`,
  `REPORT_FORMAT_UNRECOGNIZED`를 반환했습니다. Docker Compose 마운트, `.mcpb` 디렉터리
  항목, 외부 MCP 클라이언트는 점검하지 않았습니다.
- **선택 번들 경로 항목에 빈 기본값을 준 후 로컬 단위 테스트 (2026-12-07,
  `59d3a75` 기반의 커밋 전 작업 트리):** `uv run pytest -q`로 1518/1518 (100%), 실패와
  skip 없음(이전 1517/1517). `.mcpb` 항목 `os_cacert`와 `rally_report_dir`에는 기본값이
  없었습니다. 저장된 값 없이 `@anthropic-ai/mcpb` 2.1.2의 `getMcpConfigForManifest`로
  처리하면 치환되지 않은 문자열 `${user_config.rally_report_dir}`와
  `${user_config.os_cacert}`가 `RALLY_REPORT_DIR`와 `OS_CACERT`로 전달되었습니다. 그
  `RALLY_REPORT_DIR`로는 in-process MCP 클라이언트에서 두 Rally 도구가 등록되었고
  `get_rally_report_list`가 `RALLY_REPORT_DIR_UNAVAILABLE`을 반환했습니다.
  `OS_AUTH_PROTOCOL=https`에서는 그 문자열이 CA 경로로 쓰입니다. 이제 두 항목의 기본값은
  `""`이며, 같은 함수가 빈 값을 전달하고 고른 디렉터리는 그대로 전달합니다. 새 케이스
  1개는 모든 선택 항목에 기본값이 있는지 확인합니다. `mcpb validate`는 manifest 스키마를
  통과했습니다. Claude Desktop 자체에서는 점검하지 않았습니다.
- **Rally 리포트 설정의 Claude Desktop 점검 (2026-12-07, partial, `aa3e1f9`로 빌드한
  `.mcpb` 5.1.5, 사용자가 수행):** **Rally report directory**를 비우면
  `get_rally_report_list`와 `get_rally_report_analysis`가 목록에 없었습니다. Rally
  리포트 디렉터리를 고르고 Claude Desktop을 다시 시작하자 두 도구가 목록에 나타나 결과를
  반환했습니다. **Max Rally report size**를 1000으로 두자 분석이 1000바이트 제한과 함께
  `REPORT_TOO_LARGE`를 반환했으므로, 이 항목 값은 서버에 전달됩니다. 이 항목에는
  67108864가 표시되었으며, 새 설치였는지 업데이트였는지는 기록되지 않았습니다. 사용자는
  빈 기본값이 없는 5.1.4도 비교했으며, Rally 리포트 디렉터리를 비웠을 때의 문제가
  5.1.5에서 고쳐졌다고 보고했습니다. Docker Compose 마운트는 점검하지 않았습니다.
- **Claude Code `uvx` 등록 점검 (2027-01-02, partial, PyPI 릴리스 5.2.1):** Linux의
  Claude Code 2.1.358과 임시 설정 디렉터리로 점검했습니다. 문서의 `claude mcp add`
  명령은 변수 10개(README)와 26개(Claude Code 가이드)를 가진 stdio 서버로 저장되었고,
  `OS_PASSWORD`는 `${OS_PASSWORD}` 문자열로 저장되었습니다. 자기 환경을 기록하는 대역
  서버로 확인한 결과, Claude Code는 export된 `OS_PASSWORD` 값을 전달했고 export하지
  않으면 치환되지 않은 문자열을 전달했습니다. Claude Code가 아닌 MCP 클라이언트로 저장된
  변수 26개와 더미 비밀번호를 써서 실제 서버를 시작하자 도구 72개를 나열했고 `set_*`
  도구는 없었습니다. 접근 가능한 OpenStack이 없어 `get_instance`는 연결 오류를
  반환했으며, OpenStack까지의 경로는 **Live unverified**입니다. `OS_AUTH_PORT`가 없어도
  서버는 연결되었지만 `get_instance`는 `Missing required OpenStack environment variables`로
  실패했습니다. `--python 3.12`가 없으면 uv 0.13.10은 패키지 요구 범위
  `>=3.12,<3.13`을 벗어난 설치된 Python 3.15.1로 실행했고, 서버는 그래도
  시작되었습니다. 비밀번호 입력 명령은 bash와 zsh에서 확인했습니다. Claude Code 세션
  안에서 실제 서버의 연결과 Windows 셸은 점검하지 않았습니다. 문서만 바꾸었으므로 단위
  테스트는 다시 실행하지 않았습니다.
- **`--python 3.12`를 넣은 `uvx` 예시 (2027-01-02, partial, PyPI 릴리스 5.2.1):** MCP
  클라이언트로 Claude Desktop 방법 2와 Codex 방법 1 예시의 명령, 인자, `env`를 써서 서버를
  시작했고, 각각 도구 72개를 나열했습니다. OpenStack API는 호출하지 않았고, Claude
  Desktop과 Codex 자체에서는 점검하지 않았습니다. Claude Code 가이드의 Bearer 토큰 입력
  명령은 bash와 zsh에서 확인했습니다. `scripts/run-mcp-inspector-pypi.sh`도 같은 옵션을
  쓰도록 바꾸었으며 구문만 점검했습니다.
