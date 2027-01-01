[English](claude-code-guide.md) | **Korean**

# Claude Code

다음 방법 중 **하나**를 고르세요. 두 예시 모두 서버 이름으로 `openstack-ops`를 쓰므로,
다른 방법으로 바꿀 때는 기존 등록을 먼저 지우세요.

| 방법 | 사용하는 경우 | Claude Code 컴퓨터에 필요한 것 |
| --- | --- | --- |
| [1. `uvx`로 명령 하나에 등록](#방법-1-uvx로-명령-하나에-등록) | Claude Code가 릴리스된 서버를 로컬에서 stdio로 시작. 따로 실행할 것이 없음 | uv, OpenStack API에 대한 네트워크 접근 |
| [2. 기존 HTTP 서버 사용](#방법-2-기존-http-서버-사용) | 실행 중인 Docker Compose `mcp-server`나 다른 Streamable HTTP 서버를 재사용. [다중 사용자 모드](#다중-사용자-모드-application-credential-헤더)에는 이 방법이 필요함 | MCP 서버에 대한 네트워크 접근 |

## 방법 1: uvx로 명령 하나에 등록

Claude Code와 [uv](https://docs.astral.sh/uv/)(`uvx` 포함)를 설치하세요.

**1. 서버 등록.** `<...>` 값을 바꾼 뒤 bash나 zsh 터미널에서 실행합니다. 첫 줄은 첫
연결 때 기다리지 않도록 패키지를
[PyPI](https://pypi.org/project/mcp-openstack-ops/)에서 미리 내려받습니다. 처음 다섯
변수는 필수이고, 나머지는 선택 변수로 서버 기본값을 넣어 두었으니 클라우드에 맞게 바꿔야
하는 값만 고치세요. `'${OS_PASSWORD}'`는 작은따옴표까지 그대로 두세요. Claude Code는
비밀번호 대신 이 참조를 저장합니다.

```bash
uvx --python 3.12 mcp-openstack-ops --help

claude mcp add --scope user openstack-ops \
  --env OS_AUTH_HOST='<keystone-host>' \
  --env OS_AUTH_PORT='5000' \
  --env OS_PROJECT_NAME='<project>' \
  --env OS_USERNAME='<user>' \
  --env OS_PASSWORD='${OS_PASSWORD}' \
  --env OS_AUTH_PROTOCOL='http' \
  --env OS_CACERT='' \
  --env OS_USER_DOMAIN_NAME='Default' \
  --env OS_PROJECT_DOMAIN_NAME='Default' \
  --env OS_REGION_NAME='RegionOne' \
  --env OS_IDENTITY_API_VERSION='3' \
  --env OS_ENDPOINT_SOURCE='configured' \
  --env OS_INTERFACE='internal' \
  --env OS_COMPUTE_PORT='8774' \
  --env OS_NETWORK_PORT='9696' \
  --env OS_VOLUME_PORT='8776' \
  --env OS_IMAGE_PORT='9292' \
  --env OS_PLACEMENT_PORT='8780' \
  --env OS_HEAT_STACK_PORT='8004' \
  --env MCP_LOG_LEVEL='INFO' \
  --env ALLOW_MODIFY_OPERATIONS='false' \
  --env ALLOW_CROSS_PROJECT_READ='false' \
  --env LIST_MAX_LIMIT='100' \
  --env INSTANCE_FILTER_MAX_MATCHES='100' \
  --env RALLY_REPORT_DIR='' \
  --env RALLY_REPORT_MAX_BYTES='67108864' \
  -- uvx --python 3.12 mcp-openstack-ops --type stdio
```

**2. 비밀번호를 입력하고 Claude Code 시작.** 비밀번호는 화면에 보이지 않고 셸
히스토리에도 남지 않습니다.

```bash
printf 'OpenStack password: '; read -rs OS_PASSWORD; echo; export OS_PASSWORD; claude
```

Claude Code는 서버를 시작할 때마다 이 참조를 자기 환경의 변수 값으로 바꿉니다. 따라서
시작할 때마다 이 줄을 쓰거나, secret 저장소 등 다른 방법으로 `OS_PASSWORD`를
export하세요.

**3. 확인하고 물어보기.** Claude Code에서 `/mcp`에 `openstack-ops`가 연결된 것으로
표시되는지 확인한 뒤 물어보세요.

```text
openstack-ops로 프로젝트의 모든 인스턴스를 나열해줘.
```

- 서버가 연결되었다고 해서 OpenStack 값이 맞는 것은 아니며, 위 질문으로 확인하세요.
  필수 변수가 빠져도 서버는 연결되지만 모든 OpenStack 도구 호출이 실패합니다.
  `OS_PASSWORD`를 export하지 않으면 서버는 `${OS_PASSWORD}`라는 문자열을 비밀번호로 받아
  로그인하지 못합니다.
- export한 비밀번호는 Claude Code가 실행하는 명령을 포함해 그 터미널에서 시작한 모든
  프로그램이 읽을 수 있습니다. 필요한 역할만 가진 계정을 쓰세요.
- `--python 3.12`는 빼지 마세요. 패키지는 Python 3.12만 지원하는데, 이 옵션이 없으면
  `uvx`가 설치된 더 새로운 버전을 고를 수 있습니다.
- 서버는 읽기 전용으로 시작합니다. 설정을 바꾸려면 등록을 지우고 새 값으로 다시
  등록하세요. 예를 들어 변경 작업을 허용하려면 `ALLOW_MODIFY_OPERATIONS='true'`,
  HTTPS에는 `OS_AUTH_PROTOCOL='https'`와 `OS_CACERT='/path/to/ca.pem'`을 씁니다. 변수
  묶음별 설명은 [로컬 stdio 클라이언트](configuration.ko.md#로컬-stdio-클라이언트)에
  있습니다.
- `--scope user`로 등록하면 모든 프로젝트에서 서버를 쓸 수 있습니다. 호스트와 사용자 이름
  같은 나머지 값은 `~/.claude.json`에 평문으로 저장됩니다.
- 이후에는 캐시된 버전을 다시 씁니다. 업그레이드하려면
  `uvx --python 3.12 mcp-openstack-ops@latest --help`를 실행하고 Claude Code를 다시
  시작하세요.

더 이상 필요 없으면 등록을 지우세요.

```bash
claude mcp remove --scope user openstack-ops
unset OS_PASSWORD
```

## 방법 2: 기존 HTTP 서버 사용

먼저 Claude Code를 설치하고 MCP 서버를 `streamable-http` 모드로 시작하세요. 예를
들어 [OpenWebUI 가이드](openwebui-guide.ko.md)의 Docker Compose 스택을 쓸 수
있습니다. MCPO/OpenAPI 프록시 URL이 아니라 MCP 서버의 `/mcp` URL을 등록하세요. 아래
예시는 Docker 호스트 포트 `8000`을 씁니다. 배포에 맞게 호스트와 포트를 바꾸고, 원격
연결에는 HTTPS를 쓰세요. 등록한다고 서버가 시작되지는 않습니다.

기존 단일 계정 모드에서 `REMOTE_AUTH_ENABLE=true`이면, 서버의 `REMOTE_SECRET_KEY`를
셸 히스토리에 실제 값이 남지 않게 입력하세요.

```bash
printf 'MCP Bearer token: '; read -rs OPENSTACK_MCP_TOKEN; echo; export OPENSTACK_MCP_TOKEN
```

이어서 서버를 등록하고 Claude Code를 시작하세요.

```bash
claude mcp add-json --scope user openstack-ops '{"type":"http","url":"http://127.0.0.1:8000/mcp","headers":{"Authorization":"Bearer ${OPENSTACK_MCP_TOKEN}"}}'
claude mcp list
claude
```

Claude Code를 실행하는 터미널에서 `OPENSTACK_MCP_TOKEN`을 export된 상태로 유지하세요.
`--scope user`는 등록 정보를 일반 사용자 설정에 저장합니다. 서버 인증이 꺼져 있으면
대신 다음 명령으로 등록하세요.

```bash
claude mcp add --transport http --scope user openstack-ops http://127.0.0.1:8000/mcp
```

Claude Code에서 `/mcp`를 확인하고, 예를 들어 다음과 같이 물어보세요.

```text
openstack-ops로 프로젝트의 모든 인스턴스를 나열해줘.
```

더 이상 필요 없으면 등록을 지우세요(서버가 멈추지는 않습니다).

```bash
claude mcp remove --scope user openstack-ops
unset OPENSTACK_MCP_TOKEN
```

이 Bearer 설정은 서버에 설정된 OpenStack 계정을 사용합니다.

## 다중 사용자 모드: Application Credential 헤더

이 절은 방법 2에만 해당합니다. 서버가 다중 사용자 모드(`MCP_MULTI_USER=true`, [다중 사용자 가이드](multi-user-guide.ko.md)
참고)로 실행 중이면, 모든 요청이 사용자 자신의 OpenStack Application Credential을 헤더
두 개에 담아 보내야 합니다. 헤더가 없으면 서버는 `Application credential headers are
required`와 함께 HTTP 401을 반환하고, `/mcp`에는 연결 실패로 표시됩니다.

`/mcp`에서는 헤더를 추가하거나 바꿀 수 없으며, 저장된 등록 정보 그대로 연결만 합니다.
`claude mcp add-json`으로 등록 정보에 헤더를 넣은 뒤 `/mcp`에서 다시 연결하세요. VS Code
확장은 CLI와 같은 user 범위 등록 정보를 읽습니다.

1. 도구가 작업할 사용자와 프로젝트로 Application Credential을 만드세요. Keystone은
   secret을 한 번만 보여 줍니다.

   ```bash
   openstack application credential create openstack-ops-mcp
   ```

2. 기존 등록을 credential 헤더 두 개가 들어간 등록으로 바꾸세요. 서버가
   `REMOTE_AUTH_ENABLE=true`이면 `Authorization` 헤더도 유지하세요. 인증이 꺼져 있으면
   서버는 이 헤더를 무시합니다.

   ```bash
   claude mcp remove --scope user openstack-ops
   claude mcp add-json --scope user openstack-ops '{"type":"http","url":"http://127.0.0.1:8000/mcp","headers":{"Authorization":"Bearer <shared-mcp-token>","X-OpenStack-Application-Credential-ID":"<application-credential-id>","X-OpenStack-Application-Credential-Secret":"<application-credential-secret>"}}'
   ```

3. Claude Code에서 `/mcp`를 열고 `openstack-ops`를 다시 연결하세요.

값은 사용자 설정에 평문으로 저장되며, 값을 넣은 명령줄은 따로 막지 않으면 셸
히스토리에 남습니다. 위에서 Bearer 토큰에 쓴 `${VARIABLE}` 형식도 Claude Code를 실행하는
프로세스의 환경에 변수가 export되어 있으면 이 헤더에 쓸 수 있습니다. VS Code 확장에서는
그 프로세스가 터미널이 아니라 VS Code(또는 VS Code Server) 프로세스이며, 이 형식은
확장에서 확인하지 않았습니다. 더 이상 필요 없으면 Application Credential을 삭제하세요.

```bash
openstack application credential delete openstack-ops-mcp
```

[Claude Code MCP 문서](https://code.claude.com/docs/en/mcp)도 참고하세요.
