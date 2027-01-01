[English](README.md) | **Korean**

# MCP-OpenStack-Ops

> **MCP OpenStack Operations Server**: OpenStack 프로젝트 관리와 모니터링 기능을 제공하는 MCP(Model Context Protocol) 서버입니다. 안전 장치가 기본으로 들어 있고, 하나의 프로젝트 범위에서만 동작합니다.

[![Canopii Trust Score](https://index.canopii.dev/api/badge/call518/MCP-OpenStack-Ops)](https://index.canopii.dev/server/call518/MCP-OpenStack-Ops)
[![call518/MCP-OpenStack-Ops MCP server](https://glama.ai/mcp/servers/call518/MCP-OpenStack-Ops/badges/score.svg)](https://glama.ai/mcp/servers/call518/MCP-OpenStack-Ops)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Docker Pulls](https://img.shields.io/docker/pulls/call518/mcp-server-openstack-ops)
[![BuyMeACoffee](https://raw.githubusercontent.com/pachadotdev/buymeacoffee-badges/main/bmc-donate-yellow.svg)](https://www.buymeacoffee.com/call518)

[![Deploy to PyPI with tag](https://github.com/call518/MCP-OpenStack-Ops/actions/workflows/pypi-publish.yml/badge.svg)](https://github.com/call518/MCP-OpenStack-Ops/actions/workflows/pypi-publish.yml)
![PyPI](https://img.shields.io/pypi/v/MCP-OpenStack-Ops?label=pypi%20package)
![PyPI - Downloads](https://img.shields.io/pypi/dm/MCP-OpenStack-Ops)

---

## MCP-OpenStack-Ops란?

MCP-OpenStack-Ops는 Claude나 OpenWebUI의 모델 같은 AI 어시스턴트가 일상 언어로
OpenStack 프로젝트를 조회하고 운영할 수 있게 해 줍니다.
[MCP](https://modelcontextprotocol.io/) 서버로서 "멈춰 있는 인스턴스가 뭐야?"
같은 요청을 OpenStack API 호출로 바꾸고 그 결과를 돌려줍니다.

- **기본은 읽기 전용**: 리소스를 만들거나 바꾸거나 지우는 도구는 직접 켜기
  전에는 등록조차 되지 않습니다.
- **한 번에 하나의 프로젝트**: 서버 하나는 OpenStack 프로젝트 하나 안에서만
  동작하고, 리소스 소유권을 확인합니다.
- **넓은 범위**: Nova, Neutron, Cinder, Glance, Keystone, Heat, Octavia,
  Barbican, Gnocchi/Aodh 텔레메트리를 다루는 도구 128개(조회 72개, 관리 56개)와,
  Rally task 리포트를 분석하는 선택적 조회 도구 2개를 제공합니다.

AI가 생성한 코드 설명은
[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/call518/MCP-OpenStack-Ops)
에서 볼 수 있습니다.

## 무엇을 할 수 있나요?

**쇼케이스: 자연어만으로 만든 Heat 오토스케일링 스택**

![CPU 부하에 따라 확장·축소되는 웹서버](img/screenshot-heat-04-grafana-chart-kor.png)

**Heat 템플릿을 직접 작성하지 않고, 아래 두 줄짜리 자연어 요청만으로 스택을 만들었습니다.**

```text
test-rockylinux-9 VM(웹서버)으로 새 기준 이미지를 만들어서 TLS 종료형 LB + 웹서버 오토스케일링 구성을 Heat 스택으로 만들어서 가동해줘.
평상시 2대, 최대 4대. 평균 CPU가 5분 연속 60%를 넘으면 1대씩 늘리고, 5분 연속 40% 밑이면 2대까지 1대씩 줄여줘. cooldown은 900초, 스택 timeout_mins는 60.
```

MCP 클라이언트는 이 서버의 도구로 웹서버 VM을 스냅샷해 기준 이미지를 만들고,
자체 서명 인증서를 생성해 Barbican에 등록한 뒤, HTTPS를 종료하는 Octavia 로드밸런서와
Aodh CPU 알람으로 동작하는 오토스케일링 그룹을 담은 Heat 스택을 만들었습니다.
CPU 부하가 걸리자 웹서버가 2대에서 4대로 늘었고, 부하가 끝나자 다시 2대로
줄었습니다. 요청, 템플릿, 차트 해설은
[Heat 오토스케일링 튜토리얼](docs/heat-autoscaling-tutorial.ko.md)에 있습니다.

**그다음, 한 줄로 상태 확인**

![자연어로 조회한 멤버별 CPU](img/screenshot-heat-99-claude-code-cpu-query-kor.png)

"최근 1시간 멤버 CPU를 1분 간격으로" 묻는 한 줄 요청에, 클라이언트가 이 서버의
도구로 Gnocchi에서 멤버별 데이터를 가져와 차트, 요약, CSV로 정리했습니다. 그룹
평균이 5분 연속 60%를 넘은 직후 세 번째 멤버가 추가된 것이 보입니다.

일상 언어로 질문하고 지시하면 됩니다. 예를 들면 다음과 같습니다.

```text
클러스터 전체 상태를 보여줘
SHUTOFF 상태인 인스턴스를 찾아줘
모든 네트워크와 서브넷을 보여줘
모든 볼륨과 상태를 나열해줘
내 프로젝트에 할당된 vCPU와 메모리, 남은 쿼터를 보여줘
최근 1시간 동안 web-01의 CPU 사용량을 보여줘
이름에 'test'가 들어간 인스턴스를 모두 중지해줘
```

마지막 요청은 리소스를 변경하므로 변경 도구를 켠 뒤에만 동작합니다. 텔레메트리
요청에는 클라우드에 Ceilometer와 Gnocchi가 있어야 합니다.

**더 많은 요청 예시:** [분야별 요청 예시](docs/usage-guide.ko.md#분야별-요청-예시)에
바로 복사해 쓸 수 있는 요청과 각 요청이 쓰는 도구가 정리되어 있습니다. 클러스터
상태, 인스턴스, 네트워크, 스토리지, 이미지, Identity, Heat,
로드밸런서, Barbican 시크릿과 TLS 리스너, 할당(allocation)과 쿼터, Gnocchi 텔레메트리, Aodh 알람, 문제 해결, 보안, 일괄
작업, 여러 도구를 조합한 보고서를 다룹니다.

**예시: Claude Desktop에서 본 클러스터 상태**

![Example Cluster Status](img/screenshot-claude-desktop.png)

<details>
<summary><b>예시: 같은 요청을 OpenWebUI에서 실행한 결과</b></summary>

![OpenWebUI에서 만든 클러스터 상태 보고서](img/screenshot-example-cluster-status.png)

</details>

**같은 프로젝트를 OpenStack Dashboard(Epoxy 2025.1)에서 본 모습**

![OpenStack Dashboard (Epoxy 2025.1)](img/screenshot-openstack-dashboard.png)

## 빠른 시작

서버를 실행하는 컴퓨터에서 API에 접근할 수 있는 OpenStack 계정(Keystone
호스트, 프로젝트, 사용자 이름, 비밀번호)이 필요합니다. 아래 세 방법 중 하나를
고르세요. 세 방법 모두 읽기 전용으로 시작합니다.

![빠른 시작 흐름도](img/MCP-Workflow-of-Quickstart-Tutorial.png)

<a id="claude-desktop-integration"></a>

### 방법 A: Claude Desktop과 MCPB 확장 번들 (가장 빠름)

1. 최신 [GitHub Release](https://github.com/call518/MCP-OpenStack-Ops/releases)에서
   `mcp-openstack-ops-<version>.mcpb`를 내려받습니다.
2. Claude Desktop에서 **Settings > Extensions > Advanced settings > Install
   Extension…**을 열고 파일을 선택합니다.
3. 설정 양식을 채웁니다. Keystone 호스트, 프로젝트, 사용자 이름, 비밀번호는
   필수이고, 포트, 도메인, 리전은 기본값이 미리 들어 있습니다. **Allow modify
   operations**는 꺼 둡니다.
4. Claude에게 물어봅니다: `내 OpenStack 프로젝트의 인스턴스를 나열해줘.`

다른 Claude Desktop 설정 방법(`uvx`, 소스 체크아웃, `mcp-remote`를 통한 Docker
서버, 원격 커넥터)은 [Claude Desktop 가이드](docs/claude-desktop-guide.ko.md)에
있습니다.

### 방법 B: Claude Code CLI에서 명령 하나로 등록

필요한 것: [Claude Code](https://code.claude.com/docs/en/setup)와
[uv](https://docs.astral.sh/uv/getting-started/installation/)(`uvx` 포함).

1. `<...>` 값을 바꾸고, 클라우드에 맞지 않는 기본값을 고친 뒤 bash나 zsh
   터미널에서 실행합니다. `${OS_PASSWORD}`는 그대로 두세요. 비밀번호가 아니라 이
   참조만 저장됩니다.

   ```bash
   uvx --python 3.12 mcp-openstack-ops --help

   claude mcp add --scope user openstack-ops \
     --env OS_AUTH_HOST='<keystone-host>' \
     --env OS_AUTH_PORT='5000' \
     --env OS_PROJECT_NAME='<project>' \
     --env OS_USERNAME='<user>' \
     --env OS_PASSWORD='${OS_PASSWORD}' \
     --env OS_AUTH_PROTOCOL='http' \
     --env OS_USER_DOMAIN_NAME='Default' \
     --env OS_PROJECT_DOMAIN_NAME='Default' \
     --env OS_REGION_NAME='RegionOne' \
     --env ALLOW_MODIFY_OPERATIONS='false' \
     -- uvx --python 3.12 mcp-openstack-ops --type stdio
   ```

2. 비밀번호를 입력하고 Claude Code를 시작합니다. 시작할 때마다 이 줄을 쓰거나, 다른
   방법으로 `OS_PASSWORD`를 export하세요.

   ```bash
   printf 'OpenStack password: '; read -rs OS_PASSWORD; echo; export OS_PASSWORD; claude
   ```

3. Claude에게 물어봅니다: `openstack-ops로 내 OpenStack 프로젝트의 인스턴스를 나열해줘.`

전체 설정(사설 CA, endpoint, 포트, 제한값)을 담은 명령, 업그레이드, 등록 해제,
HTTP 서버 연결은
[Claude Code 가이드](docs/claude-code-guide.ko.md)에 있습니다.

### 방법 C: Docker Compose로 OpenWebUI 사용

필요한 것: Git, Compose 플러그인이 있는 Docker, 그리고 도구 호출(tool
calling)을 지원하는 모델을 제공하는 OpenWebUI용 모델 공급자.

**1. 설정**

```bash
git clone https://github.com/call518/MCP-OpenStack-Ops.git
cd MCP-OpenStack-Ops
cp .env.example .env
cp mcp-config.json.http mcp-config.json.http.local
chmod 600 mcp-config.json.http.local
openssl rand -hex 32   # use the output as WEBUI_SECRET_KEY
vi .env                # set WEBUI_SECRET_KEY and the OS_* values for your cloud
```

**2. 시작**

```bash
docker compose up -d
docker compose ps      # wait until mcp-server is healthy
```

OpenWebUI(`http://localhost:3000`), MCP 서버(`http://localhost:8000/mcp`),
MCPO(`http://localhost:8080`)가 시작됩니다.

**3. 모델 공급자 연결**

이 단계는 MCP 직접 연결과 MCPO 모두에 공통입니다.

1. `http://localhost:3000`을 열어 관리자 계정을 만듭니다.
2. **Settings → Admin → Connections**에서 OpenAI 연결을 추가합니다. URL은
   `https://api.openai.com/v1`, **Auth**는 `Bearer`와 OpenAI API 키, **API
   Type**은 **Chat Completions**로 설정한 뒤 저장합니다. 다른 공급자는
   [OpenWebUI 가이드](docs/openwebui-guide.ko.md#3-openwebui-013-설정)를
   참고하세요.
3. Quick Start는 `.env.example`에 이미 들어 있는 다음 기본값으로 모델 reasoning을
   끄고 Chat Completions를 통해 도구를 호출합니다.

   ```dotenv
   DEFAULT_MODEL_PARAMS={"reasoning_effort":"none"}
   ```

   이 값은 **API Type: Chat Completions**에서만 동작합니다. **Responses**로 두면
   OpenWebUI 0.13.0이 그대로 `reasoning_effort`를 보내므로 모든 요청이
   `Unsupported parameter: 'reasoning_effort'` 오류로 실패합니다.
   `open-webui-data` 볼륨이 이미 있으면 저장된 DB 값이 우선하므로 **Settings →
   Admin → Models → Model Defaults → Model Parameters**에서도 같은 값을
   설정하세요. 대신 **Responses**로 모델 reasoning을 유지하려면
   [OpenWebUI 가이드](docs/openwebui-guide.ko.md#33-openai-reasoning-모델-설정)를
   참고하세요.

**4. MCP 서버 연결**

1. **Settings → Admin → Tools → Integrations → External Tool Servers**에서
   유형 `MCP (Streamable HTTP)`, URL `http://mcp-server:8000/mcp`, 인증
   `None`으로 연결을 추가합니다.
2. **Settings → Admin → System → Interface → Chat**에서 **Tool Search**와
   **Defer Built-in Tools**를 켜고 **Deferral Threshold**를 `0`으로 설정합니다.
   전체 도구 목록이 모델의 제한을 넘지 않게 하기 위함입니다.
3. 새 채팅에서 **Integrations → Tools**의 연결을 켜고 물어봅니다:
   `mcp-openstack-ops로 내 OpenStack 프로젝트의 인스턴스를 나열해줘.`

> **MCPO는 선택 사항입니다.** MCPO는 MCP 도구를 OpenAPI(REST) 서버로 노출하는
> 프록시이며, OpenWebUI가 이 서버를 쓰는 데 꼭 필요하지는 않습니다. 어느 연결
> 방식이든 고를 수 있도록 Compose 파일이 함께 시작할 뿐입니다. MCPO 없이 실행하려면
> `docker compose up -d mcp-server open-webui`로 두 서비스만 시작하세요.

[OpenWebUI 가이드](docs/openwebui-guide.ko.md)에 직접 연결과 MCPO 연결의 차이,
OpenWebUI 설정 전체, OpenAI reasoning 모델 설정, 문제 해결 방법이 있습니다.

### 다른 설치 방법

| 구성 | 가이드 |
| --- | --- |
| `uvx`, 소스 체크아웃, `mcp-remote`, 원격 커넥터를 쓰는 Claude Desktop | [Claude Desktop 가이드](docs/claude-desktop-guide.ko.md) |
| HTTP 서버를 쓰는 Claude Code | [Claude Code 가이드](docs/claude-code-guide.ko.md) |
| `uvx`나 HTTP 서버를 쓰는 Codex(ChatGPT 데스크톱 앱, CLI, IDE 확장) | [Codex 가이드](docs/codex-guide.ko.md) |
| MCPO(OpenAPI)를 거치는 OpenWebUI | [OpenWebUI 가이드](docs/openwebui-guide.ko.md) |
| 사용자마다 자신의 OpenStack Application Credential로 인증 (실험 기능) | [다중 사용자 가이드](docs/multi-user-guide.ko.md) |
| 여러 프로젝트, HTTPS와 사설 CA, 사용자 지정 endpoint와 포트 | [설정 가이드](docs/configuration.ko.md) |

어시스턴트가 리소스를 만들거나 바꾸거나 지우게 하려면
`ALLOW_MODIFY_OPERATIONS=true`로 설정하고(Claude Desktop 양식에서는 **Allow
modify operations**를 켜고) 서버를 다시 시작하세요. 이 계정이 실제로 무엇을 할 수
있는지는 여전히 OpenStack 정책이 결정합니다.

## Glama에서 사용해 보기

MCP-OpenStack-Ops는 [Glama](https://glama.ai/mcp/servers/call518/MCP-OpenStack-Ops)에 등록되어 있습니다. Glama에서 다음을 할 수 있습니다.

- 서버의 도구를 둘러보고 품질 점수(quality score)를 확인
- [MCP Inspector](https://glama.ai/mcp/inspector)로 서버를 온라인에서 테스트

## 주요 기능

- ✅ **프로젝트 범위 작업**: 모든 도구가 설정된 `OS_PROJECT_NAME`을 적용하고 리소스 소유권을 확인하므로, 작업이 하나의 테넌트 안에서만 이루어집니다.
- ✅ **안전 장치가 있는 변경 작업**: 변경(`set_*`) 도구는 `ALLOW_MODIFY_OPERATIONS=true`일 때만 등록되므로, 기본 배포는 읽기 전용이고 감사하기 쉽습니다. 모든 조회는 `get_*` 또는 `search_*` 도구이므로 읽기 전용 모드에서도 사용할 수 있습니다. `set_*` 도구는 `list`, `show` 같은 조회 action을 거부하고 사용할 `get_*` 도구를 알려 줍니다.
- ✅ **넓은 도구 범위**: 컴퓨트, 네트워크, 스토리지, 이미지, Identity, Heat, Octavia 로드밸런싱, Barbican 시크릿, 텔레메트리를 다루는 도구 128개. 프로젝트 리소스는 현재 프로젝트로 범위가 제한되고, 클라우드 전체 관리 API는 OpenStack 정책을 따릅니다.
- ✅ **일괄 작업과 필터 작업**: 인스턴스, 볼륨, 네트워크, 이미지, 스냅샷, 키페어 관리 도구는 쉼표로 구분한 대상이나 필터 조건을 받아 여러 리소스를 한 번에 의도대로 변경합니다.
- ✅ **작업 후 결과와 비동기 안내**: 관리 도구는 리소스별 결과, 작업 후 다시 읽은 상태, 비동기 작업의 시간 안내를 함께 보고합니다.
- ✅ **모니터링과 사용량 정보**: `get_service_status`, `get_resource_monitoring`, `get_usage_statistics`, quota 도구는 서비스 점검, 프로젝트 할당, 별도의 quota 한도, API 기반 컴퓨트 할당 시간을 보고합니다. 이 도구들은 실시간 사용률이나 추세를 수집하지 않습니다. Ceilometer와 Gnocchi가 배포되어 있으면 읽기 전용 `get_gnocchi_*` 도구가 텔레메트리 시계열을 돌려줍니다.
- ✅ **통합 인스턴스 조회**: `get_instance` 도구는 이름, ID, 상태, 자유 검색 경로를 하나로 묶고 페이지 처리와 요약/상세 모드를 제공합니다.
- ✅ **서버 정보와 감사 기록**: 전용 도구로 서버 이벤트, 하이퍼바이저 상세, 가용 영역, quota, 리소스 소유권을 확인해 진단을 빠르게 합니다.
- ✅ **로드밸런서 관리**: Octavia 도구는 리스너, 풀, 멤버, 헬스 모니터, flavor, quota, amphora 작업을 같은 안전 장치 아래에서 다룹니다. `TERMINATED_HTTPS` 리스너는 Barbican에 저장된 인증서를 사용하고, pool은 non-terminated HTTPS(TLS passthrough)와, client authentication(mTLS)을 포함한 backend re-encryption을 지원합니다.
- ✅ **payload 없는 Barbican 시크릿 관리**: Barbican 도구는 시크릿 메타데이터, 컨테이너, 키 생성 주문, ACL, 자체 서명 TLS 인증서를 다룹니다. 시크릿 payload는 받지도 반환하지도 않으므로 키 내용이 LLM에 전달되지 않습니다. 사용자 인증서는 MCP 밖에서 등록합니다([Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md)).
- ✅ **연결과 배포의 유연성**: 연결 캐시, 설정 가능한 서비스 endpoint, Docker 패키지, Claude Desktop 확장, `stdio`/`streamable-http` 전송 방식을 지원해 프록시/배스천과 다중 프로젝트 구성에 대응합니다.
- 🧪 **Rally 리포트 분석(선택 기능)**: `RALLY_REPORT_DIR`을 설정하면 `get_rally_report_list`와 `get_rally_report_analysis`가 Rally task 리포트(JSON, JSON이 없으면 HTML)를 읽어 workload가 실패한 이유와 traceback, 느리거나 불안정한 action, 이전 실행과의 비교를 반환합니다. OpenStack API는 호출하지 않습니다. [Rally 리포트 분석](docs/configuration.ko.md#rally-리포트-분석)을 참고하세요.
- 🧭 **고급: cross-project 조회**: 관리자는 모든 프로젝트를 한 번에 물어볼 수 있고("프로젝트별 VM을 나열해줘"), 운영자는 OpenStack 정책으로 admin이 아닌 팀에 클라우드 전체 조회 권한만 줄 수 있습니다. 기본으로 꺼져 있습니다. [cross-project 조회 가이드](docs/cross-project-guide.ko.md)를 참고하세요.

## 안전과 보안

- **기본은 읽기 전용입니다.** 관리 도구는 `ALLOW_MODIFY_OPERATIONS=true`일
  때만 등록됩니다.
- **서버 하나에 프로젝트 하나.** 리소스는 현재 프로젝트로 필터링되고 소유권이
  확인됩니다. 여러 프로젝트를 관리하려면 프로젝트마다 서버를 하나씩 실행하세요.
  여러 프로젝트를 한 번에 조회하는 것은 고급 선택 기능입니다.
  [cross-project 조회 가이드](docs/cross-project-guide.ko.md)를 참고하세요.
- **HTTP 접근을 보호하세요.** `streamable-http`로 서버를 localhost 밖에
  노출하기 전에 Bearer 토큰 인증(`REMOTE_AUTH_ENABLE=true`)과 HTTPS를 켜세요.

자세한 내용: [보안 가이드](docs/security.ko.md),
[다중 사용자 가이드](docs/multi-user-guide.ko.md).

## 클라이언트별 인증 지원 현황

서버는 OpenStack에 계정 하나의 password(기본값)나 사용자별 Application
Credential(다중 사용자 모드, `streamable-http` 전용) 중 하나로 인증합니다. 지원
여부는 클라이언트마다 다르며, 예를 들어 Claude Desktop 확장 번들은 password만
지원하고, `claude_desktop_config.json`에서 `mcp-remote`를 쓰는 Claude Desktop은 둘 다
지원합니다. `config.toml`에서 `uvx`로 시작하는 Codex는 password만 지원하며, Claude
Code도 `uvx`로 서버를 시작할 때는 같습니다. HTTP 서버에 연결하면 CLI와
VS Code 확장으로 쓰는 Claude Code는 둘 다 지원하며, 다중 사용자 모드에서는 credential
헤더를 `/mcp`가 아니라 등록 정보에 넣습니다([Application Credential
헤더](docs/claude-code-guide.ko.md#다중-사용자-모드-application-credential-헤더) 참고).
[클라이언트별 인증 지원 현황](docs/security.ko.md#클라이언트별-인증-지원-현황)을
참고하세요.

## 호환성

> ⚠️ **호환성 안내**: 이 MCP 서버는 **OpenStack Epoxy(2025.1)**를 주 대상 환경으로 개발하고 최적화했습니다. 대부분의 API가 버전 간에 동일하므로 최근 OpenStack 릴리스(Dalmatian, Caracal, Bobcat 등)와도 대체로 호환됩니다. 구 버전 릴리스와 완전히 호환되려면 일부 API endpoint를 조정해야 할 수 있습니다.
>
> 🚧 **예정**: OpenStack API의 여러 버전을 자동으로 지원하는 기능을 개발 중이며, 이후 릴리스에서 주요 OpenStack 배포를 자동으로 지원할 예정입니다.

**공식 지원 릴리스:**
- ✅ OpenStack **Hibiscus (2026.2)** - 2026-11-29 전체 live check(Kolla-Ansible 23.0.0. [검증 기록](docs/validation.ko.md) 참고)
- ✅ OpenStack **Epoxy (2025.1)** - 전체 테스트 완료
- ✅ OpenStack **Dalmatian (2024.2)** - 전체 테스트 완료

**OpenStackSDK 버전 참고표:**
| OpenStack 릴리스 | 권장 SDK 버전 | 비고 |
|-------------------|------------------------|-------|
| Hibiscus (2026.2) | `>=4.1.0,<=4.24.0` | 고정된 4.24.0으로 2026-11-29 전체 live check |
| Epoxy (2025.1) | `>=4.1.0,<=4.24.0` | 현재 기본 범위이며 `uv.lock`은 4.24.0으로 고정. 4.1.0, 4.9.0, 4.22.0, 4.24.0에서 단위 테스트 통과(4.24.0은 2026-11-23). 2025.1에서 한 2026-11-24 전체 live check는 4.24.0을 사용 |
| Dalmatian (2024.2) | `>=3.2.0` | 완전 호환 |
| Caracal (2024.1) | `>=3.1.0` | 테스트가 필요할 수 있음 |
| Bobcat (2023.2) | `>=3.0.0` | 테스트가 필요할 수 있음 |
| Wallaby (2021.1) | `==3.1.1` | 다운그레이드 필요 |

구 버전 릴리스에 맞게 SDK 버전을 바꾸려면
[구 버전 OpenStack용 SDK 버전](docs/configuration.ko.md#구-버전-openstack용-sdk-버전)을
참고하세요.

## 문서

| 가이드 | 내용 |
| --- | --- |
| [사용 가이드](docs/usage-guide.ko.md) | [분야별 요청 예시](docs/usage-guide.ko.md#분야별-요청-예시), 일괄·필터 작업, 작업 후 상태, 페이지 처리 |
| [OpenWebUI 가이드](docs/openwebui-guide.ko.md) | Docker Compose 스택, 직접 MCP와 MCPO 비교, OpenWebUI 설정, 문제 해결 |
| [Claude Desktop 가이드](docs/claude-desktop-guide.ko.md) | 확장 번들, `uvx`, 소스 체크아웃, `mcp-remote`, 원격 커넥터 |
| [Claude Code 가이드](docs/claude-code-guide.ko.md) | Claude Code에 `uvx` 명령 하나로 서버 등록하기, HTTP 서버 등록하기 |
| [Codex 가이드](docs/codex-guide.ko.md) | `uvx`와 HTTP 서버용 `config.toml` 항목, stdio 변수 전체 목록 |
| [설정 가이드](docs/configuration.ko.md) | 명령줄 옵션, 환경 변수, [접근 모드별 `.env` 설정](docs/configuration.ko.md#접근-모드별-env-설정), endpoint, HTTPS, 여러 프로젝트, SDK 버전 |
| [보안 가이드](docs/security.ko.md) | 클라이언트별 인증 지원 현황, 프로젝트 격리, 읽기 전용 기본값, Bearer 인증 |
| [다중 사용자 가이드](docs/multi-user-guide.ko.md) | 사용자별 Application Credential 인증 (실험 기능) |
| [cross-project 조회 가이드](docs/cross-project-guide.ko.md) | 고급 선택 기능: 여러 프로젝트 조회, 방식, 필요한 OpenStack 정책 |
| [Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md) | Barbican 사전 조건, 시크릿 payload를 제외한 이유, 자체 서명 인증서, `TERMINATED_HTTPS` 리스너, non-terminated HTTPS(TLS passthrough)와 backend re-encryption, client authentication(mTLS) 단계별 절차 |
| [Heat 오토스케일링 튜토리얼](docs/heat-autoscaling-tutorial.ko.md) | `TERMINATED_HTTPS` 로드밸런서와 Aodh 기반 웹서버 오토스케일링을 쓰는 Heat 스택: 요청, 템플릿, 확인, 스케일링 실습 |
| [개발 가이드](docs/development.ko.md) | 테스트, live 도구 점검, 도구 추가, 기여 방법 |
| [TODO](ToDo.ko.md) | 아직 남은 구현 및 live 검증 작업 |
| [OpenStack CLI와 MCP 도구 매핑](#-openstack-cli와-mcp-도구-매핑) | 모든 도구와 대응하는 CLI 명령, 검증 상태 |
| [검증 근거](docs/validation.ko.md) | live 점검과 단위 테스트의 날짜, 리비전, 조건, 결과 수치 |

> 🧪 **관련 프로젝트 (이 서버의 기능 아님)**
>
> MCP 클라이언트를 연결하기 전이나 후에 OpenStack 클라우드 자체(서비스 기능과
> API 성능)를 테스트하려면, 별도 프로젝트인
> [Rally-OpenStack-BMT](https://github.com/call518/Rally-OpenStack-BMT)를
> 참고하십시오. 이 서버는 그 프로젝트가 만든 Rally 리포트를 선택적 도구 두 개로
> 분석할 수 있습니다. [Rally 리포트 분석](docs/configuration.ko.md#rally-리포트-분석)을
> 참고하십시오.

---

## 📊 OpenStack CLI와 MCP 도구 매핑

✅는 구현된 API 경로를 뜻하며, 모든 action이나 모든 OpenStack 배포에서 동작함을
보증하지는 않습니다. **⚠️ Live unverified**는 실제 클라우드에서 검증에 성공하지
못한 경로이고, **❌ Not implemented**는 제공하지 않는 기능입니다. 서비스 존재 여부,
권한, 비동기 작업의 완료 여부가 결과에 영향을 줍니다.
[API 전제 조건과 결과 의미](#api-전제-조건과-결과-의미)와
[다중 사용자 설정 가이드](docs/multi-user-guide.ko.md)를 참고하세요.

**검증 근거:** 아래 Status 값의 근거가 되는 live 점검, Claude Code 프롬프트 점검,
단위 테스트 결과는 [docs/validation.ko.md](docs/validation.ko.md)에 기록되어
있습니다.

**목록 페이지 처리:** 목록을 반환하는 모든 조회 도구는 한 페이지를 반환합니다.
`limit`의 기본값은 50이고(`all_instances=true`인 `get_instance`와
`get_instance_details`는 서버의 `LIST_MAX_LIMIT`), 최대값은 `LIST_MAX_LIMIT`(기본값
100)입니다. 다음 페이지는 그 페이지의 `next_marker`를 `marker`로 넘겨 읽습니다. 각
페이지는 `count`, `limit`, `has_next`, `next_marker`를 보고하고, `total_count`는
컬렉션 전체를 나열하는 `include_total_count=true`일 때만 보고합니다.
`get_compute_agents`와 `get_availability_zones`는 목록별로 `pagination` 아래에
보고합니다. 도구 42개는 API에 그 페이지만(marker 다음 `limit + 1`개) 요청합니다.
목록이 openstacksdk 목록 호출 하나에서 나오는 37개와, 각 API 자체의 페이지 처리를 쓰는
`get_alarms`, `get_secrets`, `get_secret_containers`, `get_secret_orders`,
`get_gnocchi_resources`입니다. 서버가 marker를 무시하거나 페이지 요청이 실패하면(HTTP
오류, 또는 서버가 `limit`을 무시해 SDK가 무한 반복을 멈춘 경우) 그 호출은 전체를 나열해
서버 안에서 페이지를 나눕니다. 나머지 목록 도구 15개(부분 일치 검색, 정렬하거나 합친
목록, 하이퍼바이저 합계, 페이지 처리가 없는 REST 호출이나 SDK 호출)와, 리포트 파일을
나열하는 선택 도구 `get_rally_report_list`는 항상 전체를 나열해 서버 안에서 페이지를 나눕니다. `total_count`는 도구가 보여 주는 항목만 셉니다. 도구가 API 페이지를 걸러 내면 한 페이지가 `limit`보다 적을 수
있습니다. 2026-12-04 이전에는 대부분의 목록 도구가 모든 항목을 반환했습니다. `offset`과
`include_all`은 제거되었습니다. 2026-12-04 UTC live check(Kolla 2026.2 랩,
`LIST_MAX_LIMIT=1`): Barbican 다중 secret store가 필요한 `get_secret_stores`를 빼고
모든 목록 도구가 `next_marker`로 페이지를 끝까지 넘겼고, 반복 없이 정확히
`total_count`개를 반환했습니다. [docs/validation.ko.md](docs/validation.ko.md)를
참고하세요.

**분류별 상세 매핑**

### 1. 🖥️ **Compute (Nova)**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack server list` | `get_instance` | ✅ | 서로 다른 reader 프로젝트가 각각 소유한 VM 정확히 10개를 반환함. 제한된 랩 검증만 수행. 한 번 호출에 최대 `LIST_MAX_LIMIT`개 반환(기본값 100, 이전에는 고정 200. 2026-11-17, 단위 테스트만 거침). 2026-12-04부터 `all_instances=true`도 한 페이지를 반환(위의 목록 페이지 처리 참고). 각 인스턴스의 `flavor`는 이름과 크기를 보고함. flavor가 ID로만 주어지면(compute microversion 2.47 미만) 조회하며, 알 수 없는 크기는 0이 아니라 `null` (2026-11-20 targeted check: 나열된 모든 VM의 이름이 채워짐). 상세 모드(`detailed=true`)에서는 인스턴스마다 `description`을 표시하며 요약 모드에서는 생략. 2026-11-23 UTC targeted check: VM에 설정한 description을 다시 읽어 확인 |
| `openstack server show` | `get_instance` | ✅ | 자기 프로젝트의 테스트 리소스 조회 완료. 다른 프로젝트의 비공개 ID는 상세 정보를 반환하지 않음. 소유 ID 16개 일괄 조회는 주장하지 않음. 각 인스턴스는 `boot_source`(`image` 또는 `volume`)를 보고함. 요약 모드에서는 볼륨 부팅 인스턴스의 이미지를 unknown으로 표시하고, `detailed=true`이면 부팅 볼륨에서 이미지를 찾음. 2026-11-10 OpenStack 2026.1 점검(3.7.6): 볼륨 부팅 서버는 요약 모드와 상세 모드 모두에서 `volume`, 그 밖에는 `image`. 상세 모드는 부팅 볼륨에서 이미지 이름을 찾음. `description`(상세 모드): 2026-11-23 UTC targeted check에서 VM에 설정한 description을 다시 읽어 확인 |
| `openstack server create` | `set_instance` (action="create") | ✅ | **ENHANCED** - 일괄 생성 지원. 아래 볼륨 옵션을 주지 않으면 이미지를 flavor의 로컬 디스크로 부팅함. 2026-11-10 targeted check: 서버가 ACTIVE에 도달 |
| `openstack server create --hint group=<server group>` | — | ❌ Not implemented | `set_instance`는 scheduler hint를 받지 않으므로 서버를 서버 그룹에 배치할 수 없음 |
| `openstack server create --boot-from-volume <size>` | `set_instance` (action="create", `boot_from_volume`, `volume_size`) | ✅ | 루트 디스크를 이미지로 새로 만든 Cinder 볼륨에 둠. 선택적 `volume_type`과 `delete_on_termination`, 일괄 생성 지원. 2026-11-10 targeted check: 한 번의 호출로 만든 서버 3대가 ACTIVE에 도달했고, 각각 `/dev/vda`의 부팅 가능한 10 GB 볼륨을 사용. 2026-11-10 OpenStack 2026.1 점검(3.7.6): `volume_type`을 지정한 1 GB 루트 볼륨. 서버를 삭제하면 루트 볼륨도 삭제되었고, `delete_on_termination=false`이면 유지됨 |
| `openstack server create --volume` | `set_instance` (action="create", `boot_volume`) | ✅ | 사용 가능하고 부팅 가능한 기존 볼륨으로 이미지 없이 서버 1대를 부팅함. 2026-11-10 OpenStack 2026.1 점검(3.7.6): 서버가 그 볼륨으로 ACTIVE에 도달함. 사용 중이거나 부팅할 수 없거나 없는 볼륨, 그리고 서버 이름 2개는 서버를 만들지 않고 거부됨 |
| `openstack server start/stop/reboot` | `set_instance` | ✅ | 도구 스키마에 모든 action과 `reboot_type`이 노출됨. 프로젝트마다 테스트 VM 2대로 일괄 stop/start 최종 상태를 확인했으나, reboot는 이번에 재검증하지 않음 |
| `openstack server delete` | `set_instance` (action="delete") | ✅ | 도구 스키마에 delete와 선택적 강제 삭제가 노출됨. `name_contains` 필터로 일괄 삭제. 지정한 필터는 모두 일치해야 하며(이전에는 `name_contains`와 `status`를 함께 주면 합집합을 선택), `INSTANCE_FILTER_MAX_MATCHES`(기본값 100)보다 많이 일치하면 어떤 인스턴스에도 작업하지 않고 거부(2026-11-17, 단위 테스트만 거침). `force=true`는 openstacksdk `delete_server(force=True)`를 사용(이전에는 존재하지 않는 SDK 메서드를 호출). 2026-11-10 targeted check: 강제 삭제로 서버가 제거됨 |
| `openstack server backup create` | `set_server_backup` | ✅ | 순환 보관을 지원하는 Nova backup action. 비동기이며 사용자 지정 metadata는 없음. 결과에 `backup_id`(새 이미지 ID)와 `backup_status`가 실림. 이미지를 반환하지 않는 4.22.0 미만 openstacksdk에서는 `backup_id`가 `null`이고 이름으로 이미지를 찾으라는 안내가 붙음(2026-11-30 전에는 항상 `null`이었고 결과가 동기로 표시됨). 2026-11-30 UTC 확인(Kolla 2026.2 랩, openstacksdk 4.24.0): `backup_id`가 Glance의 이미지와 일치했고 이미지는 `queued`에서 `active`가 됨 |
| `openstack server image create` | `set_instance` (action="snapshot") | ✅ | 선택적 `snapshot_name`과 JSON `metadata`를 받음. 파라미터 전달은 로컬 테스트만 했고, 이번 변경에서 live 재검증하지 않음 |
| `openstack server shelve/unshelve` | `set_instance` | ✅ | 도구 스키마에 action이 노출됨. 인스턴스 shelve는 이번 변경에서 live 재검증하지 않음 |
| `openstack server lock/unlock` | `set_instance` | ✅ | 인스턴스 잠금. `get_instance_details`는 `locked` 값을 SDK의 `is_locked` 필드에서 읽음(이전에는 항상 false). 2026-11-10 targeted check: lock 후 true, unlock 후 false로 보고되어 Nova와 일치 |
| `openstack console url show` | `set_instance` (action="console") | ✅ | Nova remote-consoles API를 사용(구식 console action은 현재 Nova에서 404 반환). `console_type`: novnc(기본), spice-html5, rdp-html5, serial, webmks, spice-direct이며 클라우드 지원 여부에 따름. 2026-11-10 targeted check: noVNC URL을 반환 |
| `openstack server pause/unpause` | `set_instance` | ✅ | 인스턴스 일시 정지 |
| `openstack server suspend/resume` | `set_instance` | ✅ | 인스턴스 suspend |
| `openstack server resize` | `set_instance` (action="resize") | ✅ | 기존 `flavor` 파라미터를 대상 flavor로 사용. action 노출은 로컬 테스트만 함 |
| `openstack server resize confirm` | `set_instance` (action="confirm_resize") | ✅ | resize 확정 |
| `openstack server resize revert` | `set_instance` (action="revert_resize") | ✅ | resize 되돌리기 |
| `openstack server rebuild` | `set_instance` (action="rebuild") | ✅ | `image`를 사용하며 선택적 `new_name`, JSON `metadata`, `preserve_ephemeral`을 지원. 이미지를 openstacksdk가 기대하는 방식으로 전달하고(이전에는 rebuild가 실패), Nova가 rebuild 때 서버 metadata를 덮어쓰므로 `metadata`는 지정했을 때만 보냄. 2026-11-10 targeted check: ACTIVE로 rebuild되고 기존 metadata가 유지됨 |
| `openstack server rescue/unrescue` | `set_instance` | ✅ | 도구 스키마에 두 action과 선택적 `rescue_image_id`가 노출됨. 이번 변경에서 live 재검증하지 않음 |
| `openstack server migrate` | `set_server_migration` (action="migrate") | ⚠️ Live unverified | Live migration. 두 번째 compute 호스트가 필요한데 테스트 클라우드에는 하나뿐이었고, 2026-11-29(Kolla 2026.2 랩)에 Nova는 유일한 호스트로의 live migration을 거부함 |
| `openstack server evacuate` | `set_server_migration` (action="evacuate") | ⚠️ Live unverified | 서버 evacuation. `on_shared_storage`는 명시적으로 true일 때만 보냄. Nova는 compute microversion 2.14부터 이 필드를 거부함. 2026-11-10 targeted check: compute 서비스가 살아 있는 단일 호스트에서 Nova가 스키마 오류가 아닌 그 이유로 요청을 거부했고 서버는 ACTIVE를 유지. 실제 evacuation에는 장애가 난 호스트와 두 번째 compute 호스트가 필요. 2026-11-23에 랩의 compute 옆에 fake driver를 쓰는 두 번째 `nova-compute`를 띄웠지만 등록되지 않아(conductor로 보낸 RPC가 시간 초과) evacuation은 실행하지 못함 |
| `openstack server migration list` | `get_server_migrations` | ✅ | 2026-11-24에 `set_server_migration` (action="list")에서 옮겨졌고 변경 도구 없이도 등록됨. `instance_name`을 주면 그 서버의 진행 중인 migration을 나열하고, 없으면 Nova의 os-migrations API(보통 관리자 전용)에서 현재 프로젝트의 migration을 나열함: `project_id`로(Nova 2.80+), 없으면 프로젝트의 서버로 거름. 2026-11-24 이전에는 `instance_name` 없는 목록이 클라우드 전체 서버의 migration을 반환했으며, 이제는 `all_projects=true`가 필요(Cross-project 조회 참고). 목록 조회 실패를 빈 성공 대신 오류로 보고하고, 전체 migration 목록은 SDK의 `server_id`를 읽음. 2026-11-10 `set_server_migration`으로 한 targeted check: 서버별 목록을 반환했고 존재하지 않는 서버는 오류를 반환. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): `instance_name` 없이 유지된 resize가 `project_id`와 함께 나열되었고, 서버별 목록도 반환됨 |
| `openstack server migration show` | `get_server_migrations` (`instance_name`, `migration_id`) | ⚠️ Live unverified | Migration 상세. `migration_id`에는 `instance_name`이 필요. 2026-11-24에 `set_server_migration` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 없는 migration ID는 오류를 반환. 실제 migration 조회에는 진행 중인 live migration이 필요한데 compute 호스트가 하나뿐이라 실행할 수 없음. 2026-11-29 전까지 조회 요청은 서버 ID와 migration ID를 openstacksdk에 뒤바뀐 순서로 넘겨 Nova에 잘못된 URL을 요청했음. 수정 후 단위 테스트함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 요청 URL이 서버, migration 순서였고, 완료된 resize의 migration ID에는 Nova가 not found 오류를 반환함(Nova는 이 방식으로 진행 중인 live migration만 보여 줌) |
| `openstack server migration abort` | `set_server_migration` (action="abort") | ⚠️ Live unverified | Migration 중단. 2026-11-29 전까지 서버 ID와 migration ID가 openstacksdk에 뒤바뀐 순서로 전달됐고, 없는 migration ID도 중단이 접수된 것으로 보고됐음. 둘 다 수정 후 단위 테스트함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 없는 ID에 대해 올바른 URL로 Nova 오류가 반환됨. 실제 migration 중단에는 진행 중인 live migration이 필요한데 compute 호스트가 하나뿐이라 실행할 수 없음 |
| `openstack server migration confirm` | `set_server_migration` (action="confirm") | ✅ | Migration 확정 |
| `openstack server migration force complete` | `set_server_migration` (action="force_complete") | ⚠️ Live unverified | Migration 강제 완료. 2026-11-29 전까지 서버 ID와 migration ID가 openstacksdk에 뒤바뀐 순서로 전달됐음. 수정 후 단위 테스트함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 없는 ID에 대해 올바른 URL로 Nova 오류가 반환됨. 실제 강제 완료에는 진행 중인 live migration이 필요한데 compute 호스트가 하나뿐이라 실행할 수 없음 |
| `openstack server add network` | `set_server_network` (action="add_network") | ✅ | 네트워크 연결. Nova가 interface port를 만들므로 네트워크를 제거하면 port도 다시 삭제됨. 2026-11-10 targeted check: 연결됨 |
| `openstack server remove network` | `set_server_network` (action="remove_network") | ✅ | 네트워크 분리. 2026-11-10 targeted check: interface port가 남지 않았고 이후 네트워크를 삭제할 수 있었음 |
| `openstack server add port` | `set_server_network` (action="add_port") | ✅ | port 이름 또는 ID로 port 연결(이전에는 이름을 주면 찾을 수 없다고 보고). 2026-11-10 targeted check: 이름으로 연결됨 |
| `openstack server remove port` | `set_server_network` (action="remove_port") | ✅ | 이름 또는 ID로 port 분리. 분리해도 사용자가 만든 port는 삭제하지 않음. 2026-11-10 targeted check: 이름으로 분리되었고 port는 유지됨 |
| `openstack server add floating ip` | `set_server_floating_ip` (action="add") | ✅ | Floating IP 연결 |
| `openstack server remove floating ip` | `set_server_floating_ip` (action="remove") | ✅ | Floating IP 연결 해제 |
| `openstack server add fixed ip` | `set_server_fixed_ip` (action="add") | ✅ | Nova가 port를 만드는 새 interface로 fixed IP 추가. 2026-11-10 targeted check: 요청한 네트워크의 주소가 할당됨 |
| `openstack server remove fixed ip` | `set_server_fixed_ip` (action="remove") | ✅ | 해당 주소를 가진 interface 전체를 분리하며, 이것이 기본 interface일 수 있음. 2026-11-10 targeted check: 제거되었고 interface port가 남지 않음 |
| `openstack server add security group` | `set_server_security_group` (action="add") | ✅ | 보안 그룹 추가 |
| `openstack server remove security group` | `set_server_security_group` (action="remove") | ✅ | 보안 그룹 제거 |
| `openstack server add volume` | `set_server_volume` (action="attach") | ✅ | member 계정의 attach가 set_server_volume으로 in-use에 도달. 게스트 I/O는 테스트하지 않음. multiattach 사전 검사는 SDK의 `is_multiattach` 필드를 읽음. 2026-11-10 targeted check (관리자): in-use에 도달 |
| `openstack server remove volume` | `set_server_volume` (action="detach") | ✅ | member 계정의 detach가 set_server_volume으로 available에 도달. 2026-11-10 targeted check (관리자): available에 도달 |
| `openstack server set` | `set_server_properties` (action="set") | ✅ | 서버 속성 설정. `metadata`와 `properties`는 `null`을 생략과 같이 받음(2026-11-30부터. 이전에는 명시적 `null`이 입력 검증에서 실패). 2026-11-30 UTC 확인(Kolla 2026.2 랩, MCP 클라이언트 경유): 다른 파라미터를 `null`로 보내거나 생략한 채 metadata와 description이 설정됐고, 바꿀 것이 없는 호출은 거부됨 |
| `openstack server unset` | `set_server_properties` (action="unset") | ✅ | 서버 속성 해제. 2026-11-30 UTC 확인(Kolla 2026.2 랩, MCP 클라이언트 경유): `metadata`를 `null`로 보낸 채 metadata 키 하나가 지워지고 다른 키는 유지됨 |
| `openstack server dump create` | `set_server_dump` | ❌ Not implemented | Nova의 trigger-crash-dump 동작(microversion 2.17, openstacksdk `trigger_server_crash_dump`)을 노출하지 않음. 지원하지 않음을 명시적으로 반환하며 dump는 만들지 않음 |
| `openstack server event list` | `get_server_events` | ✅ | 서버 이름이나 UUID를 `server_id`가 아닌 `instance_name`으로 전달. action 목록에는 완료 시각이 없으므로, `include_event_details=true`로 action별 이벤트 결과를 가져와 마지막 완료 시각을 계산. 상세 조회는 최대 10개 action. 이벤트 노출 범위는 Nova 정책을 따름 |
| `openstack server group list` | `get_server_groups` | ✅ | 서버 그룹 목록. `member_ids`를 읽고, compute microversion 2.64부터는 `policies` 대신 `policy`를 읽음. 목록 조회 실패를 빈 목록 대신 오류로 보고. 2026-11-10 targeted check: policy와 함께 나열됨 |
| `openstack server group create/delete` | `set_server_group` | ✅ | 서버 그룹 관리. 2026-11-10 targeted check: create와 show에서 policy와 member가 보고되었고, 이후 그룹이 삭제됨 |
| `openstack flavor list --long` | `get_flavors` | ✅ | 읽기 전용. 변경 도구 없이 등록됨. extra spec(compute microversion 2.61 미만에서는 따로 조회, 읽을 수 없으면 `extra_specs_error`와 함께 `null`)과 PCI passthrough·VGPU/PGPU 요청을 요약한 `accelerators`를 보고. `name_contains`, `accelerators_only` 필터. 2026-11-20 targeted check: flavor 24개의 extra spec 확인, GPU flavor 2개 발견 |
| `openstack flavor create/delete` | `set_flavor` | ✅ | Flavor 관리 |
| `openstack keypair list` | `get_keypair_list` | ✅ | 범위가 제한된 빈 조회 완료. member 계정의 keypair 생성/삭제 후 재조회는 따로 테스트함 |
| `openstack keypair show` | `get_keypair_list` (`keypair_name`) | ✅ | keypair 하나와 전체 공개 키(목록은 100자로 자름). 2026-11-24에 `set_keypair` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 keypair가 공개 키와 함께 조회되었고, 없는 이름은 오류를 반환 |
| `openstack keypair create/delete` | `set_keypair` | ✅ | member 계정의 명시적 MCP 생성/삭제 후 재조회 통과. Claude를 통한 쓰기 작업의 성공은 주장하지 않음. 2026-12-05부터 create에는 `public_key`가 필요함(가져오기만 지원). private key가 MCP 결과로 반환되므로 Nova의 키 생성은 거부함. 이전에는 키 없이 create하면 생성된 private key를 반환했음. 2026-12-04 UTC Claude Code 요청문 점검(Kolla 2026.2 랩): 키 없는 create는 거부되고 keypair가 만들어지지 않았으며, public key 가져오기는 성공함. 2026-11-29 전까지 없는 keypair를 삭제해도 삭제된 것으로 보고됐으나 이제 오류를 반환함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 가져온 keypair가 삭제됐고, 다시 삭제하면 Nova가 404를 반환함 |
| `openstack hypervisor list` | `get_hypervisor_details` | ✅ | 관리자 조회 확인. 호스트별 용량이 없거나 합계가 불완전하면 0이 아니라 null. 전역 enhanced statistics는 별도이며, `/os-hypervisors/statistics`를 쓸 수 없으면(compute microversion 2.88에서 제거) `enhanced_stats_note`가 이유를 설명. 이 note는 단위 테스트만 했고, 2026-11-10 targeted check에서는 statistics API가 여전히 데이터를 반환함 |
| `openstack availability zone list` | `get_availability_zones` | ✅ | Compute/Cinder 가용성은 SDK 상태 매핑을 읽고, 가용성 정보가 없으면 null. 실제 사용 가능한 zone 확인 |

### 2. 🌐 **Network (Neutron)**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack network list` | `get_network_details` | ✅ | reader마다 소유한 비공개 네트워크 2개와 정책상 보이는 공유 외부 네트워크 1개. 다른 테스트 프로젝트의 비공개 네트워크는 반환하지 않음. 네트워크마다 `qos_policy_id`와 `description`을 표시. 2026-11-23 UTC targeted check: 테스트 네트워크에서 둘 다 다시 읽어 확인 |
| `openstack network show` | `get_network_details` (network_name) | ✅ | 다른 프로젝트 ID 조회가 실패하는 것을 확인. 일치하는 이름이 없으면 명시적 오류를 반환(이전에는 빈 성공). 2026-11-10 targeted check (관리자): 이름 조회는 네트워크를 반환했고 없는 이름은 오류를 반환. reader 역할로 두 프로젝트에서 성공 조회하는 것은 아직 확인하지 않음. 결과의 `qos_policy_id`와 `description`: 2026-11-23 UTC targeted check에서 둘 다 다시 읽어 확인 |
| `openstack network create` | `set_networks` (action="create") | ✅ | 기본 mtu=0이면 해당 필드를 보내지 않음. 백엔드 MTU 1450 확인. 명시한 1400은 두 member 프로젝트 모두에서 유지 |
| `openstack network delete` | `set_networks` (action="delete") | ✅ | 기본 MTU와 지정 MTU 테스트 네트워크를 실제 TCP MCP로 삭제했고 API에서 사라진 것을 확인 |
| `openstack network set` | `set_networks` (action="update") | ✅ | **ENHANCED** - 일괄 업데이트 |
| `openstack subnet list` | `get_network_details` (includes subnets) | ✅ | 소유 네트워크와 공유 외부 네트워크의 서브넷을 반환. 테스트 reader마다 보이는 서브넷 3개 |
| `openstack subnet list/show` | `get_subnets` (`subnet_name`) | ✅ | 현재 프로젝트의 서브넷과 공유·외부 네트워크의 서브넷 평면 목록(`get_network_details`와 같은 기준), 또는 그중 하나를 이름이나 ID로 `host_routes`, 시각과 함께 조회. `description`과 `project_id`를 표시. 2026-11-24 이전 `set_subnets`는 Neutron이 자격 증명에 보여 주는 모든 서브넷을 반환해 관리자는 다른 프로젝트의 서브넷도 받았음. 이제 다른 프로젝트는 `all_projects=true`가 필요(Cross-project 조회 참고). 2026-11-24에 `set_subnets` (action="list"/"show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 기본 목록에는 프로젝트와 외부 네트워크의 서브넷만 있었고 `service` 프로젝트의 `lb-mgmt-subnet`은 빠졌으며 이름으로도 찾을 수 없었음. 생성한 서브넷이 조회됨 |
| `openstack subnet create/delete` | `set_subnets` | ✅ | 생성 시 지정하지 않은 `gateway_ip`는 보내지 않으므로 Neutron이 CIDR의 첫 주소를 할당(이전에는 null을 보내 게이트웨이 없는 서브넷이 생성됨). `description`도 전달(이전에는 버려짐)하며 `get_subnets`가 `description`을 표시. 2026-11-23 UTC targeted check: `gateway_ip` 없이 만든 서브넷이 첫 주소를 받았고 description을 다시 읽어 확인. 라우터 인터페이스가 서브넷을 쓰는 동안 삭제는 Neutron의 409를 반환했고, 인터페이스를 제거한 뒤 삭제됨. 이전 live 점검: member 계정의 TCP MCP로 서브넷을 만들고 재조회. 삭제 후 두 프로젝트 모두에서 상위 네트워크를 제거할 수 있었음 |
| `openstack router list` | `get_routers` | ✅ | 정적 `routes`를 표시. 인터페이스 조회에 실패하면 `interfaces`와 `interface_count`가 `null`이고 `interfaces_error`에 이유가 담김(이전에는 빈 목록). 2026-11-23 UTC targeted check(관리자): 라우터가 인터페이스, 정적 라우트와 함께 나열됨. Neutron 앞에 port 목록 요청에만 503을 반환하는 프록시를 두자, 실제 라우터가 `null` 인터페이스와 `interfaces_error`의 오류와 함께 반환됨. reader 결과는 따로 확인하지 않음 |
| `openstack router create/delete` | `set_routers` | ✅ | 프로젝트 소유 라우터. 연결된 interface는 자동으로 제거하지 않음 |
| `openstack router set --external-gateway` / `router unset --external-gateway` | `set_routers` (action="set_external_gateway"/"unset_external_gateway", `external_network`) | ✅ | 2026-12-05 추가. 외부 네트워크는 이름 또는 ID로 지정함. 게이트웨이 IP는 Neutron이 정하고, SNAT와 게이트웨이 QoS는 Neutron 기본값을 따름. 이미 게이트웨이가 있는 라우터는 거부함(먼저 해제해야 함). 결과는 라우터를 다시 조회해 확인함. 2026-12-04 UTC Claude Code 요청문 점검(Kolla 2026.2 랩): set으로 외부 네트워크에 게이트웨이가 설정됐고, 두 번째 set은 Neutron 호출 전에 거부됐으며, unset으로 해제됨(재조회 시 `external_gateway_info` null) |
| `openstack router add/remove subnet`, `router add/remove port` | `set_routers` (action="add_interface"/"remove_interface", `subnet` 또는 `port`) | ✅ Partial | 2026-12-05 추가. 현재 프로젝트가 소유한 서브넷 또는 포트 중 정확히 하나를 이름이나 ID로 지정함. 서브넷으로 추가하면 Neutron이 서브넷의 게이트웨이 IP를 라우터에 줌. remove는 라우터에 interface가 없는 서브넷이나 포트를 거부함. 결과는 라우터의 interface 포트를 다시 조회해 확인하고 그 목록을 반환함. 2026-12-04 UTC Claude Code 요청문 점검(Kolla 2026.2 랩): 서브넷으로 한 add와 remove가 재조회로 확인됐고(서브넷 게이트웨이 IP의 interface, 이후 없음), subnet과 port 없이 보낸 add는 거부됨. 연결한 서브넷을 통해 Floating IP, 포트포워딩, 로드밸런서가 동작함. `port` 경로는 live로 실행하지 않음 |
| `openstack floating ip list` | `get_floating_ips` | ✅ | Floating IP 목록. 조회에 실패하면 가짜 주소 대신 오류를 반환. 2026-11-10 targeted check: 나열됨. Floating IP마다 `qos_policy_id`를 표시. 2026-11-23 UTC targeted check: 다시 읽어 확인 |
| `openstack floating ip create` | `set_floating_ip` (action="create") | ✅ | Floating IP 생성. `description`, `port_id`, `floating_ip_address`를 전달(이전에는 버려짐). 2026-11-10 targeted check: description과 함께 생성됨. 생성 시 `port_id`와 `floating_ip_address`는 live 테스트하지 않음 |
| `openstack floating ip delete` | `set_floating_ip` (action="delete") | ✅ | Floating IP 삭제. 2026-11-10 targeted check: 반납됨 |
| `openstack floating ip set` | `set_floating_ip` (action="set") | ✅ | Floating IP 속성 설정 |
| `openstack floating ip show` | `get_floating_ips` (`floating_ip`) | ✅ | 현재 프로젝트의 Floating IP 중 ID 또는 주소로 하나를 조회. 다른 프로젝트의 것은 `all_projects=true`가 필요(2026-11-24 이전 `set_floating_ip` action="show"는 Neutron이 반환한 모든 Floating IP를 검색해, 관리자에게는 다른 프로젝트의 것도 포함됨). 없는 값은 오류. 2026-11-24에 `set_floating_ip` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-10 `set_floating_ip`으로 한 targeted check: ID로 조회됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 Floating IP가 주소로 조회되었고, 없는 값은 오류를 반환 |
| `openstack floating ip unset --port` | `set_floating_ip` (action="disassociate"), `set_server_floating_ip` (action="remove") | ✅ | port 연결을 끊고 floating IP는 유지. `set_server_floating_ip` (action="remove")는 `openstack server remove floating ip`와 같은 경로이며, `disassociate`는 별도의 날짜 기록이 있는 live 점검이 없음 |
| `openstack floating ip unset --tag` / `--all-tag` | — | ❌ Not implemented | floating IP의 tag를 지우는 도구가 없음. `set_floating_ip` (action="unset")은 무엇을 지울지 고르는 파라미터가 없어 항상 오류를 반환하므로, port 연결 해제에는 `disassociate`를, QoS policy 해제에는 `set_network_qos_policies` (action="disassociate")를 사용 |
| `openstack floating ip pool list` | `get_floating_ip_pools` | ✅ | 전역 풀의 남은 용량은 알 수 없음(`available_ips=null`). 조회에 실패하면 가짜 풀 대신 오류를 반환. 2026-11-10 targeted check: 외부 네트워크 풀이 나열됨 |
| `openstack floating ip port forwarding create` | `set_floating_ip_port_forwarding` (action="create") | ✅ | 규칙 생성. Neutron은 내부 대상의 포트 ID인 `internal_port_id`를 요구함(`get_network_ports`로 찾음). `internal_ip_address`로부터 유도하지 않음. 현재 프로젝트가 소유한 Floating IP를 ID 또는 주소로 지정(2026-11-23부터. 이전에는 `delete`, `show`, `set`이 ID만 받았고, 관리자는 다른 프로젝트의 Floating IP에도 작업할 수 있었음). 2026-11-23 UTC targeted check(Neutron `port_forwarding` 서비스 플러그인과 L3 agent extension 활성화): create, list, set, show, delete가 통과했고 모든 action이 다른 프로젝트의 Floating IP를 거부함. 외부 브리지에 붙인 namespace에서 Floating IP로 보낸 트래픽이 사설 네트워크에만 연결된 인스턴스에 도달함: `create`는 HTTP를 전달(200), 내부 포트 443으로 바꾼 `set`은 HTTPS를 전달(200), `delete` 후에는 포트가 응답하지 않음 |
| `openstack floating ip port forwarding delete` | `set_floating_ip_port_forwarding` (action="delete") | ✅ | 규칙 삭제. 현재 프로젝트가 소유한 Floating IP를 ID 또는 주소로 지정(2026-11-23부터. 이전에는 `delete`, `show`, `set`이 ID만 받았고, 관리자는 다른 프로젝트의 Floating IP에도 작업할 수 있었음). 2026-11-23 UTC targeted check(Neutron `port_forwarding` 서비스 플러그인과 L3 agent extension 활성화): create, list, set, show, delete가 통과했고 모든 action이 다른 프로젝트의 Floating IP를 거부함. 외부 브리지에 붙인 namespace에서 Floating IP로 보낸 트래픽이 사설 네트워크에만 연결된 인스턴스에 도달함: `create`는 HTTP를 전달(200), 내부 포트 443으로 바꾼 `set`은 HTTPS를 전달(200), `delete` 후에는 포트가 응답하지 않음. 2026-11-29 전까지 없는 규칙 ID를 삭제해도 삭제된 것으로 보고됐으나 이제 오류를 반환함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 규칙이 삭제됐고, 다시 삭제하면 Neutron이 404를 반환함 |
| `openstack floating ip port forwarding list` | `get_floating_ip_port_forwardings` | ✅ | Floating IP 하나의 규칙 목록. 2026-11-24에 `set_floating_ip_port_forwarding` (action="list")에서 옮겨졌고 변경 도구 없이도 등록됨. 현재 프로젝트가 소유한 Floating IP를 ID 또는 주소로 지정(2026-11-23부터. 이전에는 `delete`, `show`, `set`이 ID만 받았고, 관리자는 다른 프로젝트의 Floating IP에도 작업할 수 있었음). 2026-11-23 UTC `set_floating_ip_port_forwarding`으로 한 targeted check(Neutron `port_forwarding` 서비스 플러그인과 L3 agent extension 활성화): create, list, set, show, delete가 통과했고 모든 action이 다른 프로젝트의 Floating IP를 거부함. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 프로젝트 Floating IP의 규칙이 나열됨 |
| `openstack floating ip port forwarding set` | `set_floating_ip_port_forwarding` (action="set") | ✅ | 설명, 내부 대상 또는 포트 변경. 프로토콜은 유지됨. 현재 프로젝트가 소유한 Floating IP를 ID 또는 주소로 지정(2026-11-23부터. 이전에는 `delete`, `show`, `set`이 ID만 받았고, 관리자는 다른 프로젝트의 Floating IP에도 작업할 수 있었음). 2026-11-23 UTC targeted check(Neutron `port_forwarding` 서비스 플러그인과 L3 agent extension 활성화): create, list, set, show, delete가 통과했고 모든 action이 다른 프로젝트의 Floating IP를 거부함. 외부 브리지에 붙인 namespace에서 Floating IP로 보낸 트래픽이 사설 네트워크에만 연결된 인스턴스에 도달함: `create`는 HTTP를 전달(200), 내부 포트 443으로 바꾼 `set`은 HTTPS를 전달(200), `delete` 후에는 포트가 응답하지 않음. 2026-11-29 전까지 `set`은 `external_port`를 무시하면서도 성공을 보고했으나 이제 전달함. 2026-11-29 UTC 확인(Kolla 2026.2 랩, 외부 네트워크가 작업 PC의 LAN): Floating IP로 보낸 HTTP가 `create` 후 8080 포트로, `set`으로 `external_port`를 바꾼 뒤 8000 포트로 인스턴스에 도달함 |
| `openstack floating ip port forwarding show` | `get_floating_ip_port_forwardings` (`port_forwarding_id`) | ✅ | 규칙 하나를 조회. Neutron은 규칙의 시각을 반환하지 않으므로 `created_at`과 `updated_at`은 `null`(이전에는 "unknown"). 2026-11-24에 `set_floating_ip_port_forwarding` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 현재 프로젝트가 소유한 Floating IP를 ID 또는 주소로 지정(2026-11-23부터. 이전에는 `delete`, `show`, `set`이 ID만 받았고, 관리자는 다른 프로젝트의 Floating IP에도 작업할 수 있었음). 2026-11-23 UTC `set_floating_ip_port_forwarding`으로 한 targeted check(Neutron `port_forwarding` 서비스 플러그인과 L3 agent extension 활성화): create, list, set, show, delete가 통과했고 모든 action이 다른 프로젝트의 Floating IP를 거부함. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 규칙이 ID로 조회되었고, `set_floating_ip_port_forwarding`의 `set`과 `delete`도 다시 읽어 확인 |
| `openstack security group list` | `get_security_groups` | ✅ | 범위가 제한된 reader 목록 조회 완료. default와 테스트 그룹이 보임. 조회에 실패하면 가짜 `default` 그룹 대신 오류를 반환. 규칙마다 `description`을 표시. 2026-11-23 UTC targeted check: 다시 읽어 확인 |
| `openstack security group create/delete` | `set_security_groups` | ✅ | 프로젝트 소유 보안 그룹 |
| `openstack security group rule create/delete` | `set_security_group_rules` | ✅ | 프로젝트 소유 그룹에 대해 구현됨. 생성 시 명시적인 CIDR 또는 프로젝트 소유 원격 그룹이 필요하며, 삭제 시 규칙이 선택한 그룹 소속인지 확인. 2026-11-23 UTC targeted check: CIDR과 description을 지정한 규칙을 만들고 다시 읽어 확인. CIDR이나 원격 그룹이 없는 규칙은 거부됨. 다른 그룹을 지정한 규칙 삭제는 거부되었고, 규칙이 속한 그룹으로는 삭제됨 |
| `openstack port list/show` | `get_network_ports` (`port_name`) | ✅ | 두 경우 모두 현재 프로젝트 소유 port만 반환(2026-11-23부터. 이전에는 관리자 자격 증명이면 다른 프로젝트의 port도 모두 반환)하며 `description`, `qos_policy_id`(port에 연결된 정책)와 `qos_network_policy_id`(네트워크에서 상속된 정책)를 표시. 2026-11-24에 `set_network_ports` (action="list"/"show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-23 UTC `set_network_ports`로 한 targeted check(관리자): 자격 증명에는 port 13개가 보였지만 list는 프로젝트의 port 9개만 반환했고, port 하나에서 description과 서로 다른 QoS 정책 ID 두 개를 다시 읽어 확인. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 프로젝트의 port가 나열되었고, 생성한 port가 조회되었으며, 없는 port는 오류를 반환 |
| `openstack port create/delete` | `set_network_ports` | ✅ | 생성 시 지정하지 않은 `security_groups`는 보내지 않으므로 Neutron이 프로젝트의 default 그룹을 적용(이전에는 빈 목록을 보내 보안 그룹 없는 port가 생성됨). `description`도 전달(이전에는 버려짐). 2026-11-23 UTC targeted check: `security_groups` 없이 만든 port가 프로젝트의 default 그룹과 description을 가짐. 삭제가 성공했고 port가 사라진 것을 확인 |
| `openstack network qos policy list` | `get_network_qos_policies` | ✅ | 프로젝트 소유 정책을 규칙과 함께 나열하고, 다른 프로젝트가 공유한 정책은 `shared_from_other_projects`에 따로 나열. 2026-11-21 UTC targeted check: 소유 정책이 규칙과 함께 나열됨. 2026-11-23 UTC targeted check: 다른 프로젝트가 공유한 정책이 규칙과 함께 `shared_from_other_projects`에 나열됨 |
| `openstack network qos policy show` | `get_network_qos_policies` (policy_name) | ✅ | 소유 정책과 다른 프로젝트가 공유한 정책. 규칙, `owned`, 공유 정책이면 `warning`을 반환. 2026-11-21 UTC targeted check: 소유 정책이 규칙과 함께 조회됨. 2026-11-23 UTC targeted check: 다른 프로젝트의 공유 정책이 `owned: false`, `warning`과 함께 조회되었고 그 정책의 변경은 거부됨 |
| `openstack network qos policy create` | `set_network_qos_policies` (action="create") | ✅ | `shared=true`는 정책을 모든 프로젝트에 공유하며 `warning`을 반환. 2026-11-21 UTC targeted check: 생성됨. 공유는 생성 시점이 아니라 `update`로 확인 |
| `openstack network qos policy set` | `set_network_qos_policies` (action="update") | ✅ | 프로젝트 소유 정책의 `new_name`, `description`, `shared`(`--share`/`--no-share`). `shared`를 생략하면 현재 값을 유지. 2026-11-21 UTC targeted check: 이름, 설명, 공유 켜기와 끄기를 다시 읽어 확인했고, 생략 시 공유 값이 유지됨. 2026-11-23 UTC targeted check: 다른 프로젝트의 네트워크가 사용하는 소유 정책의 공유 해제는 Neutron의 409가 오류로 반환됨 |
| `openstack network qos policy delete` | `set_network_qos_policies` (action="delete") | ✅ | 프로젝트 소유 정책만. 2026-11-21 UTC targeted check: 삭제 후 없음을 확인 |
| `openstack network qos rule create/set/delete` | `set_network_qos_policies` (action="add_rule"/"update_rule"/"delete_rule") | ✅ | 프로젝트 소유 정책만. `rule_type`: bandwidth_limit, dscp_marking, minimum_bandwidth, packet_rate_limit, minimum_packet_rate. `rule`은 JSON 객체이며 필드를 유형별로 검사. update와 delete는 `rule_id`로 정책에서 유형을 읽음. QoS 드라이버가 지원하지 않는 규칙 유형은 Neutron이 거부. 공유 정책의 규칙을 바꾸면 다른 프로젝트 리소스에도 즉시 적용됨. 2026-11-21 UTC targeted check: 다섯 유형의 규칙을 하나씩 추가하고, 대역폭 규칙 수정과 DSCP 규칙 삭제를 모두 다시 읽어 확인. 잘못된 DSCP 값은 Neutron이 거부 |
| `openstack network qos rule list` | `get_network_qos_policies` (policy_name) | ✅ | 규칙은 정책과 함께 반환됨. 2026-11-21 UTC targeted check: 규칙을 다시 읽어 확인 |
| `openstack port set/unset --qos-policy` | `set_network_qos_policies` (action="associate"/"disassociate", target_type="port") | ✅ | 프로젝트 소유 port만. 소유 정책과 공유 정책 모두 사용 가능. 실행 중인 트래픽에 즉시 적용됨. 다시 읽은 `qos_policy_id`가 기대값일 때만 성공이며, disassociate는 port가 지정한 정책을 쓰고 있어야 함. 실행 중인 VM port에서 2026-11-21 UTC targeted check(ML2/OVS, hybrid iptables firewall): 송수신 10 Mbps 정책이 `qvo` port에 `ingress_policing_rate` 10000과 `max-rate` 10000000인 linux-htb queue를 설정했고, 연결 해제 후 둘 다 제거됨. 처리량은 측정하지 않음. 다른 프로젝트의 port는 거부되었고 바뀌지 않음 |
| `openstack network set/unset --qos-policy` | `set_network_qos_policies` (action="associate"/"disassociate", target_type="network") | ✅ | port와 같은 규칙. port 단위 정책이 없는 네트워크의 모든 port에 적용됨. 2026-11-21 UTC targeted check: port가 없는 네트워크에서 연결과 해제를 다시 읽어 확인. 소속 port에 대한 적용은 확인하지 않음 |
| `openstack floating ip set/unset --qos-policy` | `set_network_qos_policies` (action="associate"/"disassociate", target_type="floating_ip") | ✅ | floating IP ID나 주소로 지정. L3 agent가 `fip_qos` 확장을 로드해야 함. 2026-11-21 UTC targeted check: port에 연결되지 않은 floating IP에서 주소로 연결과 해제를 다시 읽어 확인. 라우터 namespace에서의 적용은 확인하지 않음 |
| `openstack router set --qos-policy` / `--no-qos-policy` | `set_network_qos_policies` (action="associate"/"disassociate", target_type="router") | ✅ | 라우터 외부 게이트웨이. `network_id`와 `qos_policy_id`만 보내므로 fixed IP와 SNAT은 바뀌지 않음. 게이트웨이가 없는 라우터는 실패. L3 agent가 `gateway_ip_qos` 확장을 로드해야 함. 2026-11-21 UTC targeted check: 연결과 해제를 다시 읽어 확인했고, 게이트웨이 fixed IP와 SNAT은 그대로였으며, 게이트웨이 없는 라우터는 거부됨. 라우터 namespace에서의 적용은 확인하지 않음 |
| `openstack network agent list` | `get_service_status` (includes agents) | ✅ | agent 목록은 Neutron 정책에 따름. 2026-11-23 UTC targeted check에서 관리자로는 agent 4개가 모두 반환됨. `reader`로는 Neutron이 오류 없이 빈 목록을 반환하므로, agent 섹션이 비어 있어도 agent가 없다는 뜻은 아님 |
| `openstack network agent list` | `get_network_agents` | ✅ | Neutron이 반환하는 그대로의 모든 agent. 클라우드 전체 대상이며 보통 관리자 전용. 2026-11-24에 `set_network_agents` (action="list")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): agent 4개가 나열됨. `set_network_agents`로 metadata agent를 비활성화했다가 다시 활성화했고 다시 읽어 확인 |
| `openstack network agent set` | `set_network_agents` | ✅ | 클라우드 전체 agent 켜기/끄기. 보통 관리자 전용. 2026-11-23 UTC targeted check(관리자): metadata agent를 껐다가 다시 켰고 `is_admin_state_up`이 false, 그다음 true로 조회됨 |

### 3. 💾 **Storage (Cinder)**

Block Storage 서비스가 배포되어 있지 않으면 Cinder 볼륨, 스냅샷, 유형, 백업, 그룹,
QoS, transfer, 서버 볼륨 경로는 endpoint URL을 가린 채 "Block Storage (Cinder)
service is not available"이라는 명시적 오류를 보고합니다. 이 동작은 릴리스 3.7.3으로
Cinder가 없는 OpenStack 2026.1에서 live로 확인했습니다([검증](docs/validation.ko.md) 참고).
스토리지 코드는 그 이후 바뀌지 않았습니다.

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack volume list` | `get_volume_list` | ✅ | reader마다 소유한 볼륨 정확히 10개. 다른 테스트 프로젝트의 볼륨 ID는 반환하지 않음. `multiattach`와 `source_volid`는 SDK의 `is_multiattach`와 `source_volume_id` 필드를 읽음. 2026-11-10 targeted check: 이 필드들과 함께 나열됨 |
| `openstack volume show` | `get_volume_list` | ✅ | 목록 기반 클라이언트 측 필터링. get_volume_list 전용 필터 인자는 없음 |
| `openstack volume create/delete` | `set_volume` | ✅ | 볼륨 생성/삭제. 2026-11-10 targeted check: 1 GB 볼륨이 available에 도달했고 볼륨 2개가 삭제됨 |
| `openstack volume create --snapshot` | `set_volume` (action="create", `source_snapshot`) | ✅ | 프로젝트 스냅샷을 이름 또는 ID로 지정. `size`는 스냅샷보다 클 때만 보내며, 그렇지 않으면 볼륨은 스냅샷 크기를 따름. Cinder는 스냅샷과 다른 `volume_type`을 거부할 수 있음("requested type is not compatible"). 타입을 바꾸려면 볼륨을 이미지로 업로드한 뒤 그 이미지로 새 볼륨을 생성. 2026-11-22 UTC targeted check: 볼륨 부팅 서버 스냅샷이 가리키는 Cinder 스냅샷에서 만든 20 GB 볼륨이 스냅샷 크기로 available이 되었고, 없는 스냅샷은 거부됨. 스냅샷과 다른 `volume_type`은 다시 시도하지 않음 |
| `openstack image create --volume` | `set_volume` (action="upload_to_image", `image_name`, `disk_format`, `container_format`, `visibility`, `protected`) | ✅ | Cinder의 `os-volume_upload_image`: Cinder가 데이터를 Glance에 직접 복사하므로 이미지 데이터가 MCP 서버를 거치지 않으며, 파일 경로나 URL도 받지 않음. 호출당 프로젝트 소유 볼륨 하나. 볼륨은 available이어야 하며, in-use 볼륨은 `force=true`일 때만 허용(이미지가 일관되지 않을 수 있음)하며, Cinder는 `enable_force_upload=True`일 때만 이를 받아들임(기본값 False). Cinder가 거부하면 결과에 그 사실과 대안을 담음: 볼륨 부팅 서버에 `set_instance` action="snapshot", 그 스냅샷으로 볼륨 생성, 그다음 업로드(2026-11-23부터). 비동기: 이미지 ID와 현재 상태를 반환하므로 `get_image_detail_list`로 `active`를 확인. Glance에 볼륨 전체를 복사할 공간이 필요. 볼륨 부팅 서버 스냅샷의 0바이트 이미지를 데이터가 든 이미지로 바꾸려면 `source_snapshot`으로 볼륨을 만든 뒤 업로드. 2026-11-22 UTC targeted check: 20 GB 볼륨을 qcow2로 업로드해 이미지가 90초 만에 `queued`에서 `active`가 되었고(849,084,416바이트), 볼륨은 available로 돌아왔으며, 그 이미지로 만든 `vt-qos-test-fe-pergb-min` 볼륨이 available이고 부팅 가능으로 표시됨. 2026-11-23 UTC targeted check: `enable_force_upload`가 없는 클라우드에서 in-use 루트 볼륨에 `force=true`를 주자 그 설명이 반환되었고 이미지는 생성되지 않음. `visibility`, `protected`, `container_format`, 성공한 force 업로드, 이미지로 서버 부팅은 확인하지 않음 |
| `openstack volume create --source`, `openstack volume migrate`, `openstack volume transfer request create` | — | ❌ Not implemented | `set_volume`은 `source_volume`, `transfer_name`, `host`, `force_host_copy`, `lock_volume`, `backup_name`, `incremental`을 API 호출 전에 거부(이전에는 무시한 채 action을 실행). 백업은 `set_volume_backups` 사용 |
| `openstack volume set --size` | `set_volume` (action="extend") | ✅ | 양수 new_size가 size보다 우선하며 size는 대체값으로 남음. 테스트 볼륨이 요청한 크기와 available 상태에 도달. API가 요청을 받은 것만으로는 완료가 아님 |
| `openstack volume set` (other properties) | — | ❌ Not implemented | set_volume에는 modify/update action이 없으므로 이 미지원 action을 보내지 말 것 |
| `openstack volume type list` | `get_volume_types` | ✅ | 볼륨 유형 목록이며 비공개 유형도 포함(2026-11-23부터. Cinder는 따로 요청하지 않으면 관리자에게 공개 유형만 반환하므로 비공개 유형이 빠졌음). 조회에 실패하면 가짜 `standard` 유형 대신 오류를 반환. 2026-11-10 targeted check: 나열됨. 2026-11-23 UTC targeted check: 수정 후 비공개 유형이 나열됨 |
| `openstack volume type create/delete` | `set_volume_types` | ✅ | 볼륨 유형 관리. 보통 관리자 전용 |
| `openstack volume snapshot list` | `get_volume_snapshots` | ✅ | reader마다 소유한 기본 스냅샷 2개. API 최종 상태 확인 |
| `openstack volume snapshot create/delete` | `set_snapshot` | ✅ | member 계정의 명시적 MCP 스냅샷이 available에 도달했고 삭제됨. create의 `force`는 in-use 볼륨의 스냅샷을 만듦(crash-consistent). 2026-11-23 이전에는 도구가 이 옵션을 제공하지 않아 in-use 볼륨은 항상 거부됨. 작업 후 상태는 알 수 없는 리소스 유형으로 보고하지 않고 스냅샷을 찾아 확인. 복원/I/O는 주장하지 않음. 2026-11-10 targeted check (관리자): available에 도달했고 삭제됨. 2026-11-23 UTC targeted check: in-use 루트 볼륨에 `force` 없이 create하면 Cinder의 400이 반환되었고, `force=true`로는 스냅샷이 available에 도달한 뒤 삭제됨 |
| `openstack backup list` | `get_volume_backups` | ✅ | reader마다 소유한 available 백업 3개. 기본 백업은 실제 Cinder API로 생성 |
| `openstack volume backup show` | `get_volume_backups` (`backup_name`) | ✅ | 현재 프로젝트의 백업 하나를 이름 또는 ID로 조회. `all_projects`와 함께 쓸 수 없음. 2026-11-24에 `set_volume_backups` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): available 백업이 이름으로 조회되었고, 없는 이름은 오류를 반환 |
| `openstack backup create/delete` | `set_volume_backups` | ✅ | 볼륨 백업 관리. 2026-11-10 targeted check: 백업이 available에 도달했고 삭제됨 |
| `openstack volume backup restore` | `set_volume_backups` (action="restore") | ✅ | `volume_name`으로 이름을 지정한 새 볼륨이나 `volume_id`로 복원. `volume_id=`와 `volume=`(openstacksdk 4.14+) 두 restore 시그니처 모두에서 동작. 2026-11-10 targeted check (openstacksdk 4.22.0): 새 볼륨으로 복원되어 available에 도달. 기존 볼륨으로의 복원은 테스트하지 않음 |
| `openstack volume transfer request list` | `get_volume_transfers` | ✅ | 요청 목록만 제공하며 인증 키는 제외 |
| `openstack server volume list` | `get_server_volumes` | ✅ | 서버 볼륨 목록. 존재하지 않는 서버는 명시적 오류를 반환(이전에는 빈 성공). 2026-11-10 targeted check: 연결된 볼륨이 나열되었고 없는 서버는 오류를 반환 |
| `openstack server add/remove volume` | `set_server_volume` / `set_volume` (action="attach"/"detach") | ✅ | 두 경로 모두 두 member 프로젝트에서 in-use를 거쳐 available에 도달. 다른 프로젝트 대상은 거부. 게스트 I/O는 테스트하지 않음 |
| `openstack volume group list` | `get_volume_groups` | ✅ | Cinder generic group(API >= 3.13) 필요 |
| `openstack volume group show` | `get_volume_groups` (`group_name`) | ✅ | 현재 프로젝트의 그룹 하나를 이름 또는 ID로 조회. `all_projects`와 함께 쓸 수 없음. 2026-11-24에 `set_volume_groups` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): available 그룹이 이름으로 조회되고 목록에도 나옴 |
| `openstack volume group create` | `set_volume_groups` | ✅ | Create/delete. 생성에는 group_type과 volume_types 필요. list와 show는 `get_volume_groups` 사용 |
| `openstack volume qos list` | `get_volume_qos` | ✅ | Cinder QoS 사양. 클라우드 정책을 따름 |
| `openstack volume qos show` | `get_volume_qos` (`qos_name`) | ✅ | 사양 하나와 현재 Volume Type 연결을 표시. 2026-11-23 UTC targeted check: 테스트 유형 2개의 연결을 다시 읽어 확인 |
| `openstack volume qos create` | `set_volume_qos` | ✅ | 사양 Create/set/delete. list와 show는 `get_volume_qos` 사용. 생성 시 Volume Type을 자동 연결하지 않으며 명시적 `associate` action을 사용 |
| `openstack volume qos associate` | `set_volume_qos` (action="associate") | ✅ | 이름 또는 ID로 사양을 Volume Type에 연결한 뒤 연결을 다시 읽고 `accepted`와 `confirmed`를 구분해 보고. 2026-11-23부터 비공개 Volume Type도 찾음(이전에는 공개 유형만). 2026-11-23 UTC targeted check: 이름과 ID로 한 연결이 확인되었고, 수정 후 비공개 유형도 이름으로 연결됨 |
| `openstack volume qos disassociate` | `set_volume_qos` (action="disassociate") | ✅ | 이름 또는 ID로 Volume Type 하나의 연결을 해제하고 연결을 다시 읽음. 2026-11-23 UTC targeted check: 연결 2개 중 하나를 해제하고 확인. 수정 후 비공개 유형도 해제됨 |
| `openstack volume qos disassociate --all` | `set_volume_qos` (action="disassociate_all") | ✅ | 모든 Volume Type 연결을 해제하고 연결을 다시 읽음. 2026-11-23 UTC targeted check: 연결 2개가 모두 해제된 것을 확인 |

### 4. 🖼️ **Image (Glance)**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack image list` | `get_image_detail_list` | ✅ | 이미지 목록. 조회에 실패하면 빈 목록 대신 오류를 반환. 2026-11-10 targeted check: 나열됨 |
| `openstack image show` | `get_image_detail_list` (`image_name`) | ✅ | 이름이나 ID가 일치하는 이미지를 같은 visibility 필터 목록(현재 프로젝트 소유, public, community, shared 이미지. 다른 프로젝트의 private 이미지는 `all_projects=true` 필요)에서 반환하며, 각 행에 `properties`와 `tags`가 있음. 없는 이미지는 오류. 이름 필터와 `tags`는 2026-11-24에 `set_image_metadata`와 `set_image_visibility`의 `show`(Glance가 반환한 모든 이미지를 읽었음)를 옮기면서 추가됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 이미지가 property와 함께 이름으로 반환되었고, 없는 이름은 오류를 반환 |
| `openstack image create` | `set_image` (action="create") | ✅ | min_disk, min_ram, properties를 가진 이미지 레코드만 생성. 이미지 데이터는 업로드하지 않으므로 이미지는 `queued`에 머물고 서버를 부팅할 수 없음 |
| `openstack image create --file` / `--import` | — | ❌ Not implemented | 이미지 데이터를 업로드하거나 import하는 도구가 없음. Cinder 볼륨이나 스냅샷으로 이미지를 만들려면 `set_volume` (action="upload_to_image") 사용 |
| `openstack image delete` | `set_image` (action="delete") | ✅ | 현재 프로젝트가 소유한 이미지만. 다른 프로젝트의 public, shared, community 이미지는 거부(이전에는 허용). 소유 이미지 삭제는 2026-11-22 targeted check를 통과함. 2026-11-23 UTC targeted check: 다른 프로젝트의 public 이미지는 거부되었고 그대로 남음 |
| `openstack image set` | `set_image` (action="update") | ✅ | 현재 프로젝트가 소유한 이미지만(이전에는 보이는 모든 이미지). property를 추가해도 이미지의 다른 사용자 property가 유지됨(2026-11-22 이전에는 삭제됨). 소유 이미지에서 2026-11-22 targeted check를 통과함. 2026-11-23 UTC targeted check: 다른 프로젝트의 public 이미지는 거부되었고 property가 바뀌지 않음 |
| `openstack image save` | — | ❌ Not implemented | `set_image`는 create, delete, update만 지원하며 다운로드 action은 없음 |
| `openstack image add project` | `set_image_members` (action="add") | ✅ | shared 가시성 이미지에 프로젝트 추가 |
| `openstack image member list` | `get_image_members` | ✅ | 이미지 멤버 목록 |
| `openstack image member create` | `set_image_members` | ✅ | 이미지 멤버 관리 |
| `openstack image set --property` | `set_image_metadata` (action="set") | ✅ | 현재 프로젝트가 소유한 이미지에만 적용(이전에는 보이는 모든 이미지). 소유 이미지에 property를 추가하면서 나머지를 유지하는 `set`은 2026-11-22 targeted check를 통과함. 2026-11-23 UTC targeted check: 다른 프로젝트의 public 이미지에 대한 `set`은 거부되었으며 property가 바뀌지 않음. property와 tag는 `get_image_detail_list`로 읽음(`set_image_metadata` action="show"는 2026-11-24에 제거됨) |
| `openstack image set --public/private` | `set_image_visibility` (action="set") | ✅ | 현재 프로젝트가 소유한 이미지에만 적용(이전에는 보이는 모든 이미지). 2026-11-23 UTC targeted check: 소유 이미지가 private에서 shared로 바뀜. 다른 프로젝트의 public 이미지에 대한 `set`은 거부되었고 public으로 남음. visibility는 `get_image_detail_list`로 읽음(`set_image_visibility` action="show"는 2026-11-24에 제거됨) |

### 5. 👥 **Identity (Keystone)**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack user list` | `get_user_list` | ✅ | 현재 프로젝트에 역할이 할당된 사용자이며 도메인의 모든 사용자가 아님. reader는 Keystone이 거부하며 명시적 실패를 반환. 사용자마다 `description`을 표시. Keystone이 반환하지 않는 email과 시각은 `null`(이전에는 "N/A"). 2026-11-23 UTC targeted check(관리자): 프로젝트 사용자가 나열되었고, 새 사용자는 프로젝트 역할을 받은 뒤 description과 함께 나타남 |
| `openstack user show` | `get_user_list` | ✅ | 사용자 하나를 조회하는 기능은 없으며 프로젝트 사용자 목록에서 읽음. 2026-11-23 UTC targeted check: 위 행과 같음 |
| `openstack user create/delete` | `set_users` | ✅ | 비밀번호는 서버 환경 변수에서 읽음. 역할은 부여하지 않음 |
| `openstack project list` | `get_project_details` (`all_projects=true`) | ✅ | `all_projects`가 없으면 현재 프로젝트와 그 리소스 수만 반환. `all_projects=true`이고 `ALLOW_CROSS_PROJECT_READ=true`이면 Keystone 정책이 허용하는 모든 프로젝트의 요약 반환. 2026-11-13 targeted check: 관리자는 세 프로젝트를 나열했고, `member`는 Keystone 정책 거부 실패를 받음 |
| `openstack project show` | `get_project_details` (name param) | ✅ | `all_projects`가 없으면 현재 프로젝트만. `all_projects=true`이고 이름이나 ID가 한 프로젝트와 일치하면 다른 프로젝트를 포함해 그 프로젝트의 상세와 리소스 수 반환. 2026-11-13 targeted check: 관리자가 본 다른 두 프로젝트의 수가 API로 직접 센 값과 일치했고, `member`는 Keystone 정책 거부 실패를 받음 |
| `openstack project create/delete` | `set_project` | ✅ | 프로젝트 관리. `update`는 설명을 바꾸고, `enable`이나 `disable`이 있으면 활성 상태를 바꿈. `enable`과 `disable`은 `null`을 생략과 같이 받음(2026-11-30부터). 2026-11-30 UTC 확인(Kolla 2026.2 랩, MCP 클라이언트 경유): 프로젝트를 생성, 수정, 비활성화, 재활성화했고, `enable` `null`은 비활성 프로젝트를 그대로 두었으며, 프로젝트를 삭제함 |
| `openstack project create --parent`, `openstack project set --tag` | — | ❌ Not implemented | `set_project`는 `parent`와 `tags`를 API 호출 전에 거부(이전에는 무시한 채 action을 실행) |
| `openstack role list` | `get_roles` | ✅ | Keystone 역할 목록. 정책을 따름. 2026-11-24에 `set_roles` (action="list")에서 옮겨졌고 변경 도구 없이도 등록됨. 역할 할당은 `get_role_assignments`로 나열. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 나열됨 |
| `openstack role assignment list` | `get_role_assignments` | ✅ | 조회에 실패하면 가짜 할당 대신 오류를 반환. 2026-11-10 targeted check: 관리자로 나열됨. 이전 회차에서는 reader 역할이 Keystone 정책에 의해 거부됨 |
| `openstack role create` | `set_roles` (action="create") | ✅ | 역할 생성 |
| `openstack role delete` | — | ❌ Not implemented | `set_roles`는 create만 지원 |
| `openstack domain list` | `get_domains` | ✅ | Keystone 정책을 따름 |
| `openstack domain show` | `get_domains` (`domain_name`) | ✅ | 도메인 하나를 이름 또는 ID로 조회. 2026-11-24에 `set_domains` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 도메인이 조회되었고, 없는 이름은 오류를 반환 |
| `openstack domain create/delete` | `set_domains` | ✅ | 삭제 전에 update로 명시적으로 비활성화해야 함 |
| `openstack group list` | `get_identity_groups` | ✅ | Keystone 정책을 따름 |
| `openstack group show` | `get_identity_groups` (`group_name`, `domain_id`) | ✅ | `domain_id`(기본값 `default`) 안에서 그룹 하나를 이름 또는 ID로 조회. 2026-11-24에 `set_identity_groups` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 그룹이 조회되었고, 없는 이름은 오류를 반환 |
| `openstack group create/delete` | `set_identity_groups` | ✅ | 그룹 관리 |
| `openstack service list` | `get_service_status` | ✅ | Nova와 Cinder 서비스, Neutron agent, Heat engine(Heat 서비스 API)을 heartbeat와 함께 나열하고, Glance와 Heat API, 그리고 카탈로그에 있으면 Octavia, Barbican, Aodh, Gnocchi API를 probe함. probe 행에는 `check: api_probe`가 있고 host와 `updated_at`은 null, `checked_at`은 UTC. `summary.running_services`는 서비스 레코드만, `summary.api_probes`는 probe를 셈(2026-11-23부터. 이전에는 Glance와 Heat 행이 host "unknown"과 서버의 로컬 시각을 가졌고, heat-engine과 다른 서비스는 빠졌으며, 연결 실패 시 고정된 `nova-compute`와 `neutron-server` 행을 반환함). Compute와 volume 서비스의 zone은 SDK의 `availability_zone` 필드를 읽음. 2026-11-23 UTC targeted check: 관리자로는 모든 레코드와 probe 6개가 반환되었고, Glance API 컨테이너를 멈춘 동안에는 probe가 오류를 보고함. `reader`로는 Nova, Cinder, Heat engine 섹션이 403 행을, Barbican probe가 403을 반환했고, Neutron은 오류 없이 agent를 반환하지 않음(거부가 아니라 빈 목록) |
| `openstack service list` (Keystone catalog) | `get_services` | ✅ | Keystone 서비스 카탈로그. `enabled`는 SDK의 `is_enabled` 필드를 읽음(이전에는 모든 서비스가 enabled로 보임). 2026-11-24에 `set_services`에서 이름을 바꿨고 변경 도구 없이도 등록됨. 2026-11-10 `set_services`로 한 targeted check: enabled 값이 Keystone과 일치. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 카탈로그가 나열됨 |
| `openstack service create/delete` | — | ❌ Not implemented | 서비스 카탈로그를 바꾸는 도구는 없음 |
| `openstack endpoint list` | — | ❌ Not implemented | Keystone endpoint 카탈로그를 나열하는 도구는 없음. `get_service_status`는 endpoint를 읽지 않고 Glance와 Heat API의 응답 여부만 확인(2026-11-23 정정. 이전 매핑은 endpoint를 포함한다고 표기) |

### 6. 🔥 **Orchestration (Heat)**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack stack list` | `get_heat_stacks` | ✅ | 스택의 프로젝트 ID나 Heat self link가 현재 프로젝트와 일치해야 하며, 알 수 없거나 다른 프로젝트 소유인 스택은 제외. 자기 프로젝트와 다른 프로젝트의 테스트 스택으로 확인. `owner`는 SDK의 `owner_id` 필드를 읽음. Heat endpoint가 없는 경우를 포함해 조회에 실패하면 가짜 스택 대신 오류를 반환(2026-11-23 이전에는 endpoint가 없으면 가짜 `heat-service-unavailable` 스택을 반환). Heat 스택 목록에는 `timeout_mins`가 없어 표시하지 않으며, 정해지지 않은 시각과 owner는 "unknown" 대신 `null`(2026-11-23부터, 단위 테스트만 거침). 2026-11-10 targeted check: 소유한 테스트 스택이 나열됨 |
| `openstack stack show` | `get_heat_stacks` | ✅ Partial | 반환된 목록에서 대상을 골라야 하며 이름/필터 파라미터는 없음. 리소스/이벤트/템플릿/출력 조회는 get_heat_stack_details 사용 |
| `openstack stack create` | `set_heat_stack` (action="create") | ✅ | 스택 생성. 2026-11-10 targeted check: CREATE_COMPLETE에 도달. `files`(provider/중첩 템플릿용, 파일 이름과 내용의 JSON 객체): 2026-11-15 3.9.1 targeted check에서 `files`의 중첩 템플릿으로 멤버를 만든 AutoScalingGroup이 생성되었고 Aodh 알람으로 확장·축소됨. `timeout_mins`: 같은 점검에서 스택에 90으로 조회됨. `environment`: 2026-11-23 UTC targeted check에서 `parameter_defaults`와 `files`의 중첩 템플릿을 가리키는 `resource_registry` 별칭이 적용됨. 서버는 `files`를 위해 로컬 경로나 URL을 읽지 않음. AutoScalingGroup 멤버를 `OS::Heat::Stack`으로 만들면 Aodh 알람에 의한 확장이 실패함(Keystone이 trust 재위임을 금지). `files`에 넣은 중첩 템플릿을 사용. Aodh 알람 동작: 템플릿과 `files`에 있는 `OS::Aodh::*` 리소스의 `alarm_actions`, `ok_actions`, `insufficient_data_actions`가 스케일링 정책의 `signal_url`을 `trust+` 접두어 없이 쓰면 요청을 보내기 전에 거부함(`trust+`가 없으면 Aodh가 토큰 없이 Heat를 호출해 그룹이 확장되지 않음). `alarm_url`은 heat-api-cfn이 필요하므로 `warnings` 항목과 함께 허용함. `get_param`으로 넘어온 값은 검사하지 않음. 이 검사는 단위 테스트로만 확인함(⚠️ Live unverified) |
| `openstack stack delete` | `set_heat_stack` (action="delete") | ✅ | 다른 프로젝트 스택의 삭제는 거부. 소유권 변경 후 소유 스택 삭제 완료. 2026-11-10 targeted check: 삭제됨 |
| `openstack stack update` | `set_heat_stack` (action="update") | ✅ | 스택 소유권이 일치해야 함. 기본 `PUT`은 스택 정의를 교체하므로 넘기지 않은 파라미터는 템플릿 기본값으로 돌아감. 결과는 SDK의 `status` 필드를 읽음(이전에는 Heat가 update를 받아들인 뒤에도 도구가 실패로 보고). 2026-11-10 targeted check: 소유 스택 update가 접수된 것으로 보고되었고 UPDATE_COMPLETE에 도달. `files`, `environment`, `timeout_mins`: 2026-11-23 UTC targeted check에서 중첩 템플릿 변경, 새 `parameter_defaults`, `timeout_mins=20`을 넣은 update가 UPDATE_COMPLETE에 도달. output에 새 값이 나타났고 넘기지 않은 파라미터는 기본값으로 돌아갔으며, Heat에서 20으로 조회됨. create와 같은 Aodh 알람 동작 검사(⚠️ Live unverified) |
| `openstack stack update --existing` | `set_heat_stack` (action="update", `existing=true`) | ✅ | 저장된 템플릿, 파라미터, files, environment를 유지하고 넘긴 필드만 바꾸는 `PATCH`. 템플릿은 선택 사항. 2026-11-23 UTC targeted check: 파라미터 하나만 바뀌었고, 저장된 environment 값과 중첩 리소스는 유지됨(랜덤 값이 그대로). Aodh 알람 동작 검사는 넘긴 템플릿과 `files`만 대상으로 함(⚠️ Live unverified) |
| `openstack stack suspend/resume` | — | ❌ Not implemented | set_heat_stack은 create, delete, update, validate만 지원 |
| `openstack orchestration template validate` | `set_heat_stack` (action="validate") | ✅ | 템플릿을 `files`, `environment`와 함께 Heat의 `/validate`로 보냄. 스택 이름은 표시용일 뿐임. 2026-11-15 3.9.1 targeted check: `files`에 중첩 멤버 템플릿을 넣은 템플릿이 통과. create와 같은 Aodh 알람 동작 검사(⚠️ Live unverified) |
| `openstack stack resource list` | `get_heat_stack_details` (section="resources") | ✅ | 실제 Heat 리소스. `nested_depth`(`-n`에 해당)는 Heat API를 직접 읽고 중첩 행에 `parent_resource`를 붙임. 2026-11-23 이전에는 openstacksdk가 이 값을 버려 최상위 리소스만 반환됨. 2026-11-23 UTC targeted check: 수정 후 depth 1에서 중첩 리소스가 상위 리소스와 함께 반환됨 |
| `openstack stack event list` | `get_heat_stack_details` (section="events") | ✅ | 소유권 변경 후 소유 스택의 이벤트를 조회. `nested_depth`: 2026-11-23 UTC targeted check에서 중첩 스택의 이벤트가 반환됨 |
| `openstack stack template show` | `get_heat_stack_details` (section="template") | ✅ | 소유권 변경 후 소유 스택의 템플릿을 조회 |
| `openstack stack output list` | `get_heat_stack_details` (section="outputs") | ✅ | 소유권 변경 후 소유 스택의 출력을 조회 |

### 7. ⚖️ **Load Balancer (Octavia)**

Octavia 도구는 openstacksdk의 속성 이름(`is_admin_state_up`, `is_enabled`, 리스너의
`load_balancer_id`, L7 규칙의 `rule_value`, 복수형 quota 필드)을 읽고, 풀 멤버는
`members(pool)`로 나열하며, L7 규칙은 `create_l7_rule(policy, ...)`로 만들고,
리스너를 로드밸런서별로 필터링합니다. 이 수정 사항은 실제 openstacksdk 리소스
객체로 단위 테스트만 했는데, 당시에는 어떤 live 테스트 클라우드에도 Octavia가
없었습니다. ✅로 표시된 행은 이후 Octavia가 있는 Kolla-Ansible 클라우드에서 비고에
적힌 대로 라이브로 확인했습니다.

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack loadbalancer list` | `get_load_balancer_list` | ✅ | 페이지 처리를 지원하는 로드밸런서 목록. 한 번 호출에 최대 `LIST_MAX_LIMIT`개 반환(기본값 100, 이전에는 고정 200). 2026-12-04에 `include_all` 제거(위의 목록 페이지 처리 참고). `vip_qos_policy_id`, `flavor_id`, `availability_zone`을 표시. Octavia가 아직 정하지 않은 시각은 `null`(이전에는 문자열 "None"). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): Octavia flavor와 가용 영역을 지정해 만든 로드밸런서가 두 값과 함께 나열되었고, 새 로드밸런서의 `updated_at`이 `null`로 조회됨 |
| `openstack loadbalancer show` | `get_load_balancer_details` | ✅ | 2026-11-12 Octavia targeted read check 통과. `vip_qos_policy_id`를 포함한 로드밸런서 상세 정보. 풀은 각 풀의 `listeners` 참조로 리스너에 연결. 2026-11-22 UTC targeted check: `vip_qos_policy_id`가 표시됨. 결과의 `flavor_id`와 `availability_zone`: 2026-11-23 UTC targeted check에서 둘 다 다시 읽어 확인 |
| `openstack loadbalancer create` | `set_load_balancer` (action="create") | ✅ | 로드밸런서 생성. `admin_state_up` 기본값은 true. 2026-11-22 UTC targeted check: amphora 로드밸런서 하나가 586초(TCG) 만에 ACTIVE가 됨. `provider`, `flavor_id`, `availability_zone`은 확인하지 않음 |
| `openstack loadbalancer delete` | `set_load_balancer` (action="delete") | ✅ | 로드밸런서 삭제. 2026-11-22 UTC targeted check: cascade 삭제가 수락되었고 로드밸런서가 없음을 확인. cascade 없는 삭제는 확인하지 않음 |
| `openstack loadbalancer set` | `set_load_balancer` (action="set"/"update") | ✅ | `name`, `description`, `admin_state_up`, `vip_qos_policy`. `admin_state_up`은 지정했을 때만 보냄. 2026-11-22 이전에는 모든 `set`이 `admin_state_up=true`도 보내 비활성화된 로드밸런서를 다시 활성화할 수 있었음. 2026-11-22 UTC targeted check: `admin_state_up=false`로 비활성화한 뒤 description만 바꾼 `set` 후에도 비활성 상태가 유지됨. 이름 변경은 확인하지 않음 |
| `openstack loadbalancer stats show` | `get_load_balancer_status` (`lb_name_or_id`) | ✅ | 로드밸런서 통계. 상태 트리와 함께 반환. 2026-11-24에 `set_load_balancer` (action="stats")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-23 UTC `set_load_balancer`로 한 targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): VIP로 HTTP 요청 6건을 보낸 뒤 연결 수와 바이트 카운터가 증가함. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): ACTIVE 로드밸런서의 상태 트리와 함께 반환됨. 트래픽은 보내지 않아 카운터는 확인하지 않음 |
| `openstack loadbalancer status show` | `get_load_balancer_status` (`lb_name_or_id`) | ✅ | Octavia 상태 트리(`GET /lbaas/loadbalancers/{id}/status`): 리스너, pool, 멤버, 헬스 모니터와 각 상태. 이전에는 로드밸런서 자체 상태만 반환했음. 2026-11-24에 `set_load_balancer` (action="status")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-16 `set_load_balancer`로 한 targeted check: 멤버 2개인 pool 하나를 공유하는 리스너 2개와 로드밸런서가 모두 ACTIVE/ONLINE으로 반환됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 리스너, pool, 멤버, 헬스 모니터를 가진 ACTIVE 로드밸런서의 상태 트리를 반환 |
| `openstack loadbalancer failover` | `set_load_balancer` (action="failover") | ✅ | 로드밸런서 failover. 비동기. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): amphora가 교체되었고 390초 뒤 로드밸런서가 다시 ACTIVE가 되었으며, VIP를 통한 HTTP와 L7 리다이렉트 트래픽이 계속 동작함 |
| `openstack loadbalancer unset` | `set_load_balancer` (action="unset") | ✅ | `description` 또는 `vip_qos_policy`를 해제(다음 행 참고). 2026-11-23 UTC targeted check: `description` 해제를 다시 읽어 확인 |
| `openstack loadbalancer create/set/unset --vip-qos-policy-id` | `set_load_balancer` (action="create"/"set"/"unset", `vip_qos_policy`) | ✅ Partial | 프로젝트가 소유하거나 공유받은 Neutron QoS policy를 이름 또는 ID로 지정하며, Octavia의 `vip_qos_policy_id`로 보냄. amphora provider에서는 Octavia가 VIP port가 아니라 amphora VRRP port에 적용하며 규칙 유형은 검사하지 않음. `unset`은 현재 연결된 policy를 지정해야 하며 `warning`을 반환. Heat의 `OS::Octavia::LoadBalancer`(2025.1)에는 QoS 속성이 없으므로 스택 생성 후 이 도구로 연결. 2026-11-22 UTC targeted check(Octavia 16.1.1, amphora 1대, ML2/OVS): DSCP policy를 지정한 `create`와 대역폭 policy로 바꾼 `set`이 각각 ACTIVE가 되었고, 로드밸런서와 VRRP port 모두에서 해당 policy를 다시 읽어 확인. 없는 policy와 연결되지 않은 policy의 `unset`은 거부됨. `unset`은 로드밸런서의 `vip_qos_policy_id`를 비웠지만 VRRP port에는 대역폭 policy가 남음: Octavia의 update flow가 새 값을 저장하기 전에 QoS를 적용하면서 저장된 policy로 대체하기 때문. 2026-11-23 UTC targeted check: 다른 프로젝트가 공유한 policy로 바꾼 `set`이 ACTIVE가 되었고, 로드밸런서와 VRRP port(`set_network_ports` `all_projects=true`, 지금은 `get_network_ports`로 조회)에서 그 policy를 다시 읽어 확인. DSCP 마킹과 속도는 측정하지 않음 |
| **리스너 관리** | | | |
| `openstack loadbalancer listener list` | `get_load_balancer_listeners` | ✅ | 로드밸런서의 리스너 목록. `provisioning_status`, `operating_status`, `default_tls_container_ref`, `sni_container_refs`, `connection_limit` 표시. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): HTTP 리스너가 `connection_limit` 100과 함께 나열됨 |
| `openstack loadbalancer listener create` | `set_load_balancer_listener` (action="create") | ✅ | 리스너 생성(HTTP/HTTPS/TCP/UDP). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): HTTP 리스너가 ACTIVE가 되었고 트래픽을 처리함 |
| `openstack loadbalancer listener create --protocol TERMINATED_HTTPS --default-tls-container-ref --sni-container-refs` | `set_load_balancer_listener` (action="create"/"set", `default_tls_container_ref`, `sni_container_refs`) | ✅ | Barbican 시크릿 또는 certificate 컨테이너를 이름, ID, href로 지정(이름은 href로 변환). `TERMINATED_HTTPS`에서는 `default_tls_container_ref` 필수. 인증서 오류에는 사전 조건 안내가 붙음. [Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md) 참고. 2026-11-15 targeted check(OpenWebUI, 단일 계정): 자체 서명 시크릿을 이름으로, 기존 HTTP pool을 지정한 443 포트 `TERMINATED_HTTPS` 리스너가 HTTP 리스너와 함께 ACTIVE/ONLINE이 됨. 같은 날 Claude 클라이언트로 같은 방식의 시크릿과 리스너를 새로 만든 실행에서, floating IP와 VIP에 대한 `curl -vk`가 그 인증서로 TLSv1.3 핸드셰이크를 마치고(h2 협상) HTTP 멤버 2대 각각에서 HTTP 200을 받음. 2026-11-23 UTC targeted check: 기본 인증서와 `sni_container_refs` 인증서 하나를 지정하자 SNI를 보내지 않은 클라이언트는 기본 인증서를, SNI 이름을 보낸 클라이언트는 SNI 인증서를 받음. 다른 `default_tls_container_ref`로 바꾼 `set`은 SNI 없이 제공되는 인증서를 바꿈 |
| `openstack loadbalancer listener delete` | `set_load_balancer_listener` (action="delete") | ✅ | 리스너 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 삭제되어 목록에서 사라짐 |
| `openstack loadbalancer listener show` | `get_load_balancer_listeners` | ✅ | 리스너 상세 정보. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 조회됨. `set_load_balancer_listener` action="show"에는 `connection_limit`이 없었으며 2026-11-23부터 표시(같은 날 이후 점검에서 200으로 조회됨). 이 action은 2026-11-24에 제거되었고 `get_load_balancer_listeners`가 같은 필드를 표시 |
| `openstack loadbalancer listener set` | `set_load_balancer_listener` (action="set"/"update") | ✅ | 리스너 속성 변경. 지정한 값만 보냄(2026-11-22 이전에는 모든 update가 `admin_state_up=true`도 보냈음). 2026-11-22 UTC targeted check: 비활성화된 리스너에 이름만 바꾼 `set` 후에도 비활성 상태가 유지됨. 다른 속성은 확인하지 않음 |
| `openstack loadbalancer listener stats show` | `get_load_balancer_status` (`listener_name_or_id`) | ✅ | 리스너 통계(`request_errors` 포함). 2026-11-24에 `set_load_balancer_listener` (action="stats")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-23 UTC `set_load_balancer_listener`로 한 targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): HTTP 요청 6건 뒤 연결 6건이 집계됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): HTTP 리스너에 대해 반환됨. 트래픽은 보내지 않아 카운터는 확인하지 않음 |
| `openstack loadbalancer listener unset` | `set_load_balancer_listener` (action="unset") | ✅ | 설명, 연결 제한(무제한으로 복귀), 기본 pool을 해제. 해제할 필드에 아무 값이나 넘김. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 설명이 해제되었고 `connection_limit`이 -1로 조회됨 |
| **풀 관리** | | | |
| `openstack loadbalancer pool list` | `get_load_balancer_pools` | ✅ | 2026-11-12 Octavia targeted read check 통과. 풀 목록(전체 또는 리스너별). Octavia 응답의 `listener_ids`, `loadbalancer_ids`, `health_monitor_id` 표시 |
| `openstack loadbalancer pool create` | `set_load_balancer_pool` (action="create") | ✅ | 알고리즘을 지정한 풀 생성. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): `ROUND_ROBIN` HTTP 풀이 ACTIVE가 되었고 트래픽을 처리함 |
| `openstack loadbalancer pool delete` | `set_load_balancer_pool` (action="delete") | ✅ | 풀 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 남은 멤버와 함께 삭제되어 목록에서 사라짐 |
| `openstack loadbalancer pool set` | `set_load_balancer_pool` (action="set") | ✅ | 풀 속성 변경. 지정한 값만 보내며 바꿀 값이 없는 `set`은 거부(2026-11-22 이전에는 모든 update가 `admin_state_up=true`와 `lb_algorithm=ROUND_ROBIN`도 보냈음). 2026-11-22 UTC targeted check: 이름만 바꾼 `set` 후에도 `LEAST_CONNECTIONS`와 비활성 상태가 유지되었고, 빈 `set`은 거부됨 |
| `openstack loadbalancer pool create/set --enable-tls --ca-tls-container-ref --crl-container-ref --tls-version --tls-ciphers --alpn-protocol` | `set_load_balancer_pool` (action="create"/"set", `tls_enabled`, `ca_tls_container_ref`, `crl_container_ref`, `tls_versions`, `tls_ciphers`, `alpn_protocols`) | ✅ | Backend re-encryption. 인증서 참조는 Barbican 이름, ID, href로 지정. pool 결과에 이 필드들이 표시됨. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): `tls_versions`, `tls_ciphers`, `alpn_protocols`를 설정하고 다시 읽어 확인. 테스트 CA가 발급한 인증서로 HTTPS를 제공하는 멤버에 대해: 그 CA를 `ca_tls_container_ref`로 지정하면 VIP가 멤버의 응답(200)을 반환했고, 다른 CA면 503, 멤버 인증서를 폐기한 CRL이면 503, 같은 CA의 빈 CRL이면 200을 반환함. [Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md#멤버까지의-tls) 참고 |
| `openstack loadbalancer pool create/set --tls-container-ref` | `set_load_balancer_pool` (`tls_container_ref`) | ✅ | Backend re-encryption의 client authentication: mutual TLS(mTLS)를 요구하는 멤버에 제시할 클라이언트 인증서. openstacksdk의 pool에는 이 필드가 없어 이 값이 있는 요청은 Octavia API로 직접 보냄. `pool_name_or_id`를 준 `get_load_balancer_pools`가 Octavia 응답에서 읽음(2026-11-24까지는 `set_load_balancer_pool` action="show"). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 테스트 CA의 클라이언트 인증서를 요구하는 멤버에 대해, `tls_container_ref`가 없으면 VIP가 502를 반환했고, 그 클라이언트 인증서를 담은 certificate 컨테이너로 `set`한 뒤에는 200을 반환했으며 멤버가 클라이언트 인증서의 CN을 보고함 |
| `openstack loadbalancer pool show` | `get_load_balancer_pools` | ✅ | 2026-11-12 Octavia targeted read check 통과. 풀 상세 정보(`listener_ids`, `loadbalancer_ids`, `health_monitor_id` 포함) |
| `openstack loadbalancer pool show` (pool 하나) | `get_load_balancer_pools` (`pool_name_or_id`) | ✅ | pool 하나를 `provisioning_status`, `operating_status`, 멤버, 목록에는 없는 클라이언트 인증서 `tls_container_ref`와 함께 조회. 2026-11-24에 `set_load_balancer_pool` (action="show")에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): ACTIVE pool이 `provisioning_status`, `operating_status`, `tls_container_ref`와 함께 조회됨 |
| `openstack loadbalancer pool stats show` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer pool unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **멤버 관리** | | | |
| `openstack loadbalancer member list` | `get_load_balancer_pool_members` | ✅ | 풀 멤버 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): HTTP 헬스 모니터가 있을 때 HTTP를 제공하는 멤버는 `ONLINE`, 웹 서버가 없는 멤버는 `ERROR` |
| `openstack loadbalancer member create` | `set_load_balancer_pool_member` (action="create") | ✅ | 풀 멤버 생성. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 멤버 2개가 ACTIVE가 됨 |
| `openstack loadbalancer member delete` | `set_load_balancer_pool_member` (action="delete") | ✅ | 풀 멤버 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 삭제되어 목록에서 사라짐 |
| `openstack loadbalancer member set` | `set_load_balancer_pool_member` (action="set") | ✅ | 풀 멤버 속성 변경. 지정한 값만 보내고 `weight=0`을 허용하며 바꿀 값이 없는 `set`은 거부(2026-11-22 이전에는 모든 update가 `admin_state_up=true`, `backup=false`, 그리고 지정하지 않으면 `weight=1`도 보냈음). 2026-11-22 UTC targeted check: 이름만 바꾼 `set` 후에도 weight 10, 비활성 상태, `backup=true`가 유지되었고, `weight=0`이 적용됨 |
| `openstack loadbalancer member show` | `get_load_balancer_pool_members` | ✅ | 풀 멤버 상세 정보. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 운영 상태와 함께 조회됨 |
| `openstack loadbalancer member unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **헬스 모니터 관리** | | | |
| `openstack loadbalancer healthmonitor list` | `get_load_balancer_health_monitors` | ✅ | 2026-11-12 Octavia targeted read check 통과. 헬스 모니터 목록(전체 또는 풀별). Octavia 응답의 `pool_ids` 표시 |
| `openstack loadbalancer healthmonitor create` | `set_load_balancer_health_monitor` (action="create") | ✅ | 헬스 모니터 생성. non-terminated HTTPS(TLS passthrough) pool용 `TLS-HELLO` 타입 포함. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): HTTP 모니터가 ACTIVE가 되었고 멤버 운영 상태를 정함. HTTPS passthrough pool의 `TLS-HELLO` 모니터는 HTTPS 멤버를 `ONLINE`으로 표시했고, 클라이언트는 VIP를 통해 멤버 자신의 인증서를 받음 |
| `openstack loadbalancer healthmonitor delete` | `set_load_balancer_health_monitor` (action="delete") | ✅ | 헬스 모니터 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 삭제되어 목록에서 사라짐 |
| `openstack loadbalancer healthmonitor set` | `set_load_balancer_health_monitor` (action="set") | ✅ | 헬스 모니터 변경. 지정한 값만 보내며 바꿀 값이 없는 `set`은 거부(2026-11-22 이전에는 모든 update가 `admin_state_up=true`와 기본 주기 및 HTTP 값도 보냈음). 2026-11-22 UTC targeted check: 이름만 바꾼 `set` 후에도 delay 30, timeout 7, 재시도 4/5, `HEAD /health`, `200-204`, 비활성 상태가 유지됨 |
| `openstack loadbalancer healthmonitor show` | `get_load_balancer_health_monitors` | ✅ | 2026-11-12 Octavia targeted read check 통과. 헬스 모니터 상세 정보(`pool_ids` 포함) |
| `openstack loadbalancer healthmonitor unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **L7 정책 관리** | | | |
| `openstack loadbalancer l7policy list` | `get_load_balancer_l7_policies` | ✅ | L7 정책 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 나열됨 |
| `openstack loadbalancer l7policy create` | `set_load_balancer_l7_policy` (action="create") | ✅ | 이 관리 도구는 create/delete만 지원. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): `PATH STARTS_WITH` 규칙을 둔 `REDIRECT_TO_URL` 정책이 일치하는 요청에는 해당 URL로 302, 그 밖의 요청에는 200을 반환함 |
| `openstack loadbalancer l7policy delete` | `set_load_balancer_l7_policy` (action="delete") | ✅ | L7 정책 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 삭제되어 목록에서 사라짐 |
| `openstack loadbalancer l7policy set` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer l7policy show` | `get_load_balancer_l7_policies` | ✅ | L7 정책 상세. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 목록을 통해 조회됨 |
| `openstack loadbalancer l7policy unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **L7 규칙 관리** 🆕 | | | |
| `openstack loadbalancer l7rule list` | `get_load_balancer_l7_rules` | ✅ | L7 규칙 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 나열됨 |
| `openstack loadbalancer l7rule create` | `set_load_balancer_l7_rule` (action="create") | ✅ | L7 규칙 생성. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): `PATH STARTS_WITH` 규칙이 ACTIVE가 되었고 트래픽에 적용됨 |
| `openstack loadbalancer l7rule delete` | `set_load_balancer_l7_rule` (action="delete") | ✅ | L7 규칙 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 삭제되어 목록에서 사라짐. 2026-11-29 전까지 없는 규칙 ID를 삭제해도 접수된 것으로 보고됐으나 이제 오류를 반환함. 2026-11-29 UTC 확인(Kolla 2026.2 랩): 없는 규칙 ID에 Octavia가 404를 반환함 |
| `openstack loadbalancer l7rule set` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer l7rule show` | `get_load_balancer_l7_rules` | ✅ | L7 규칙 상세. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 목록을 통해 조회됨 |
| `openstack loadbalancer l7rule unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **Amphora 관리** 🆕 | | | |
| `openstack loadbalancer amphora list` | `get_load_balancer_amphorae` | ✅ | Amphora 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 나열되었고 failover마다 교체된 amphora가 나타남 |
| `openstack loadbalancer amphora show` | `get_load_balancer_amphorae` | ✅ | 목록(전체 또는 로드밸런서별)으로 보는 amphora 상세. 2026-11-24까지 `set_load_balancer_amphora` action="show"가 반환하던 것과 같은 필드를 표시하며, ID로 amphora 하나만 조회하는 기능은 없음. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 목록에 amphora가 표시되었고, `set_load_balancer_amphora`로 ID로 하나를 조회함 |
| `openstack loadbalancer amphora configure` | `set_load_balancer_amphora` (action="configure") | ✅ | Amphora agent 설정 갱신. Octavia가 요청을 받아들이고(HTTP 202) 비동기로 적용하며, 결과는 "accepted"로 표시(2026-11-23 이전에는 "updated"). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 요청이 받아들여졌고 Octavia worker 로그에서 약 1초 뒤 갱신이 끝난 것을 확인. 같은 날 이후 점검에서 "accepted" 메시지를 확인 |
| `openstack loadbalancer amphora failover` | `set_load_balancer_amphora` (action="failover") | ✅ | Amphora failover. 비동기. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 새 amphora가 기존 것을 대체했고 470초 뒤 로드밸런서가 다시 ACTIVE가 되었으며, HTTP와 L7 리다이렉트 트래픽이 계속 동작함 |
| `openstack loadbalancer amphora delete` | N/A | ❌ | OpenStack SDK가 지원하지 않음 |
| `openstack loadbalancer amphora stats show` | N/A | ❌ | OpenStack SDK가 지원하지 않음 |
| **Provider 관리** | | | |
| `openstack loadbalancer provider list` | `get_load_balancer_providers` | ✅ | Provider 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): `amphora`가 나열됨 |
| `openstack loadbalancer provider capability list` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **가용 영역 관리** 🆕 | | | |
| `openstack loadbalancer availabilityzone list` | `get_load_balancer_availability_zones` | ✅ | 가용 영역 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 테스트 영역이 profile ID와 함께 나열됨 |
| `openstack loadbalancer availabilityzone show` | `get_load_balancer_availability_zones` | ✅ | 가용 영역 상세. 목록을 통해 조회. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 조회됨 |
| `openstack loadbalancer availabilityzone create` | `set_load_balancer_availability_zone` (action="create") | ✅ | 기존 가용 영역 profile로 가용 영역 생성(profile을 만드는 도구는 없음). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 생성되었고 그 영역에 만든 로드밸런서가 ACTIVE가 됨 |
| `openstack loadbalancer availabilityzone delete` | `set_load_balancer_availability_zone` (action="delete") | ✅ | 가용 영역 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 로드밸런서가 영역을 쓰는 동안에는 Octavia의 409가 반환되었고, 로드밸런서가 사라진 뒤 삭제됨 |
| `openstack loadbalancer availabilityzone set` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer availabilityzone unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **Flavor 관리** 🆕 | | | |
| `openstack loadbalancer flavor list` | `get_load_balancer_flavors` | ✅ | Flavor 목록. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 테스트 flavor가 profile ID와 함께 나열됨 |
| `openstack loadbalancer flavor show` | `get_load_balancer_flavors` | ✅ | Flavor 상세. 목록을 통해 조회. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 조회됨 |
| `openstack loadbalancer flavor create` | `set_load_balancer_flavor` (action="create") | ✅ | 기존 flavor profile로 flavor 생성(profile을 만드는 도구는 없음). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 생성되었고 그 flavor로 만든 로드밸런서가 ACTIVE가 됨 |
| `openstack loadbalancer flavor delete` | `set_load_balancer_flavor` (action="delete") | ✅ | Flavor 삭제. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 로드밸런서가 flavor를 쓰는 동안에는 Octavia의 409가 반환되었고, 로드밸런서가 사라진 뒤 삭제됨 |
| `openstack loadbalancer flavor set` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavor unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **Flavor Profile 관리** | | | |
| `openstack loadbalancer flavorprofile list` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavorprofile show` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavorprofile create` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavorprofile set` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavorprofile unset` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| `openstack loadbalancer flavorprofile delete` | N/A | ❌ Not implemented | 이 CLI 작업에 해당하는 등록된 도구/action이 없음 |
| **Quota 관리** 🆕 | | | |
| `openstack loadbalancer quota list` | `get_load_balancer_quotas` | ✅ | Quota 목록. Octavia 목록은 프로젝트가 바꾸지 않은 한도를 `null`로 반환(기본값이 적용됨). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 나열됨 |
| `openstack loadbalancer quota show` | `get_load_balancer_quotas` | ✅ | 프로젝트 하나의 quota 상세이며 실효 값을 표시(-1은 무제한). 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 조회됨 |
| `openstack loadbalancer quota set` | `set_load_balancer_quota` (action="set") | ✅ | Quota 설정. 지정하지 않은 한도는 유지됨. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 한도 2개를 설정하고 Octavia에서 다시 읽어 확인했으며, 이어서 세 번째 한도를 설정해도 앞의 값이 유지됨 |
| `openstack loadbalancer quota reset` | `set_load_balancer_quota` (action="reset") | ✅ | Quota를 기본값으로 초기화. 2026-11-23 UTC targeted check(Octavia 16.1.1, amphora provider, SINGLE topology): 프로젝트의 한도가 기본값으로 돌아감 |

### 8. 🔐 **Key Manager (Barbican)**

시크릿 payload는 의도적으로 제외했습니다. Barbican과 openstacksdk는 payload를
저장하고 반환할 수 있지만, 도구 인자와 결과는 LLM을 거치므로 어떤 도구도
payload를 받거나 반환하지 않습니다. 사용자 인증서와 키는 MCP 밖에서 등록하고
이름이나 href로 참조합니다. 조회는 Barbican 메타데이터 API를 사용하며, payload를
내려받는 SDK의 `get_secret`/`find_secret`은 쓰지 않습니다.
[Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md)를 참고하세요.

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack secret list` | `get_secrets` | ✅ | 현재 프로젝트 시크릿의 메타데이터. `secret_type` 필터. `LIST_MAX_LIMIT`을 상한으로 하는 `limit`/`marker` 페이지 처리(이전에는 `limit` 1-1000과 `truncated`만 있어 다음 항목을 읽을 수 없었음. 2026-12-04, 단위 테스트만 거침). 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 나열됨. `symmetric` 필터는 시크릿 1개를 반환했고 `limit=1`은 1개와 `truncated: true`를 반환함(현재는 `has_next`로 보고) |
| `openstack secret get` | `get_secrets` (`name`) | ✅ | 이름, ID, href로 지정. 메타데이터와 consumer만 반환. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 이름으로 조회됨 |
| `openstack secret get --payload` / `--decrypt` | N/A | ❌ Not implemented | 의도적으로 제외: payload가 LLM에 전달되기 때문 |
| `openstack secret store` (user payload) | N/A | ❌ Not implemented | 의도적으로 제외: payload가 LLM에 전달되기 때문. 사용자 인증서는 MCP 밖에서 등록 |
| `openssl req -x509` + `openstack secret store` | `set_secret` (action="create_self_signed_tls") | ✅ | MCP 서버 안에서 키와 인증서를 생성해 암호 없는 PKCS#12 `opaque` 시크릿으로 저장. href, 공개 인증서, fingerprint만 반환하고 키는 반환하지 않음. 2026-11-15 targeted check: IP SAN을 가진 시크릿을 생성했고, 결과에는 href, 공개 인증서, fingerprint, 만료 시각만 있고 키나 payload는 없었음. |
| `openstack secret delete` | `set_secret` (action="delete") | ✅ | 이름, ID, href로 지정. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 이름과 ID로 삭제됨. 모호한 이름은 거부됨 |
| `openstack secret container list` / `show` | `get_secret_containers` | ✅ | 목록, 또는 이름, ID, href로 컨테이너 하나 조회. `limit`/`marker` 페이지 처리(이전에는 다음 페이지 없이 `limit` 1-1000. 2026-12-04, 단위 테스트만 거침). 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 나열 및 조회됨 |
| `openstack secret container create` | `set_secret_container` (action="create") | ✅ | 이름, ID, href로 지정한 기존 시크릿으로 `generic`, `certificate`, `rsa` 생성. 2026-11-23 UTC targeted check(Barbican): 이름과 ID로 지정한 시크릿으로 `generic`, `certificate`, `rsa` 컨테이너를 만들고 다시 읽어 확인 |
| `openstack secret container delete` | `set_secret_container` (action="delete") | ✅ | 시크릿은 유지됨. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 삭제되었고 시크릿은 남음 |
| `openstack secret order list` / `get` | `get_secret_orders` | ✅ | 비대칭 주문의 `container_ref`를 포함한 주문 원본 데이터. `limit`/`marker` 페이지 처리(이전에는 다음 페이지 없이 `limit` 1-1000. 2026-12-04, 단위 테스트만 거침). 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 두 주문이 `secret_ref` 또는 `container_ref`와 함께 ACTIVE로 나열 및 조회됨 |
| `openstack secret order create` | `set_secret_order` (action="create") | ✅ | `key`(기본 aes 256 cbc) 또는 `asymmetric`(기본 rsa 2048). Barbican이 키 생성. 비동기. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): `key`와 `asymmetric` 주문이 ACTIVE가 됨 |
| `openstack secret order delete` | `set_secret_order` (action="delete") | ✅ | 주문 기록을 삭제하며 생성된 시크릿이나 컨테이너는 남음. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 두 주문 모두 삭제됨 |
| `openstack acl get` | `get_secret_acl` | ✅ | 시크릿 또는 컨테이너. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 시크릿과 컨테이너에서 조회됨 |
| `openstack acl user add` / `user remove` / `submit` / `delete` | `set_secret_acl` (action="add_users"/"remove_users"/"set"/"delete") | ✅ | 시크릿 또는 컨테이너. `set`은 사용자 목록을 교체하고 선택적으로 `project_access`도 변경. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 시크릿에서 `add_users`, `project_access=false`를 넣은 `set`, `remove_users`(`project_access` 유지), `delete`를 다시 읽어 확인했고, 컨테이너에서 `add_users`를 확인 |
| Barbican effective quotas (`GET /v1/quotas`) | `get_key_manager_quotas` | ✅ | 현재 프로젝트의 실효 쿼터. 프로젝트 쿼터 변경은 구현하지 않음. 2026-11-23 UTC targeted check(Barbican, 단일 secret store): 5개 모두 -1(무제한)을 반환 |
| Secret store backends (`GET /v1/secret-stores`) | `get_secret_stores` | ✅ | Barbican에 다중 시크릿 스토어 백엔드가 활성화된 경우에만 제공되며, 아니면 문서에 적힌 오류(Barbican의 404)를 반환. 2026-11-23 UTC targeted check: secret store가 하나일 때 오류가 반환되었고, 점검을 위해 `enable_multiple_secret_stores`를 켜자 store가 플러그인, `global_default`와 함께 나열됨. 그 뒤 설정을 다시 끔 |

### 9. 📊 **Monitoring & Logging**

할당과 실측 텔레메트리는 서로 다릅니다. `get_resource_monitoring`, `get_quota`,
`get_usage_statistics`는 Nova의 flavor 할당, quota, 용량, 할당 시간을 보고합니다.
`get_gnocchi_*` 도구는 Ceilometer가 Gnocchi에 수집한 실측 시계열을 보고합니다. 도구
설명이 서로를 참조하므로 사용률, 부하, 추세를 묻는 요청은 Gnocchi를 사용합니다.
또한 실측 지표가 수집되지 않았으면 할당으로 대신하지 말고 수집되지 않았다고
보고하도록 모델에 지시합니다. Keystone 카탈로그에 metric 엔드포인트가 없으면
`get_gnocchi_*` 도구는 "Metric service (Gnocchi) is not available in this cloud"를
보고합니다(OpenStack 2026.1에서 live로 확인).

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| Resource monitoring | `get_resource_monitoring` | ✅ | 할당과 용량은 별도이며 실시간 사용률은 없음. Nova가 hypervisor 상세에서 빼는 용량(compute microversion 2.88부터)은 `null`이며 이유가 `capacity_error`에 담김(2026-11-23부터. 이전에는 이유 없는 `null`). 2026-11-23 UTC targeted check: 관리자로는 할당과 quota가 반환되었고 용량은 그 이유와 함께 `null`. `reader`로는 용량이 403 정책 오류와 함께 `null`이었고, identity 섹션이 403으로 실패했으며(`partial: true`), 할당과 quota는 반환됨 |
| Service status | `get_service_status` | ✅ | Nova와 Cinder 서비스, Neutron agent, Heat engine(Heat 서비스 API)을 heartbeat와 함께 나열하고, Glance와 Heat API, 그리고 카탈로그에 있으면 Octavia, Barbican, Aodh, Gnocchi API를 probe함. probe 행에는 `check: api_probe`가 있고 host와 `updated_at`은 null, `checked_at`은 UTC. `summary.running_services`는 서비스 레코드만, `summary.api_probes`는 probe를 셈(2026-11-23부터. 이전에는 Glance와 Heat 행이 host "unknown"과 서버의 로컬 시각을 가졌고, heat-engine과 다른 서비스는 빠졌으며, 연결 실패 시 고정된 `nova-compute`와 `neutron-server` 행을 반환함). 2026-11-23 UTC targeted check: 관리자로는 모든 레코드와 probe 6개가 반환되었고, Glance API 컨테이너를 멈춘 동안에는 probe가 오류를 보고함. `reader`로는 Nova, Cinder, Heat engine 섹션이 403 행을, Barbican probe가 403을 반환했고, Neutron은 오류 없이 agent를 반환하지 않음(거부가 아니라 빈 목록) |
| Cluster overview | `get_service_status` + `get_resource_monitoring` | ✅ | Service status와 Resource monitoring 행 참고. reader의 결과처럼 일부만 있는 데이터는 전체 상태를 증명하지 못함. 2026-11-23 UTC targeted check에서 관리자와 `reader`로 둘 다 실행 |
| `gnocchi resource list/search/show/history` | `get_gnocchi_resources` | ✅ | 현재 프로젝트 리소스. list, 속성 필터, metric 맵을 포함한 show, history가 live로 통과. `limit`의 상한은 `LIST_MAX_LIMIT`(이전에는 1-1000). 정렬하지 않은 Gnocchi marker 페이지 처리가 리소스를 반복하고 빠뜨렸으므로 목록은 ID 순으로 한 페이지를 읽음. 2026-12-04 UTC live check: 리소스 130개를 한 페이지에 하나씩 반복 없이 순회함 |
| `gnocchi metric list/show` | `get_gnocchi_metrics` | ✅ | list, 리소스별 상세, 리소스 + 이름으로 show, metric UUID로 show가 live로 통과. 프로젝트 목록은 모든 리소스 페이지를 읽고 metric을 `limit`/`marker`로 나눠 반환함(이전에는 처음 1,000개 리소스만 읽음). 2026-12-04 UTC live check: metric 435개를 한 페이지에 하나씩 순회함 |
| `gnocchi measures show` | `get_gnocchi_measures` | ✅ | 리소스 + 이름, metric UUID 방식 모두 live로 통과. start, granularity, resample, refresh, 최근 N개 제한, `cpu`의 `rate:mean` 포함. `memory.usage`, 디스크, 네트워크 측정값을 읽음. 지원하지 않는 aggregation과 없는 metric은 실패를 반환 |
| `gnocchi aggregates` | `get_gnocchi_aggregates` | ✅ | 현재 프로젝트 검색이 항상 적용됨. live 통과: 프로젝트 전체 `cpu` `rate:mean` 평균, `top`, `groupby="flavor_name"`, `memory.usage`/`memory` 비율 표현식. 테스트 프로젝트에 인스턴스가 하나뿐이어서 여러 리소스 간 순위는 단위 테스트만 함. 프로젝트 밖 소유의 metric UUID는 expression 모드에서 404를 반환. 모드를 섞거나 metric이 없으면 힌트와 함께 실패를 반환. 채워지지 않은 구간은 null로 반환 |
| `gnocchi archive-policy/archive-policy-rule/resource-type list`, `gnocchi capabilities list`, `gnocchi status` | `get_gnocchi_service_info` | ✅ | 관리자 테스트 계정으로 다섯 섹션 모두 live로 반환됨. 거부된 섹션은 섹션별로 보고 |
| Alarm list/show | `get_alarms` (`alarm_name`) | ✅ | 현재 프로젝트의 Aodh 알람 목록, 또는 이름이나 ID로 하나를 조회(이름이 겹치면 오류이므로 ID 사용). 2026-11-24에 `set_alarms` (action="list"/"show")에서 옮겨졌고 변경 도구 없이도 등록됨. list와 show는 `set_alarms`로 이름과 ID 방식 모두 live 통과. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 생성한 알람이 나열되고 이름과 ID로 조회됨 |
| Alarm management | `set_alarms` | ✅ | create/delete가 이름과 ID 방식 모두 live로 통과. 평가도 live로 통과: `aggregation_method="rate:mean"`을 쓴 `cpu` 알람이 예상대로 `ok`와 `alarm`에 도달했고 `vcpus` 알람은 `alarm`에 도달. Aodh는 존재하지 않는 리소스와 현재 Ceilometer가 수집하지 않는 기본값 `cpu_util`에 대한 알람도 받아들이므로, 먼저 `get_gnocchi_metrics`로 metric을 확인할 것 |
| Compute agents | `get_compute_agents` (`agent_id`, `host`) | ✅ | 하이퍼바이저를 포함한 Nova 서비스 목록(`host`로 필터), 또는 `agent_id`로 서비스 하나를 조회(SDK에 단일 서비스 조회가 없어 서비스 목록에서 찾음). zone과 하이퍼바이저 용량은 SDK 필드 이름으로 읽음. 2026-11-24에 `set_compute_agents`에서 이름을 바꿨고 변경 도구 없이도 등록됨. 호스트로 하는 `show`는 `host` 필터로 합쳐졌고, 서비스 목록 조회 실패는 빈 성공 대신 실패로 보고함. 2026-11-10 `set_compute_agents`로 한 targeted check (관리자): 하이퍼바이저를 포함한 list, ID로 show, 호스트로 show, 알 수 없는 ID에 대한 명시적 오류. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 재기동한 Streamable HTTP 서버): 하이퍼바이저와 함께 나열, 호스트로 필터, ID로 조회됨. 없는 ID는 오류를 반환 |
| Usage statistics | `get_usage_statistics` | ✅ | 기간별 컴퓨트 할당 시간과 따로 표시된 현재 스냅샷 |

### 10. 📏 **Usage & Quota**

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack quota show` | `get_quota` | ✅ | Quota 조회. 네트워크 floating IP quota는 SDK의 `floating_ips` 필드를 읽음(이전에는 항상 -1). 2026-11-10 targeted check: Neutron quota와 일치. 컴퓨트 사용량은 각 서버에 포함된 flavor(Nova 2.47 이상에서는 flavor `id`에 이름이 들어감)에서 vCPU와 RAM을 합산하며, flavor 크기를 알 수 없으면 `unsized_instances`와 함께 null을 보고함. 이전에는 조회가 모두 조용히 실패해 사용량이 0이었음. 2026-11-16 targeted check: `m1.small` 서버 2대가 vCPU 2, 4096 MB로 보고됨(이전에는 0과 0). 서비스마다 `usage_percent`도 보고하며, 한도가 무제한이거나 0이거나 없을 때와 사용량을 모를 때는 null. 백업이나 보안 그룹 규칙 개수 조회에 실패하면 0 대신 오류와 함께 null(2026-11-17, 단위 테스트만 거침) |
| `openstack quota set` | `set_quota` (action="set") | ✅ | 입력한 필드를 Nova/Neutron/Cinder로 나눠 보냄. 일부 실패는 보고됨. `null`로 보낸 필드는 생략한 필드처럼 건너뜀(2026-11-30부터. 이전에는 명시적 `null`이 입력 검증에서 실패). 2026-11-30 UTC 확인(Kolla 2026.2 랩, MCP 클라이언트 경유): 테스트 프로젝트에서 값이 있는 필드만 바뀌었고, 필드가 모두 `null`인 서비스에는 요청이 가지 않았으며, `null`만 있는 호출은 거부되고, 정수가 아닌 값은 여전히 거부됨 |
| `openstack quota delete` | `set_quota` (action="delete") | ✅ | 세 서비스의 quota를 모두 기본값으로 되돌림. 변경 도구가 필요 |
| `openstack usage show` | `get_usage_statistics` | ✅ | 현재 프로젝트의 Nova simple tenant usage. 금액 청구가 아님 |
| `openstack limits show` | `get_quota` (includes limits) | ✅ | 한도 조회 |
| Resource allocations | `get_resource_monitoring` | ✅ | 할당과 용량은 별도이며 실시간 사용률은 없음. Nova가 hypervisor 상세에서 빼는 용량(compute microversion 2.88부터)은 `null`이며 이유가 `capacity_error`에 담김(2026-11-23부터. 이전에는 이유 없는 `null`). 2026-11-23 UTC targeted check: 관리자로는 할당과 quota가 반환되었고 용량은 그 이유와 함께 `null`. `reader`로는 용량이 403 정책 오류와 함께 `null`이었고, identity 섹션이 403으로 실패했으며(`partial: true`), 할당과 quota는 반환됨 |

### 11. 🗂️ **cross-project 조회 (고급, 선택 기능)**

기본으로 꺼져 있으며 프로젝트 하나만 쓸 때는 필요 없습니다. 아래 행은 서버에
`ALLOW_CROSS_PROJECT_READ=true`가 설정되어 있고 OpenStack 정책이 자격 증명의 여러
프로젝트 조회를 허용할 때만 해당합니다.
[cross-project 조회 가이드](docs/cross-project-guide.ko.md)를 참고하세요.

| OpenStack CLI 명령 | MCP 도구 | Status | 비고 |
|---------------------|---------|------|------|
| `openstack server list --all-projects` | `get_instance_details`, `search_instances`, `get_instances_by_status` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. 허용 여부는 OpenStack 정책이 판단([cross-project 조회 가이드](docs/cross-project-guide.ko.md)). 항목에 `project_id`와 `project_name` 포함. 2026-11-13 targeted check: 관리자는 세 프로젝트의 서버를 나열했고, `member`는 고정 자격 증명 모드와 다중 사용자 모드 모두에서 Nova 정책 거부 오류를 받음 |
| `openstack server group list --all-projects` | `get_server_groups` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. 허용 여부는 OpenStack 정책이 판단. 항목에 `project_id`와 `project_name` 포함. 2026-11-14 targeted check: 관리자는 다른 프로젝트의 서버 그룹을 나열했고, `member`는 `scope.warning`과 함께 자기 그룹만 받음 |
| `openstack network list` (관리자, 모든 프로젝트) | `get_network_details` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Neutron에는 전체 프로젝트 옵션이 없고 목록 요청을 거부하지 않으며 자격 증명이 볼 수 있는 것을 반환하므로, 다른 프로젝트의 비공유 리소스가 없는 결과에는 `scope.warning`이 붙음. 기본 `network_name`에서만 사용. 다른 프로젝트의 공유·외부 네트워크는 판단에 포함하지 않음. 2026-11-13 targeted check: 관리자는 세 프로젝트의 네트워크를 나열했고, `member`는 경고와 함께 자기 네트워크와 공유 외부 네트워크를 받음 |
| `openstack router list` (관리자, 모든 프로젝트) | `get_routers` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Neutron에는 전체 프로젝트 옵션이 없고 목록 요청을 거부하지 않으며 자격 증명이 볼 수 있는 것을 반환하므로, 다른 프로젝트의 비공유 리소스가 없는 결과에는 `scope.warning`이 붙음. 2026-11-13 targeted check: 관리자는 두 프로젝트의 라우터를 나열했고, `member`는 경고와 함께 자기 라우터만 받음 |
| `openstack floating ip list` (관리자, 모든 프로젝트) | `get_floating_ips` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Neutron에는 전체 프로젝트 옵션이 없고 목록 요청을 거부하지 않으며 자격 증명이 볼 수 있는 것을 반환하므로, 다른 프로젝트의 비공유 리소스가 없는 결과에는 `scope.warning`이 붙음. 2026-11-13 targeted check: 관리자는 두 프로젝트의 floating IP를 나열했고, `member`는 경고와 함께 자기 것만 받음 |
| `openstack security group list --all-projects` | `get_security_groups` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Neutron에는 전체 프로젝트 옵션이 없고 목록 요청을 거부하지 않으며 자격 증명이 볼 수 있는 것을 반환하므로, 다른 프로젝트의 비공유 리소스가 없는 결과에는 `scope.warning`이 붙음. 항목에 `shared` 포함. 2026-11-13 targeted check: 관리자는 `service` 프로젝트의 Octavia 그룹을 포함해 세 프로젝트의 그룹을 나열했고, `member`는 경고와 함께 자기 그룹만 받음 |
| `openstack port list` (관리자, 모든 프로젝트) | `get_network_ports` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. 목록에서만 사용. 각 행에 `project_id`와 `project_name`이 있고 결과에 `scope`가 붙음. Octavia amphora의 VRRP port도 포함되는데, 이 port는 Octavia가 자기 Neutron 자격 증명으로 만들므로 로드밸런서의 프로젝트가 아니라 그 자격 증명의 프로젝트(Kolla 랩에서는 `service`) 소유. 2026-11-24에 `set_network_ports` (action="list", `all_projects=true`)에서 옮겨졌고 변경 도구 없이도 등록됨. 2026-11-23 UTC `set_network_ports`로 한 targeted check(관리자): 프로젝트 2개의 port와 프로젝트가 없는 port가 `project_name`, `scope`와 함께 나열됨. 로드밸런서가 있을 때 amphora VRRP port가 VIP QoS 정책과 함께 `service` 아래 나열되었고, 현재 프로젝트 목록에는 없었음. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 같은 작업 트리의 in-process 클라이언트, `ALLOW_CROSS_PROJECT_READ=true`): `project_name`, `scope`와 함께 나열됨. 스위치를 끄면 명시적 오류를 반환 |
| `openstack subnet list` (관리자, 모든 프로젝트) | `get_subnets` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. 목록에서만 사용. 각 행에 `project_id`, `project_name`, `shared`(서브넷의 네트워크가 공유 또는 외부 네트워크)가 있고 결과에 `scope`가 붙음. 네트워크와 마찬가지로 공유·외부 네트워크의 서브넷은 scope 판단에 세지 않음. 2026-11-24에 추가됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 같은 작업 트리의 in-process 클라이언트, `ALLOW_CROSS_PROJECT_READ=true`): `service` 프로젝트의 `lb-mgmt-subnet`이 `project_name`과 함께 나열되었고 `scope`에 warning이 없었음. 스위치를 끄면 명시적 오류를 반환 |
| `openstack server migration list` (관리자, 모든 프로젝트) | `get_server_migrations` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. `instance_name` 없을 때만 사용. Nova의 os-migrations API가 반환하는 모든 migration. 각 행에 `project_id`(Nova microversion 2.80 이전에는 null)와 `project_name`이 있고 결과에 `scope`가 붙음. 2026-11-24에 추가됨. 2026-11-24 UTC live check(Kolla 2025.1 랩, 관리자, 같은 작업 트리의 in-process 클라이언트, `ALLOW_CROSS_PROJECT_READ=true`): 유지된 resize가 `project_name`과 함께 나열됨. migration이 현재 프로젝트에만 있어 `scope.warning`이 붙음. 스위치를 끄면 명시적 오류를 반환 |
| `openstack volume list --all-projects` | `get_volume_list` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Cinder는 권한 없는 요청을 거부하지 않고 호출자의 프로젝트로 좁히므로, 현재 프로젝트만 있는 결과에는 `scope.warning`이 붙음. 2026-11-13 targeted check: 관리자는 두 프로젝트의 볼륨을 나열했고, `member`는 경고와 함께 자기 볼륨만 받음 |
| `openstack volume snapshot list --all-projects` | `get_volume_snapshots` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. 볼륨과 마찬가지로 좁혀진 결과에는 `scope.warning`이 붙음. 2026-11-13 targeted check: 관리자는 다른 프로젝트의 스냅샷을 나열했고, `member`는 경고와 함께 자기 스냅샷만 받음 |
| `openstack volume backup list --all-projects` | `get_volume_backups` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Cinder는 권한 없는 요청을 호출자 프로젝트로 좁히고 소유 프로젝트를 관리자에게만 보여 주므로, 소유자가 보이지 않는 결과에는 별도의 `scope.warning`이 붙음. 2026-11-14 targeted check: 관리자는 다른 프로젝트의 백업을 프로젝트와 함께 나열했고, `member`는 소유자 없이 경고와 함께 자기 백업을 받음 |
| `openstack volume group list --all-projects` | `get_volume_groups` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Cinder는 권한 없는 요청을 호출자 프로젝트로 좁히고 소유 프로젝트를 관리자에게만 보여 주므로, 소유자가 보이지 않는 결과에는 별도의 `scope.warning`이 붙음. 소유자는 microversion 3.58로 읽음. 2026-11-14 targeted check: 관리자는 다른 프로젝트의 그룹을 프로젝트와 함께 나열했고, `member`는 소유자 없이 경고와 함께 자기 그룹을 받음 |
| `openstack image list` (관리자, 모든 프로젝트) | `get_image_detail_list` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Glance에는 전체 프로젝트 옵션이 없고 다른 프로젝트의 private 이미지는 관리자에게만 보이며, public 이미지는 모두에게 보임. 다른 프로젝트의 비공개 이미지가 없는 결과에는 `scope.warning`이 붙음. 2026-11-14 targeted check: 관리자는 세 프로젝트의 이미지를 나열했고, `member`는 경고와 함께 자기 이미지와 public 이미지를 받음 |
| `openstack stack list --all-projects` | `get_heat_stacks` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Heat의 `global_tenant` 쿼리를 보냄. Heat의 기본 `stacks:global_index` 정책이 `deny_everybody`이므로, 운영자가 그 정책을 바꾸지 않으면 관리자도 정책 거부 오류를 받음. 2026-11-14 targeted check: 관리자와 `member` 모두 정책 거부 오류를 받았고, `stacks:global_index`를 전용 Role에 허용한 뒤에는 그 Role을 가진 `member`가 두 프로젝트의 스택을 나열함 |
| `openstack loadbalancer list` (관리자, 모든 프로젝트) | `get_load_balancer_list` (`all_projects=true`) | ✅ | `ALLOW_CROSS_PROJECT_READ=true` 필요. Octavia는 권한 없는 요청을 호출자 프로젝트로 좁히므로, 현재 프로젝트만 있는 결과에는 `result.scope.warning`이 붙음. scope는 모든 페이지를 기준으로 함. 2026-11-14 targeted check: 관리자는 두 프로젝트의 로드밸런서를 나열했고, `member`는 경고와 함께 자기 것만 받음 |

### 12. 🧪 **Rally task 리포트 (선택 기능)**

기본으로 꺼져 있습니다. 이 도구는 서버 프로세스에 `RALLY_REPORT_DIR`이 설정되어
있을 때만 존재하며, 그 디렉터리의 Rally task 리포트 파일을 읽고 OpenStack API는
호출하지 않습니다. [Rally 리포트 분석](docs/configuration.ko.md#rally-리포트-분석)과
[Rally 리포트 파일](docs/security.ko.md#rally-리포트-파일)을 참고하세요.

| OpenStack CLI Command | MCP Tool | Status | Notes |
|---------------------|---------|------|------|
| `rally task report`가 쓴 파일 목록 보기(대응하는 Rally CLI 없음) | `get_rally_report_list` | ✅ | `RALLY_REPORT_DIR` 필요. 리포트 이름을 최신순으로 JSON, HTML 파일과 함께 다른 목록 도구처럼 한 페이지씩 나열함(`limit`, `marker`, `include_total_count`). 하위 디렉터리, 숨김 파일, 심볼릭 링크, Rally 리포트가 아닌 파일은 건너뜀(개수만 셈). 2026-12-07 추가. 2026-12-07 targeted check(같은 작업 트리의 in-process MCP 클라이언트, Kolla 랩의 Rally 5.2.0 리포트): 리포트 3개가 나열되었고 심볼릭 링크 1개와 Rally가 아닌 파일 1개는 건너뜀. 2026-12-07 Claude Desktop 점검(`.mcpb` 5.1.5, 사용자가 수행): Rally 리포트 디렉터리를 비우면 Rally 도구가 목록에 없었고, 디렉터리를 고르면 목록에 나타나 리포트를 반환했으며, 크기 제한 1000바이트에서는 `REPORT_TOO_LARGE`를 반환함. Docker Compose 마운트는 **⚠️ Live unverified** |
| `rally task detailed`, 두 `rally task report` 결과 비교 | `get_rally_report_analysis` | ✅ | `RALLY_REPORT_DIR` 필요. `get_rally_report_list`가 반환한 이름만 받으며 경로와 URL은 거부함. JSON(`rally task report --json`)을 먼저 읽고 JSON이 없을 때만 HTML을 읽음. 오류별로 묶은 실패와 traceback, 추정(heuristic)한 cloud / task_or_client / unknown 구분, workload별 결과, 성능 이상치, `baseline`을 주면 비교 결과를 반환함. 필터 `workload`, `service`, `status`, `task`, `format`은 markdown 또는 json. 자격 증명처럼 보이는 값만 가리며, 출력이 줄면 빠진 내용을 알림. 2026-12-07 추가. 2026-12-07 targeted check(같은 조건): JSON과 HTML 리포트, 실패만 보기 필터, `service` 필터, workload 하나의 상세, baseline 비교가 결과를 반환했고, 경로, URL, Rally가 아닌 파일은 오류를 반환함. 2026-12-07 Claude Desktop 점검(`.mcpb` 5.1.5, 사용자가 수행): Rally 리포트 디렉터리를 비우면 Rally 도구가 목록에 없었고, 디렉터리를 고르면 목록에 나타나 리포트를 반환했으며, 크기 제한 1000바이트에서는 `REPORT_TOO_LARGE`를 반환함. Docker Compose 마운트는 **⚠️ Live unverified** |

---

### API 전제 조건과 결과 의미

기능 표는 구현된 API 경로를 표시할 뿐, 모든 OpenStack 배포에서 검증되었다는 뜻은 아닙니다. 서비스와 정책 요건은 대상 배포에서 확인해야 합니다. 서비스, 확장 기능, 필요한 microversion, 권한이 없으면 빈 성공이 아니라 작업 실패입니다.

- **변경 도구:** MCP 서버는 `ALLOW_MODIFY_OPERATIONS=true`일 때만 `set_*` 관리 도구를 등록합니다. 기존 action 가드도 비활성 상태에서는 쓰기를 거부합니다. 모든 조회는 `get_*` 또는 `search_*` 도구이며 항상 사용할 수 있습니다. `set_*` 도구는 `list`, `show`, `stats` 같은 조회 action을 `READ_ACTION_USE_GET_TOOL` 오류로 거부하고 사용할 `get_*` 도구를 알려 줍니다(2026-11-24부터). 모든 `get_*`, `search_*` 도구에는 MCP annotation `readOnlyHint: true`가 붙고(2026-12-06부터), `set_*` 도구에는 annotation이 없습니다. annotation은 클라이언트용 힌트이지 보호 장치가 아니며, `set_*` 도구의 등록 여부는 여전히 `ALLOW_MODIFY_OPERATIONS`가 결정합니다. API 권한은 대상 클라우드가 적용하며, agent, 사용자, 도메인, 유형, QoS 관리에는 높은 OpenStack 역할이 필요할 수 있습니다.
- **알람:** `get_alarms`와 `set_alarms`는 설정된 interface/region에 해당하는 Keystone catalog의 `alarming` endpoint를 호출합니다. `get_alarms`는 프로젝트 알람을 나열하거나 조회하고, `set_alarms`는 알람을 만들고 삭제하며 `gnocchi_resources_threshold` 알람을 만듭니다. Aodh, Gnocchi, 지정한 리소스, 수집된 metric이 필요합니다. 기본 metric `cpu_util`은 호환성을 위해 남겨 두었지만 Stein 이후 Ceilometer가 만들지 않으므로, 이런 알람은 `insufficient data` 상태로 남습니다. CPU 알람에는 `metric="cpu"`와 `aggregation_method="rate:mean"`을 쓰세요. 임계값은 granularity 구간당 CPU 나노초입니다(퍼센트 / 100 × granularity × 10⁹ × vCPU 수. vCPU 1개의 80%를 300초 기준으로 하면 `2.4e11`). `metric`, `resource_type`, `aggregation_method`, `granularity`, `evaluation_periods`, `alarm_actions`를 지정할 수 있습니다. action 목록이 비어 있으면 알림 없는 알람이 만들어집니다. 시뮬레이션으로 대신하는 기능은 없습니다.
- **사용량:** `get_usage_statistics`는 현재 프로젝트의 Nova simple tenant usage를 호출합니다. 완전한 페이지 처리를 위해 Nova API microversion 2.40 이상이 필요합니다. 날짜 경계는 UTC 자정이며 시작일은 포함, 종료일은 제외합니다. 시작일은 종료일보다 앞서야 합니다. `usage_statistics.period_compute`에는 페이지 처리된 Nova 할당 시간이 들어 있으며, 실제 CPU 부하, 청구 금액, 네트워크/스토리지 이력이 아닙니다. Nova는 VM 수명과 마지막 flavor로 계산하므로 stop/pause/resize 이력은 재구성하지 않습니다. 기존 `compute`, `network`, `storage` 필드는 현재 스냅샷이며 `snapshot_fields`와 `snapshot_timestamp`로 표시됩니다. 기간 API를 쓸 수 없으면 실패를 반환하고, 실패한 스냅샷 섹션은 부분 실패로 보고합니다.
- **용량:** `get_resource_monitoring`은 flavor 할당을 프로젝트 quota 한도, 보이는 하이퍼바이저의 물리 총량과 구분합니다. 물리 총량이 없거나 flavor 할당이 불완전하면 지어낸 용량이나 0 사용량이 아니라 `null`을 반환합니다. 물리 총량과 프로젝트 할당은 범위가 다릅니다. 이 도구는 실시간 사용률이나 추세를 수집하지 않습니다.
- **Floating IP 풀:** `total_ips`는 보이는 서브넷 할당 범위의 정확한 합계이고, `used_ips`는 보이는 Floating IP 객체 수입니다. 전역 `available_ips`는 `null`입니다. 다른 프로젝트나 floating이 아닌 port가 호출자에게 보이지 않는 주소를 쓸 수 있기 때문입니다.
- **볼륨 그룹:** 클라우드가 Cinder generic group(microversion 3.13 이상)을 지원해야 합니다. 생성에는 기존 `group_type`과 쉼표로 구분한 `volume_types`가 필요합니다. `delete_volumes=true`를 명시하지 않으면 그룹을 삭제해도 멤버 볼륨은 삭제되지 않습니다. 비동기 생성/삭제 응답은 완료가 아니라 접수를 뜻합니다.
- **Identity와 이미지:** `set_users`는 새 사용자의 비밀번호를 `password_env`로 지정한 서버 변수에서 읽습니다. 비밀번호를 프롬프트에 넣지 마세요. 프로젝트 역할은 부여하지 않습니다. 도메인을 삭제하기 전에 `set_domains(action="update", enabled=false)`로 명시적으로 비활성화하세요. 이미지 멤버를 바꾸려면 현재 프로젝트가 소유한 이미지, shared 가시성, 적절한 Glance 정책이 필요합니다. 멤버를 추가해도 받는 쪽의 멤버십이 자동으로 수락되지는 않습니다.
- **텔레메트리(Gnocchi):** 읽기 전용 `get_gnocchi_resources`, `get_gnocchi_metrics`, `get_gnocchi_measures`, `get_gnocchi_aggregates`, `get_gnocchi_service_info` 도구는 설정된 interface/region에 해당하는 Keystone catalog의 `metric` endpoint로 `gnocchiclient`를 사용합니다. Ceilometer가 Gnocchi로 데이터를 수집하고 있어야 하며, Ceilometer 자체에는 API가 없습니다. 결과는 `project_id`가 현재 프로젝트인 리소스로 제한됩니다. metric은 Ceilometer 서비스 프로젝트가 만들므로 소유권은 포함된 리소스로 확인합니다. 사용할 수 있는 metric은 배포에 따라 다릅니다. `vcpus`, `memory`, `disk.root.size` 같은 알림 기반 metric은 flavor 크기를 기록합니다. `cpu`, `memory.usage`, `disk.device.*`, `network.*` 같은 polling metric에는 동작하는 ceilometer-compute agent와 실행 중인 인스턴스가 필요합니다. `cpu`는 누적 나노초이므로 archive policy가 지원하면 `aggregation="rate:mean"`을 쓰세요. 현재 Ceilometer는 `cpu_util`을 만들지 않습니다. 측정값과 aggregation 방식은 각 metric의 archive policy에 따라 제한됩니다. `get_gnocchi_aggregates`는 구조화된 파라미터나 operations 표현식을 받으며, 두 방식 모두 현재 프로젝트 리소스 검색을 추가하므로 표현식의 metric 참조는 일치한 리소스의 metric 이름으로 해석됩니다. metric 간 산술은 모든 피연산자에 데이터가 있는 지점만 반환합니다. Gnocchi 쓰기 작업(측정값 입력, 리소스/metric/archive policy 변경)은 구현하지 않았습니다.
- **결과 유형:** 성공한 `set_*` 결과에는 `operation_type`이 실립니다. `asynchronous`는 `verification_needed: true`와 소요 시간 안내가 함께 붙으며, OpenStack이 요청을 접수했고 작업은 나중에 끝난다는 뜻입니다. 인스턴스 수명 주기 action(pause, suspend, shelve, rescue, resize 확정/되돌리기, snapshot 포함), 서버 백업, 볼륨과 스냅샷 작업, 네트워크·포트·고정 IP 인터페이스 변경, Floating IP를 포트에 연결하거나 해제하는 작업(`port_id`를 준 `set_floating_ip` create나 set 포함), migration action, Heat stack 변경이 여기에 해당합니다. 최종 상태는 조회 도구로 확인하세요. `synchronous`는 flavor, 프로젝트, 서버 그룹, 네트워크, keypair, quota, 서버 속성과 보안 그룹, Floating IP 할당·해제·설명 변경, 이미지 레코드(`set_image`는 데이터 없이 레코드를 만듦)처럼 호출이 반환될 때 변경이 끝난다는 뜻입니다. 2026-11-30 전에는 여러 비동기 action이 동기로, flavor, 프로젝트, 서버 그룹, 네트워크, 이미지, Floating IP 할당 변경은 비동기로 표시됐습니다.
- **Barbican과 TLS 리스너:** Barbican 도구는 Keystone catalog의 `key-manager` endpoint를 사용하며, 없으면 "Barbican (key-manager) service is not available"을 보고합니다. 시크릿을 만들려면 Barbican 정책이 요구하는 역할이 필요합니다(구 정책은 `admin` 또는 `creator`, Secure RBAC는 프로젝트 `member`). `TERMINATED_HTTPS` 리스너의 경우 Octavia의 기본 `barbican_acl_auth`가 리스너 생성 시 참조된 시크릿에 Octavia 서비스 사용자의 읽기 권한을 부여하며, 요청 사용자는 그 시크릿의 ACL을 변경할 수 있어야 합니다. 이는 배포 사전 조건이며 [Barbican과 TLS 가이드](docs/barbican-tls-guide.ko.md)에 정리되어 있습니다.

---

## 기여

기여를 환영합니다. pull request 절차와 점검은 [CONTRIBUTING.ko.md](CONTRIBUTING.ko.md)를,
테스트 실행과 도구 추가는 [개발 가이드](docs/development.ko.md)를 참고하세요.

## 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다. 자세한 내용은 LICENSE 파일을 참고하세요.
