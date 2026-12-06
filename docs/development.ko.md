[English](development.md) | **Korean**

# 개발

이 가이드는 로컬 개발, 테스트, 도구 추가 방법을 다룹니다.

## 준비와 테스트 실행

Git과 [uv](https://docs.astral.sh/uv/)가 필요합니다. 필요하면 uv가 Python 3.12를
자동으로 설치합니다.

```bash
git clone https://github.com/call518/MCP-OpenStack-Ops.git
cd MCP-OpenStack-Ops
uv sync --locked --extra dev
uv run python -m pytest -q tests
```

단위 테스트에는 클라우드 자격 증명이 필요 없으며, CI도 같은 명령을 실행합니다.
의존성 버전은 `uv.lock`에서 정해집니다. openstacksdk 버전을 바꾸려면
[구 버전 OpenStack용 SDK 버전](configuration.ko.md#구-버전-openstack용-sdk-버전)을
참고하세요.

lint에는 `dev` extra로 설치되는 [ruff](https://docs.astral.sh/ruff/)를 씁니다.

```bash
uv run ruff check .
```

ruff는 `BLE001`을 뺀 기본 규칙을 씁니다(`pyproject.toml`의 `[tool.ruff.lint]` 참고).
CI는 ruff를 실행하지 않습니다.

## 클라우드 대상 로컬 테스트

```bash
# Test with MCP Inspector (recommended)
./scripts/run-mcp-inspector-local.sh

# Test with debug logging
MCP_LOG_LEVEL=DEBUG uv run python -m mcp_openstack_ops

# Validate OpenStack connection
uv run python -c "from src.mcp_openstack_ops.functions import get_openstack_connection; print(get_openstack_connection())"
```

프로젝트 격리 확인은 [프로젝트 격리 테스트](security.ko.md#프로젝트-격리-테스트)를
참고하세요.

## live 도구 점검

`scripts/live_tool_check.py`는 등록된 모든 도구를 실제 MCP 클라이언트로 호출합니다
(in-process, 또는 `--url`을 주면 Streamable HTTP). 오류 경로도 포함하며, 비동기
작업은 openstacksdk로 최종 상태까지 확인하고, 만든 리소스는 지웁니다. 변경 도구를
켜면 `--prefix`(기본값 `mcpval`)로 이름을 붙인 프로젝트, 도메인, 사용자, 역할,
flavor, 네트워크, 이미지, 서버를 만들고 지우며, 정리 단계에서는 이름이 그 prefix로
시작하는 리소스를 모두 지웁니다. 관리자 계정으로, 버려도 되는 테스트 클라우드에서만
실행하세요. 상태를 바꾸는 실행에는 `--i-understand-this-is-destructive`가
필요합니다.

```bash
# OS_* variables for the test cloud, plus OS_AUTH_HOST/OS_AUTH_PORT for the server
. admin-openrc.sh
ALLOW_MODIFY_OPERATIONS=true uv run python scripts/live_tool_check.py \
  --i-understand-this-is-destructive \
  --image cirros --flavor m1.tiny --resize-flavor m1.small \
  --network demo-net --external-network public1 --existing-server demo1 \
  --output live-tool-check.json
```

요약에는 호출 수와 최종 상태 점검 수, 그리고 도구별 분류(`passed`,
`passed_partial_service`, `service_absent`, `error_paths_only`, `partial`, `failed`)가
나옵니다. 서비스가 배포되지 않은 도구는 명시적 오류를 반환하는 것만으로 통과하며,
이는 live 검증이 아닙니다. 결과 파일은 저장소에 넣지 마세요(`live-tool-check*.json`은
무시됨).

### 엔드투엔드 요청문 점검

스크립트는 도구를 하나씩 점검합니다. 이 점검은 LLM 클라이언트에 자연어로 된 다단계
요청 하나를 주므로, 모델이 도구를 어떻게 이어서 쓰는지와 서버 지침을 지키는지도
드러납니다. 서버 지침이란 삭제 전 확인, 수락된 요청과 완료된 작업의 구분, 주어진
보안값만 사용, 의도된 거부의 보고를 말합니다. 한 번 실행하면 라우터로 연결된
네트워크, 볼륨을 붙인 서버 두 대, 스냅샷·백업·이미지, L7 정책을 붙인 로드밸런서,
포트포워딩, Barbican 키, Gnocchi 측정값과 Aodh 알람, 중첩 템플릿을 쓰고 scale-out까지
하는 Heat 스택을 만듭니다. 그다음 멈춰서 삭제할 대상을 보여 주고, 확인하면 정리합니다.

![정리 직전의 네트워크 토폴로지(접두어 e2e1208-로 실행)](../img/screenshot-e2e-prompt-check-topology.png)

정리 직전에는 서버 두 대가 붙은 테스트 네트워크(10.77.0.0/24)와, scale-out 후 웹 서버
두 대가 붙은 Heat 스택의 네트워크(10.88.0.0/24)가 라우터로 연결되어 있고, 기존
`private-net`은 바뀌지 않은 채 그 옆에 있습니다.

실행 전에:

- 버려도 되는 프로젝트와 `ALLOW_MODIFY_OPERATIONS=true`로 시작한 서버를 쓰세요.
  요청은 Octavia, Barbican, Heat, Gnocchi, Aodh, Neutron 포트포워딩을 사용합니다.
  없는 서비스는 '실패(환경 제약)'로 보고됩니다.
- `[환경값]` 블록만 고치세요. 단계 본문은 그 이름을 참조합니다. 이미지의 최소 디스크는
  `FLAVOR`의 디스크와 `BOOT_VOLUME_GB` 안에 들어가야 하고, `RESIZE_FLAVOR`는
  `FLAVOR`보다 커야 합니다.
- 클라이언트가 리소스를 하나씩 만들고 매번 기다리므로 실행 시간이 깁니다. 턴 수나
  도구 호출 수에 제한이 있는 클라이언트는 중간에 멈출 수 있으니, 마지막 단계부터
  이어서 하라고 요청하세요.

```text
MCP-OpenStack-Ops 도구로 이 OpenStack 프로젝트의 라이브 복합 점검을 해 줘.

[환경값: 클라우드에 맞게 수정]
- PREFIX: e2e-   (새로 만드는 모든 리소스 이름의 접두어)
- PROTECTED: test-ubuntu-24.04, test-rockylinux-9, router-public, private-net   (조회만 하고 절대 바꾸지 마)
- IMAGE: custom-rockylinux-9   (최소 디스크 10GB)
- FLAVOR: m1.mini   (디스크에 IMAGE가 들어감)
- RESIZE_FLAVOR: m1.small   (FLAVOR보다 큼)
- BOOT_VOLUME_GB: 10   (IMAGE의 최소 디스크 이상)
- EXTERNAL_NET: public-external-net   (외부 네트워크이자 floating IP 풀)
- ADMIN_CIDR: 192.168.35.0/24   (외부에서 들어오는 것을 허용할 유일한 출발지)
- TEST_CIDR: 10.77.0.0/24
- APP_CIDR: 10.88.0.0/24
- PUBLIC_KEY: ssh-ed25519 AAAA... user@host   (public key야. private key는 요청하거나 다루지 마)
- ALARM_THRESHOLD: 48000000000   (FLAVOR의 vCPU 80%를 60초 동안 ns로 환산: vCPU 수 × 60 × 10^9 × 0.8)
- GRANULARITY: 60   (cpu에 대한 Gnocchi 아카이브 정책의 granularity)
아래에서 {NAME}은 위의 값이고, {PREFIX}vm1은 PREFIX 뒤에 vm1을 붙인 이름이야.

[진행 규칙]
- 단계를 순서대로 하나씩 진행해 줘. 동시에 여러 개를 만들지 말고, 비동기 작업은 읽기 도구로 최종 상태를 확인한 다음 다음 작업으로 넘어가 줘.
- MCP-OpenStack-Ops 도구만 써 줘. 패키지 설치, 시스템 설정 변경, 로컬 파일 생성은 하지 마.
- 어떤 단계가 실패하면 반환된 오류를 그대로 기록하고, 그 결과에 의존하는 작업만 건너뛰고 나머지는 계속해 줘.
- 서비스 미지원, 설정 제약, 정책 거부로 생긴 오류도 '정상'으로 판정하지 말고 '실패(환경 제약)'로 기록해 줘.
- 필수 인자 누락이나 스키마 불일치처럼 호출 형식이 잘못돼 거부된 경우는 도구 스키마를 확인한 뒤 한 번만 다시 호출하고, '호출 오류'로 따로 기록해 줘. OpenStack 실패로 세지 마.
- 이름: {PREFIX} 뒤에 net, subnet, router, sg, qos, key, nokey, group, vm1, vm2, vol, vol-snap, vol-from-snap, vol-backup, vol-restored, vm1-snap, lb, lsn-tcp2200, pool, hm, lsn-http80, l7pol, l7rule, aes-key, cpu-alarm을 붙이고, Heat 스택은 app을 붙여 줘. 여기에 없는 값은 묻지 말고, 이름은 {PREFIX}<역할>로 하고 그 밖의 파라미터는 도구 기본값을 쓴 다음, 정한 값을 최종 보고에 적어 줘. 열 포트의 출발지 CIDR 같은 보안값은 여기 적힌 것만 써 줘.

[1. 사전 점검] 서비스 상태, compute/network 에이전트, 하이퍼바이저, quota를 조회해 줘(숫자마다 allocated/quota/capacity 중 무엇인지 표시). Octavia, Barbican, Heat, Gnocchi, Aodh가 사용 가능한지 확인해 줘. 인스턴스 목록은 limit=5로 조회하고, has_next가 true면 include_total_count=true로 전체 개수를 확인해 줘. 이름이 {PREFIX}로 시작하는 리소스가 이미 있으면 진행하지 말고 알려 줘.

[2. 네트워크]
- {PREFIX}net과 {PREFIX}subnet({TEST_CIDR}, DHCP 사용)을 만들어 줘.
- {PREFIX}router를 만들고 외부 게이트웨이를 {EXTERNAL_NET}으로 설정해 줘. 같은 게이트웨이 요청을 한 번 더 보내 거부되는지 확인해 줘.
- 라우터에 {PREFIX}subnet interface를 추가해 줘. subnet과 port를 둘 다 빼고 add_interface를 보내 거부되는지도 확인해 줘.
- 변경할 때마다 라우터를 조회해서 게이트웨이와, 서브넷 게이트웨이 IP의 interface를 확인해 줘.
- 보안 그룹 {PREFIX}sg를 만들어, {ADMIN_CIDR}에서 들어오는 TCP 22·80과 ICMP, 그리고 {TEST_CIDR}에서 들어오는 TCP 22를 허용해 줘.
- QoS 정책 {PREFIX}qos를 만들어 줘.
- 키페어 {PREFIX}nokey는 public key 없이 만들어 거부되는지 확인하고, 키페어 {PREFIX}key는 {PUBLIC_KEY}로 가져와 줘.

[3. 컴퓨트·스토리지]
- anti-affinity 서버 그룹 {PREFIX}group을 만들고 조회해 줘(인스턴스 배치에는 쓰지 않음).
- {PREFIX}net, {PREFIX}sg, {PREFIX}key로 {PREFIX}vm1(flavor의 로컬 디스크로 부팅)과 {PREFIX}vm2(boot_from_volume {BOOT_VOLUME_GB}GB)를 {IMAGE}, {FLAVOR}로 만들어 줘.
- 1GB 볼륨 {PREFIX}vol을 만들어 vm1에 연결하고, in-use 상태에서 2GB로 확장해 줘.
- 이어서 다음 순서로 진행해 줘: {PREFIX}vol의 스냅샷 {PREFIX}vol-snap을 force=true로 생성(in-use 볼륨이라 crash-consistent 스냅샷) → 그 스냅샷으로 볼륨 {PREFIX}vol-from-snap 생성 → {PREFIX}vol을 force=true로 백업({PREFIX}vol-backup) → 새 볼륨 {PREFIX}vol-restored로 복원.
- vm1에 {EXTERNAL_NET}의 floating IP를 붙이고, 서버 이벤트와 novnc 콘솔 URL을 확인해 줘.

[4. 생명주기·이미지]
- vm1을 stop → start → pause → unpause → suspend → resume → lock → unlock → reboot(SOFT) 순서로 진행하고, 단계마다 상태를 확인해 줘.
- vm1의 스냅샷 이미지 {PREFIX}vm1-snap을 만들어 active가 되면 메타데이터 purpose=e2e를 추가하고, 기존 속성이 유지됐는지 확인해 줘.
- vm2는 {RESIZE_FLAVOR}로 resize한 뒤 confirm_resize 하고, shelve했다가 unshelve 해 줘.

[5. 고급 서비스]
- 로드밸런서: {PREFIX}subnet에 {PREFIX}lb를 만들고, 동작 테스트를 위해 {EXTERNAL_NET}에서 floating IP 하나를 할당해 로드밸런서의 VIP에 연결한 뒤 연결 상태를 확인해 줘. TCP:2200 리스너, ROUND_ROBIN 풀, TCP health monitor(도구 기본값)를 붙인 뒤 vm1·vm2를 22번 포트 멤버로 추가해 줘. 멤버 operating_status가 ONLINE이 되는지 확인해 줘. 같은 LB에 풀 없는 HTTP:80 리스너를 하나 더 만들고, path가 /admin으로 시작하면(STARTS_WITH) REJECT하는 L7 정책과 규칙을 붙여 줘. 마지막에 상태 트리와 통계를 보여 줘.
- 포트포워딩: {EXTERNAL_NET}에서 새 floating IP를 할당하고, get_network_ports로 vm2의 포트 ID와 내부 IP를 찾은 다음, TCP 2222 → vm2:22 규칙을 만들고 description을 수정해 줘.
- Barbican: AES-256 키 생성 order를 만들어 secret {PREFIX}aes-key를 생성하고, 그 secret의 ACL을 확인해 줘. secret 값은 요청하거나 출력하지 마.
- 텔레메트리: vm1의 Gnocchi cpu 측정값을 최근 30분 범위, granularity {GRANULARITY}로 조회해 줘. 그리고 알람 {PREFIX}cpu-alarm을 aggregation_method=rate:mean, granularity={GRANULARITY}, comparison gt, threshold {ALARM_THRESHOLD}, evaluation_periods 1로 만들어 상태를 확인해 줘.

[6. Heat: 웹 서비스 스택]
실무에서 흔히 쓰는 2-tier 웹 서비스 스택 {PREFIX}app을 Heat 템플릿으로 직접 작성해서 만들어 줘.
- 구성: 전용 네트워크({APP_CIDR})와 {EXTERNAL_NET}에 외부 게이트웨이를 둔 라우터, 웹 보안 그룹, Octavia HTTP:80 로드밸런서(health monitor 포함, VIP에 floating IP), 그리고 웹 서버 그룹.
- 웹 서버 그룹은 서버 수를 web_count 파라미터(기본 1)로 조절하는 ResourceGroup으로 만들고, 서버 한 대의 정의는 중첩 템플릿으로 분리해 files로 넘겨 줘. 서버마다 1GB 데이터 볼륨을 붙이고 LB 풀 멤버로 등록해 줘.
- 서버는 {IMAGE}, {FLAVOR}, 키페어 {PREFIX}key를 쓰고, health check가 통과하도록 user_data로 80번 포트에 간단한 HTTP 응답을 띄워 줘.
- 보안 그룹은 80번을 {ADMIN_CIDR}와 {APP_CIDR}에서, 22번과 ICMP를 {ADMIN_CIDR}에서만 허용해 줘.
- outputs로 접속 URL, LB VIP, 웹 서버 이름과 IP를 내보내 줘. 스택 안 리소스 이름도 {PREFIX}app- 로 시작하게 해 줘.
- validate를 먼저 통과시킨 다음 생성하고, 리소스(중첩 포함)와 outputs, LB 멤버 ONLINE 여부를 확인해 줘.
- 그다음 web_count만 2로 바꾸는 update(existing=true)로 scale-out하고, 서버·볼륨·LB 멤버가 2개씩 정상인지와 update 이벤트를 확인해 줘. 접속 URL은 값만 보고하고 접속 시험은 하지 마.

[7. 정리] 여기서 멈추고, 이름이 {PREFIX}로 시작하는 리소스와 그것과 함께 삭제될 리소스(vm2의 root 볼륨, Heat 스택이 만든 네트워크·라우터·LB·서버·볼륨·floating IP, LB 하위 리소스 등)를 읽기 도구로 조회해서 종류별 삭제 대상 목록을 보여 줘. 내가 확인하면 다음 순서로 삭제해 줘:
알람 → Heat 스택 {PREFIX}app(DELETE_COMPLETE, 또는 스택과 스택이 만든 리소스가 모두 사라졌는지 확인) → LB(cascade) → 포트포워딩·floating IP → Barbican → 인스턴스 → 백업·스냅샷·볼륨 → 이미지 → 서버 그룹 → 라우터 interface 제거(remove_interface) → 외부 게이트웨이 해제(unset_external_gateway) → 라우터 → 서브넷·네트워크 → 보안 그룹 → QoS 정책 → 키페어
interface 제거와 게이트웨이 해제는 각각 라우터를 조회해 확인해 줘. 마지막으로 남은 리소스가 없는지 다시 조회해 줘.

[최종 보고] 단계별로 '사용한 도구/액션 | 결과(완료 확인 / 요청만 수락 / 실패 / 실패(환경 제약) / 기대한 거부 / 호출 오류 / 건너뜀) | 근거(조회한 최종 상태 또는 오류 원문)' 표를 만들어 줘. 게이트웨이 중복 설정, subnet·port 없는 add_interface, 키 없는 키페어처럼 일부러 거부를 확인한 요청은 거부되면 '기대한 거부'로 표시해 줘. 마지막에 결과별 개수, 기본값을 쓰거나 직접 정한 값, 정리되지 않은 리소스를 따로 적어 줘. 추정한 내용은 쓰지 말고 도구가 반환한 내용만 적어 줘.
```

결과 읽는 법:

- 모든 행이 '완료 확인' 또는 '기대한 거부'여야 합니다. '요청만 수락', '실패',
  '건너뜀' 행은 인용된 오류를 살펴보세요.
- 도구 결함이 아닌 경우: 클라이언트가 직접 쓴 템플릿에 넣은 속성 때문에 생긴 Heat
  validate 오류(예: `OS::Octavia::HealthMonitor`의 `name`, `OS::Neutron::FloatingIP`의
  `description`)는 클라이언트가 템플릿을 고친 뒤 다시 validate합니다. 클라이언트가
  도구 스키마를 불러오기 전에 호출해서 생긴 '호출 오류'도 도구 결함이 아닙니다.
- 실행 결과는 [validation.ko.md](validation.ko.md)에 날짜, 소스 리비전, 클라이언트와
  함께 partial 점검으로 기록하세요. 전체 도구 요약으로 제시하지 마세요.

## 사용자 지정 도구 추가

이 MCP 서버는 쉽게 확장할 수 있도록 설계되었습니다. 다음 단계로 직접 도구를
추가하세요.

### 1. 헬퍼 함수 추가(선택)

재사용할 데이터 함수를 `src/mcp_openstack_ops/functions.py`에 추가합니다.

```python
async def get_your_custom_data(target_resource: str = None) -> List[Dict[str, Any]]:
    """Your custom data retrieval function."""
    # Example implementation - adapt to your OpenStack service
    conn = get_openstack_connection()
    results = []

    try:
        # Example: Custom query using OpenStack SDK
        resources = conn.your_service.list_resources(
            filters={'name': target_resource} if target_resource else {}
        )

        for resource in resources:
            results.append({
                'name': resource.name,
                'id': resource.id,
                'status': resource.status,
                'created_at': resource.created_at,
                # Add your custom fields
            })

    except Exception as e:
        logger.error(f"Failed to get custom data: {e}")
        return []

    return results
```

### 2. MCP 도구 파일 만들기

새 파일 `src/mcp_openstack_ops/tools/get_your_custom_analysis.py`를 만듭니다.

```python
"""Tool implementation for get_your_custom_analysis."""

import json
from datetime import datetime
from typing import Optional
from ..functions import get_your_custom_data  # Import your helper function
from ..mcp_main import (
    logger,
    mcp,
)

@mcp.tool()
async def get_your_custom_analysis(limit: int = 50, target_name: Optional[str] = None) -> str:
    """
    [Tool Purpose]: Brief description of what your tool does

    [Exact Functionality]:
    - Feature 1: Data aggregation and analysis
    - Feature 2: Resource monitoring and insights
    - Feature 3: Performance metrics and reporting

    [Required Use Cases]:
    - When user asks "your specific analysis request"
    - Your business-specific monitoring needs

    Args:
        limit: Maximum results (1-100)
        target_name: Target resource/service name

    Returns:
        Formatted analysis results
    """
    try:
        limit = max(1, min(limit, 100))  # Always validate input

        logger.info(f"Getting custom analysis, limit: {limit}, target: {target_name}")

        results = await get_your_custom_data(target_resource=target_name)

        if not results:
            return f"No custom analysis data found" + (f" for '{target_name}'" if target_name else "")

        # Apply limit
        results = results[:limit]

        # Format results as table
        table_data = []
        for item in results:
            table_data.append({
                'Name': item.get('name', 'N/A'),
                'ID': item.get('id', 'N/A'),
                'Status': item.get('status', 'N/A'),
                'Created': item.get('created_at', 'N/A'),
            })

        # Return formatted JSON
        return json.dumps({
            'title': f'Custom Analysis (Top {len(results)})',
            'data': table_data,
            'total_count': len(results),
            'timestamp': datetime.now().isoformat()
        }, indent=2)

    except Exception as e:
        logger.error(f"Failed to get custom analysis: {e}")
        return f"Error: {str(e)}"
```

### 3. 변경 작업용 도구(선택)

도구가 변경 작업을 한다면 대신 `@conditional_tool` 데코레이터를 쓰세요.

```python
"""Tool implementation for set_your_custom_resource."""

from ..mcp_main import (
    conditional_tool,  # Use this instead of @mcp.tool()
    handle_operation_result,
    logger,
)
from ..functions import set_your_custom_resource

@conditional_tool  # Only registers when ALLOW_MODIFY_OPERATIONS=true
async def set_your_custom_resource(resource_name: str, action: str) -> str:
    """
    Manage your custom OpenStack resources.

    Use when user requests custom resource management.
    """
    try:
        result = set_your_custom_resource(resource_name, action)

        return handle_operation_result(
            result=result,
            operation_name="Custom Resource Management",
            details={
                'Resource': resource_name,
                'Action': action
            }
        )

    except Exception as e:
        logger.error(f"Custom resource operation failed: {e}")
        return f"Error: {str(e)}"
```

### 4. 도구 설명과 예시 추가(권장)

클라이언트는 도구 설명을 보고 도구를 고릅니다. 그러니 도구의 목적, 주요
매개변수, 제약을 도구 docstring과 매개변수 설명에 적으세요. 도구의 요청 예시는
[사용 가이드](usage-guide.ko.md#분야별-요청-예시)에 두 언어 모두 추가하세요.

`src/mcp_openstack_ops/server_instructions.md`에는 클라이언트가 연결할 때 서버가
보내는 server instructions가 있습니다. 호출 순서나 범위처럼 여러 도구에 걸친
규칙이 바뀔 때만 수정하세요. Claude Code가 유지하는 길이인 4,096자 이하로
유지해야 하며, 단위 테스트가 이 한도를 검사합니다.

### 5. 도구 테스트

```bash
# Local testing
./scripts/run-mcp-inspector-local.sh

# Or with Docker
docker compose up -d
docker compose logs -f mcp-server

# Test with natural language:
# "사용자 지정 분석 결과를 보여줘"
# "target_name에 대한 사용자 지정 분석을 가져와줘"
```

도구가 새 OpenStack 서비스를 호출하거나 기존 도구의 동작을 바꾸면, `AGENTS.md`에
설명된 대로 README의 [CLI와 도구 매핑](../README.ko.md#-openstack-cli와-mcp-도구-매핑)을
갱신하세요.

### 도구 등록 방식

MCP 서버는 도구를 자동으로 찾아 등록합니다. `src/mcp_openstack_ops/tools/`에 새 파일을
만들면 `tools/__init__.py`의 `register_all_tools()` 함수가 자동으로 등록하므로, 따로
import를 추가할 필요가 없습니다.

### 안전 장치

- **읽기 전용 도구**: `@mcp.tool()`을 쓰며 항상 사용 가능합니다.
- **변경 도구**: `@conditional_tool`을 쓰며 `ALLOW_MODIFY_OPERATIONS=true`일 때만 사용 가능합니다.
- **조회와 변경 분리**: 모든 조회(list, show, stats)는 `get_*` 도구입니다. `set_*` 도구는 쓰기 action만 받습니다. service 함수가 조회 action도 처리한다면 그 action을 `READ_ACTIONS` dict에서 `get_*` 도구에 대응시키고 맨 앞에서 `_read_action_error(action, READ_ACTIONS)`를 반환해, OpenStack 요청 전에 거부되게 합니다.
- **연결**: OpenStack API에 접근할 때는 항상 `get_openstack_connection()`을 쓰세요.
- **프로젝트 격리**: 모든 작업은 자동으로 `OS_PROJECT_NAME` 범위로 제한됩니다.

## 기여

1. 저장소를 fork합니다.
2. 기능 브랜치를 만듭니다(`git checkout -b feature/amazing-feature`).
3. 변경 사항을 커밋합니다(`git commit -m 'Add some amazing feature'`).
4. 브랜치를 push합니다(`git push origin feature/amazing-feature`).
5. Pull Request를 엽니다.
